import struct,zlib,glob,re,io,lz4.block,UnityPy,difflib
UP='/mnt/user-data/uploads/'; OUT='/mnt/user-data/outputs/'
def parse(f):
    b=open(f,'rb').read(); o=8
    ver=struct.unpack('>I',b[o:o+4])[0]; o+=4
    for _ in range(2): o=b.index(b'\0',o)+1
    size,cbi,ubi,flags=struct.unpack('>QIII',b[o:o+20]); o+=20
    if ver>=7: o=(o+15)&~15
    comp=flags&0x3F; bi=b[o:o+cbi]; o+=cbi
    if flags&0x200: o=(o+15)&~15
    ds=o
    def dec(d,u,c):
        if c==0: return d
        if c in (2,3): return lz4.block.decompress(d,uncompressed_size=u)
        raise Exception('comp %d'%c)
    biu=dec(bi,ubi,comp); n=struct.unpack('>i',biu[16:20])[0]; blocks=[];p=20
    for i in range(n):
        us,cs,fl=struct.unpack('>IIH',biu[p:p+10]); p+=10; blocks.append((us,cs,fl))
    nn=struct.unpack('>i',biu[p:p+4])[0]; p+=4; nodes=[]
    for i in range(nn):
        off,sz,fl=struct.unpack('>QQI',biu[p:p+20]); p+=20
        e=biu.index(b'\0',p); nm=biu[p:e].decode(); p=e+1; nodes.append((off,sz,fl,nm))
    out=b'';q=ds
    for us,cs,fl in blocks: out+=dec(b[q:q+cs],us,fl&0x3F); q+=cs
    return dict(raw=b,ver=ver,flags=flags,biu=biu,blocks=blocks,nodes=nodes,data=out)
TABLE=[]
for i in range(256):
    c=i
    for _ in range(8): c=(c>>1)^0xEDB88320 if c&1 else c>>1
    TABLE.append(c)
def reg_after(reg,data):
    for b in data: reg=(reg>>8)^TABLE[(reg^b)&0xFF]
    return reg
def force(data,pos,target):
    data=bytearray(data); pre=reg_after(0xFFFFFFFF,bytes(data[:pos])); suf=bytes(data[pos+4:])
    def final(x): return reg_after(reg_after(pre,x),suf)^0xFFFFFFFF
    base=final(b'\0\0\0\0'); cols=[]
    for bit in range(32):
        x=bytearray(4); x[bit//8]=1<<(bit%8); cols.append(final(bytes(x))^base)
    want=target^base; rows=[]
    for r in range(32):
        row=0
        for c in range(32):
            if (cols[c]>>r)&1: row|=1<<c
        rows.append([row,(want>>r)&1])
    piv=[-1]*32; r=0
    for c in range(32):
        sel=next((k for k in range(r,32) if (rows[k][0]>>c)&1),None)
        if sel is None: raise Exception('singular')
        rows[r],rows[sel]=rows[sel],rows[r]
        for k in range(32):
            if k!=r and (rows[k][0]>>c)&1: rows[k][0]^=rows[r][0]; rows[k][1]^=rows[r][1]
        piv[c]=r; r+=1
    x=0
    for c in range(32):
        if rows[piv[c]][1]: x|=1<<c
    data[pos:pos+4]=bytes([(x>>(8*i))&0xFF for i in range(4)])
    assert zlib.crc32(bytes(data))==target
    return bytes(data)
def build_multi(template,data,nodes=None):
    t=parse(template); raw=t['raw']; o=8; ver=struct.unpack('>I',raw[o:o+4])[0]; o+=4
    s1=raw[o:raw.index(b'\0',o)+1]; o+=len(s1); s2=raw[o:raw.index(b'\0',o)+1]
    flags=t['flags']; hdr16=t['biu'][:16]; CH=131072; blocks=[];comps=[]
    for k in range(0,len(data),CH):
        ch=data[k:k+CH]; c=lz4.block.compress(ch,mode='high_compression',store_size=False)
        blocks.append((len(ch),len(c),3)); comps.append(c)
    bi=hdr16+struct.pack('>i',len(blocks))
    for us,cs,fl in blocks: bi+=struct.pack('>IIH',us,cs,fl)
    nodes=nodes or t['nodes']; bi+=struct.pack('>i',len(nodes))
    for off,sz,fl,nm in nodes:
        if len(nodes)==1: sz=len(data)
        bi+=struct.pack('>QQI',off,sz,fl)+nm.encode()+b'\0'
    bic=lz4.block.compress(bi,mode='high_compression',store_size=False)
    head=b'UnityFS\0'+struct.pack('>I',ver)+s1+s2; fixed=len(head)+20; pos=(fixed+15)&~15
    body=b'\0'*(pos-fixed)+bic; p2=pos+len(bic); body+=b'\0'*(((p2+15)&~15)-p2)+b''.join(comps)
    total=len(head)+20+len(body)
    return head+struct.pack('>QIII',total,len(bic),len(bi),flags)+body
def scratch_src(): return glob.glob(UP+'*scratchpad_assets_all_0cfb0a3b*.bundle')[0]
def get_texts(path):
    r={}
    for o in UnityPy.load(path).objects:
        if o.type.name=='TextAsset':
            d=o.read(); r[d.m_Name]=d.m_Script.encode('utf-8','surrogateescape')
    return r
def repack_scratch(newtexts,outpath):
    src=scratch_src(); orig=parse(src); target=zlib.crc32(orig['data']); env=UnityPy.load(src)
    for o in env.objects:
        if o.type.name=='TextAsset':
            d=o.read()
            if d.m_Name in newtexts: d.m_Script=newtexts[d.m_Name].decode('utf-8','surrogateescape'); d.save()
    tmp='/tmp/_unforged.bundle'; open(tmp,'wb').write(env.file.save(packer='original'))
    nd=parse(tmp); data=nd['data']; objs=sorted(UnityPy.load(tmp).objects,key=lambda o:o.byte_start); pos=None
    for a,c in zip(objs,objs[1:]):
        end=a.byte_start+a.byte_size
        if c.byte_start-end>=4 and data[end:end+4]==b'\0\0\0\0': pos=end;break
    forced=force(data,pos,target); out=build_multi(src,forced,nd['nodes']); open(outpath,'wb').write(out)
    chk=parse(outpath); got=get_texts(outpath)
    return zlib.crc32(chk['data'])==target, all(got[k]==v for k,v in newtexts.items())
