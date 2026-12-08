import struct,re,sys
sys.path.insert(0,'/home/claude/tk')
import tk,girl,script,girl_trim
def build_girl(og, trim_level=3, compact_blocks=range(0,25), spare=True):
    m,todo=girl.merged(girl.make_work('/home/claude/tk/orig/')); assert not todo
    mt=girl_trim.trim(m,trim_level)
    op=script.PAGE
    dflt,_=script.build(og,mt); script.PAGE=b':'; comp,_=script.build(og,mt); script.PAGE=op
    def blocks(g):
        o=struct.unpack('>42I',g[4:172]); return [g[o[i]:o[i+1]] for i in range(41)]
    bd,bc=blocks(dflt),blocks(comp)
    out=[]
    for i in range(41):
        b=bc[i] if i in compact_blocks else bd[i]
        if spare and i<25:
            lines=b.split(b'\r\n')
            lines=[b'-' if '予備' in l.decode('cp932','ignore') else l for l in lines]
            b=b'\r\n'.join(lines)
        out.append(b)
    offs=[172]
    for b in out: offs.append(offs[-1]+len(b))
    return struct.pack('>I',41)+struct.pack('>42I',*offs)+b''.join(out), offs
