import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase
from dncil.clr.token import Token
class R(CilMethodBodyReaderBase):
    def __init__(s,pe,row): s.pe=pe; s.row=row; s.o=pe.get_offset_from_rva(row.Rva); s.i=0
    def read(s,n): d=s.pe.__data__[s.o+s.i:s.o+s.i+n]; s.i+=n; return d
    def tell(s): return s.i
    def seek(s,o): s.i=o; return o
    def add(s,o): return s.i+o
pe=dnfile.dnPE('/mnt/user-data/uploads/Assembly-CSharp.dll')
T=pe.net.mdtables
rows=list(T.MethodDef.rows)
def name(i): return rows[i].Name.value if isinstance(i,int) else None
def resolve(tok):
    t=tok>>24; rid=tok&0xffffff
    try:
        if t==0x06: return 'M%d:%s'%(rid-1,rows[rid-1].Name)
        if t==0x0a:
            r=T.MemberRef.rows[rid-1]; return 'ref:%s.%s'%(getattr(r.Class.row,'TypeName',''),r.Name)
        if t==0x04: return 'F:%s'%T.Field.rows[rid-1].Name
        if t==0x70: return 'S:%r'%pe.net.user_strings.get_us(rid).value
        if t==0x2b: return 'spec'
    except Exception as e: return 'tok%x'%tok
    return 'tok%x'%tok
def body(i): return CilMethodBody(R(pe,rows[i]))
def dump(i,lim=100000):
    b=body(i)
    for n,ins in enumerate(b.instructions):
        if n>lim: break
        op=ins.operand
        if hasattr(op,'value') and isinstance(op.value,int): s=resolve(op.value) if op.value>0xffff else str(op.value)
        else: s='' if op is None else str(op)
        print('%04x %s %s'%(ins.offset,ins.opcode.name,s))
