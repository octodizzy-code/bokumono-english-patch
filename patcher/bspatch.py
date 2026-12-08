"""Pure-Python bspatch (BSDIFF40 format). No dependencies."""
import bz2
import struct


def _offt(b):
    v = struct.unpack('<Q', b)[0]
    return -(v & 0x7FFFFFFFFFFFFFFF) if v & 0x8000000000000000 else v


def patch(old, delta):
    if delta[:8] != b'BSDIFF40':
        raise ValueError('not a BSDIFF40 patch')
    clen = _offt(delta[8:16]); dlen = _offt(delta[16:24]); nsize = _offt(delta[24:32])
    ctrl = bz2.decompress(delta[32:32 + clen])
    diff = bz2.decompress(delta[32 + clen:32 + clen + dlen])
    extra = bz2.decompress(delta[32 + clen + dlen:])
    new = bytearray(nsize)
    op = np_ = dp = ep = 0
    osz = len(old)
    for i in range(0, len(ctrl), 24):
        add = _offt(ctrl[i:i + 8]); cp = _offt(ctrl[i + 8:i + 16]); seek = _offt(ctrl[i + 16:i + 24])
        if add:
            d = diff[dp:dp + add]
            lo = max(0, -op); hi = min(add, osz - op)
            if lo < hi:
                o = old[op + lo:op + hi]
                new[np_ + lo:np_ + hi] = bytes([(x + y) & 255 for x, y in zip(d[lo:hi], o)])
            new[np_:np_ + lo] = d[:lo]
            new[np_ + max(hi, lo):np_ + add] = d[max(hi, lo):add]
        np_ += add; op += add; dp += add
        if cp:
            new[np_:np_ + cp] = extra[ep:ep + cp]
        np_ += cp; ep += cp; op += seek
    return bytes(new)
