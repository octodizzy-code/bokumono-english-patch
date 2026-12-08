"""Minimal UnityFS (asset bundle) reader/writer. Only needs the `lz4` package."""
import struct
import lz4.block


def parse(src):
    """src: path or bytes. Returns dict with decompressed `data` and node table."""
    b = src if isinstance(src, (bytes, bytearray)) else open(src, 'rb').read()
    o = 8
    ver = struct.unpack('>I', b[o:o + 4])[0]; o += 4
    for _ in range(2):
        o = b.index(b'\0', o) + 1
    size, cbi, ubi, flags = struct.unpack('>QIII', b[o:o + 20]); o += 20
    if ver >= 7:
        o = (o + 15) & ~15
    comp = flags & 0x3F
    bi = b[o:o + cbi]; o += cbi
    if flags & 0x200:
        o = (o + 15) & ~15
    ds = o

    def dec(d, u, c):
        if c == 0:
            return d
        if c in (2, 3):
            return lz4.block.decompress(d, uncompressed_size=u)
        raise Exception('unsupported compression %d' % c)

    biu = dec(bi, ubi, comp)
    n = struct.unpack('>i', biu[16:20])[0]
    blocks = []; p = 20
    for _ in range(n):
        us, cs, fl = struct.unpack('>IIH', biu[p:p + 10]); p += 10
        blocks.append((us, cs, fl))
    nn = struct.unpack('>i', biu[p:p + 4])[0]; p += 4
    nodes = []
    for _ in range(nn):
        off, sz, fl = struct.unpack('>QQI', biu[p:p + 20]); p += 20
        e = biu.index(b'\0', p)
        nodes.append((off, sz, fl, biu[p:e].decode())); p = e + 1
    out = []; q = ds
    for us, cs, fl in blocks:
        out.append(dec(b[q:q + cs], us, fl & 0x3F)); q += cs
    return dict(raw=bytes(b), ver=ver, flags=flags, biu=biu, blocks=blocks,
                nodes=nodes, data=b''.join(out))


def build(template, data, nodes):
    """Write a bundle using `template` (original bundle path/bytes) for header
    fields, `data` as the decompressed payload and `nodes` as the node table."""
    t = parse(template); raw = t['raw']
    o = 8; ver = struct.unpack('>I', raw[o:o + 4])[0]; o += 4
    s1 = raw[o:raw.index(b'\0', o) + 1]; o += len(s1)
    s2 = raw[o:raw.index(b'\0', o) + 1]
    flags = t['flags']; hdr16 = t['biu'][:16]; CH = 131072
    blocks = []; comps = []
    for k in range(0, len(data), CH):
        ch = data[k:k + CH]
        c = lz4.block.compress(ch, mode='high_compression', store_size=False)
        blocks.append((len(ch), len(c), 3)); comps.append(c)
    bi = hdr16 + struct.pack('>i', len(blocks))
    for us, cs, fl in blocks:
        bi += struct.pack('>IIH', us, cs, fl)
    bi += struct.pack('>i', len(nodes))
    for off, sz, fl, nm in nodes:
        if len(nodes) == 1:
            sz = len(data)
        bi += struct.pack('>QQI', off, sz, fl) + nm.encode() + b'\0'
    bic = lz4.block.compress(bi, mode='high_compression', store_size=False)
    head = b'UnityFS\0' + struct.pack('>I', ver) + s1 + s2
    fixed = len(head) + 20
    pos = (fixed + 15) & ~15
    body = b'\0' * (pos - fixed) + bic
    p2 = pos + len(bic)
    body += b'\0' * (((p2 + 15) & ~15) - p2) + b''.join(comps)
    total = len(head) + 20 + len(body)
    return head + struct.pack('>QIII', total, len(bic), len(bi), flags) + body
