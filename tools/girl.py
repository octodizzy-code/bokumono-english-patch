import sys,struct,difflib,re,glob,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import script
OUT='/mnt/user-data/outputs/'; WORK=OUT+'girl_work/'
BLOCKS=list(range(0,9))+list(range(11,25))
def load(fn):
    b=open(fn,'rb').read(); n=struct.unpack('>I',b[:4])[0]; o=struct.unpack('>%dI'%(n+1),b[4:4+4*(n+1)]); return b,n,o
def norm(b):
    s=b.decode('cp932',errors='replace'); s=re.sub(r'%(君|ちゃん|さん)','%',s); return re.sub(r'\$(君|ちゃん|さん)','$',s)
def make_work(origdir):
    bb,nb,ob=load(origdir+'res_message_boy'); gb,ng,og=load(origdir+'res_message_girl'); en=script.load_english(); work={}
    for k in BLOCKS:
        bl=bb[ob[k]:ob[k+1]].split(b'\r\n'); gl=gb[og[k]:og[k+1]].split(b'\r\n')
        if bl[-1]==b'': bl=bl[:-1]
        if gl[-1]==b'': gl=gl[:-1]
        ents=[t for _,t in en[k]]
        if k==7: ents=ents+['(end of block)']
        sm=difflib.SequenceMatcher(None,[norm(x) for x in bl],[norm(x) for x in gl],autojunk=False)
        out=[None]*len(gl)
        for tag,i1,i2,j1,j2 in sm.get_opcodes():
            if tag=='equal':
                for d in range(i2-i1): out[j1+d]=ents[i1+d]
        jp=[x.decode('cp932',errors='replace') for x in gl]
        for j,t in enumerate(jp):
            if out[j] is None:
                if t=='': out[j]='(blank)'
                elif '予備です' in t: out[j]='(Spare)'
        work[k]=(jp,out)
    return work
def load_trans(k):
    f=WORK+'girl_trans_block%02d.txt'%k; d={}
    if os.path.exists(f):
        for l in open(f,encoding='utf-8').read().split('\n'):
            m=re.match(r'\[(\d+)\] ?(.*)$',l)
            if m: d[int(m.group(1))]=m.group(2)
    return d
def merged(work):
    res={}; todo={}
    for k,(jp,out) in work.items():
        tr=load_trans(k); ents=[]
        for j,v in enumerate(out):
            if v is None: v=tr.get(j+1)
            if v is None: todo.setdefault(k,[]).append(j+1); v='??TODO?? '+jp[j]
            ents.append((j+1,v))
        res[k]=ents
    return res,todo
