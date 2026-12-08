import sys,zlib,glob
sys.path.insert(0,'/home/claude/tk')
import tk,UnityPy
import numpy as np
from PIL import Image
def repack_textures(src,newimgs,outpath):
    orig=tk.parse(src); target=zlib.crc32(orig['data']); env=UnityPy.load(src)
    for o in env.objects:
        if o.type.name=='Texture2D':
            d=o.read()
            if d.m_Name in newimgs:
                d.m_StreamData.size=0; d.m_StreamData.offset=0; d.m_StreamData.path=''
                d.image=newimgs[d.m_Name]; d.save()
    tmp='/tmp/_unforged_tex.bundle'; open(tmp,'wb').write(env.file.save(packer='original'))
    nd=tk.parse(tmp); data=nd['data']; objs=sorted(UnityPy.load(tmp).objects,key=lambda o:o.byte_start); pos=None
    for a,c in zip(objs,objs[1:]):
        end=a.byte_start+a.byte_size
        if c.byte_start-end>=4 and data[end:end+4]==b'\0\0\0\0': pos=end;break
    assert pos is not None,'no gap'
    forced=tk.force(data,pos,target); out=tk.build_multi(src,forced,nd['nodes']); open(outpath,'wb').write(out)
    chk=tk.parse(outpath); ok=zlib.crc32(chk['data'])==target
    res={}
    for o in UnityPy.load(outpath).objects:
        if o.type.name=='Texture2D':
            d=o.read()
            if d.m_Name in newimgs:
                res[d.m_Name]=bool((np.array(d.image.convert('RGBA'))==np.array(newimgs[d.m_Name].convert('RGBA'))).all())
    return ok,res
