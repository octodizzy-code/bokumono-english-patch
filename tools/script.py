import re,struct
OUT='/mnt/user-data/outputs/'
FILES={0:'dialogue_boy_english_block00.txt',1:'dialogue_boy_english_block01.txt',2:'dialogue_boy_english_block02.txt',3:'dialogue_boy_english_block03.txt',4:'dialogue_boy_english_block04.txt',5:'dialogue_boy_english_block05.txt',6:'dialogue_boy_english_block06.txt',7:'dialogue_boy_english_block07_items.txt',8:'dialogue_boy_english_block08_menus.txt',11:'dialogue_boy_english_block11.txt',12:'dialogue_boy_english_block12.txt',13:'dialogue_boy_english_block13.txt',14:'dialogue_boy_english_block14.txt',15:'dialogue_boy_english_block15.txt',16:'dialogue_boy_english_block16.txt',17:'dialogue_boy_english_block17.txt',18:'dialogue_boy_english_block18.txt',19:'dialogue_boy_english_block19.txt',20:'dialogue_boy_english_block20.txt',21:'dialogue_boy_english_block21.txt',22:'dialogue_boy_english_block22_23.txt',24:'dialogue_boy_english_block24_descriptions.txt'}
def read_entries_text(txt):
    ents=[]
    for l in txt.split('\n'):
        m=re.match(r'\[(\d+)\] ?(.*)$',l)
        if m: ents.append((int(m.group(1)),m.group(2)))
    return ents
def load_english(files=FILES,base=OUT):
    en={}
    for b,f in files.items():
        txt=open(base+f,encoding='utf-8').read()
        if b==22:
            a=txt.index('=== BLOCK 23'); en[22]=read_entries_text(txt[:a]); en[23]=read_entries_text(txt[a:])
        else: en[b]=read_entries_text(txt)
    return en
DIALOGUE={0,1,2,3,4,6,11,12,13,14,15,16,17,18,19,20,21,22}
PAGE=b'\x81\x40:'
NAMEW=7
DLGW=32
def sanitize(s):
    for a,c in (('é','e'),('’',"'"),('‘',"'"),('“','"'),('”','"'),('—','-'),('–','-'),('×','x'),('·','.'),('~','\uff5e')): s=s.replace(a,c)
    return s
def wd(s):
    s=s.replace('%','M'*NAMEW).replace('$','M'*NAMEW)
    try: return len(s.encode('cp932'))
    except Exception: return len(s)
def wrap(seg,W):
    if wd(seg)<=W: return [seg]
    out=[];cur=''
    for w in seg.split(' '):
        if cur=='': cur=w
        elif wd(cur)+1+wd(w)<=W: cur+=' '+w
        else: out.append(cur);cur=w
    out.append(cur); return out
def relayout(segs,W):
    if all(wd(x)<=W for x in segs): return segs
    return wrap(' '.join(x for x in segs if x),W)
def orig_maxlines(ob):
    m=1
    for pg in re.split(rb'\x81\x40:|:',ob): m=max(m,pg.count(b'@')+1)
    return m
def convert(blk,text,ob,report):
    if blk==8 and text.startswith('   //'): text=' '
    text=re.split(r'   (?:// |\(note:)',text)[0] if blk!=8 else re.split(r'   //',text)[0]
    if blk==5:
        m=re.match(r'^\[ending \d+: "([^"]*)"',text)
        if m: text=m.group(1)
    if text=='(end of block)': return b'#'
    if text.startswith('(Spare') or text.startswith('[sentence ending') or text.endswith('(unused message)'): return ob
    if text=='(blank)': return b''
    text=sanitize(text)
    if blk in DIALOGUE and '^' not in text and '&' not in text and text.strip() and not text.startswith(' '):
        mx=max(4,orig_maxlines(ob))
        if mx>4: report['skipped_ending']+=1
        else:
            pages=[p for p in text.split(':') if p.strip()]; newpages=[]
            for p in pages:
                segs=[s.strip(' ') for s in p.split('@')]; lines=relayout(segs,DLGW)
                for k in range(0,len(lines),mx): newpages.append('@'.join(lines[k:k+mx]))
                if len(lines)>mx: report['repaged']+=1
            try: return PAGE.join(x.encode('cp932') for x in newpages)
            except UnicodeEncodeError as e: report['unenc'].append((blk,str(e))); return ob
    if blk in (8,24) and '^' not in text and '&' not in text:
        text='@'.join(relayout(text.split('@'),38))
    try: return text.encode('cp932')
    except UnicodeEncodeError as e:
        report['unenc'].append((blk,str(e))); return text.encode('cp932',errors='replace')
def build(orig,en):
    n=struct.unpack('>I',orig[:4])[0]; offs=struct.unpack('>%dI'%(n+1),orig[4:4+4*(n+1)])
    report={'unenc':[],'repaged':0,'skipped_ending':0}; nb=[]
    for blk in range(n):
        seg=orig[offs[blk]:offs[blk+1]]
        if blk not in en: nb.append(seg); continue
        tail=b'\r\n' if seg.endswith(b'#\r\n') else b''
        ol=seg.split(b'\r\n')
        if ol[-1]==b'': ol=ol[:-1]
        ent=[t for _,t in en[blk]]
        if blk==7 and len(ent)==len(ol)-1: ent=ent+['(end of block)']
        assert len(ent)==len(ol),(blk,len(ent),len(ol))
        nb.append(b'\r\n'.join(convert(blk,t,o,report) for t,o in zip(ent,ol))+tail)
    pos=4+4*(n+1); no=[]
    for b in nb: no.append(pos); pos+=len(b)
    no.append(pos)
    return struct.pack('>I',n)+struct.pack('>%dI'%(n+1),*no)+b''.join(nb),report
