import numpy as np, UnityPy, textwrap
from PIL import Image, ImageDraw, ImageFont
F_BOLD='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F_SEMI='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
LEFT=(90,105,150,255); RIGHT=(180,185,205,255)
def font(path,size): return ImageFont.truetype(path,size)
def erase_opaque(im,box,fill): ImageDraw.Draw(im).rectangle(box,fill=fill)
def erase_clear(im,box):
    a=np.array(im); x0,y0,x1,y1=box; a[y0:y1+1,x0:x1+1]=(255,255,255,0); im.paste(Image.fromarray(a))
def text_opaque(im,xy,s,f,fill,anchor='lm'): ImageDraw.Draw(im).text(xy,s,font=f,fill=fill,anchor=anchor)
def text_white(im,xy,s,f,anchor='mm'):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).text(xy,s,font=f,fill=255,anchor=anchor)
    a=np.array(im); mm=np.array(m)
    a[:,:,:3]=np.where(mm[:,:,None]>0,255,a[:,:,:3]); a[:,:,3]=np.maximum(a[:,:,3],mm); im.paste(Image.fromarray(a))
def wrap_px(s,f,maxw):
    words=s.split(' '); lines=[];cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if f.getlength(t)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
ROWS=[(123,178),(183,238),(243,298),(303,358),(363,418)]
def table_common(im,title,sub):
    erase_clear(im,(240,30,700,104))
    text_white(im,(465,52),title,font(F_BOLD,40))
    text_white(im,(466,89),sub,font(F_BOLD,25))
    f=font(F_BOLD,30)
    for (y0,y1),s in zip(ROWS[1:],['Confirm','Cancel','Move','Sound Settings']):
        erase_opaque(im,(460,y0+2,893,y1-2),RIGHT); text_opaque(im,(464,(y0+y1)//2+1),s,f,(0,0,0,255))
    erase_clear(im,(200,525,730,578))
    ff=font(F_BOLD,21)
    text_white(im,(465,539),'This game does not support autosave.',ff)
    text_white(im,(465,563),'Please use the in-game save function when quitting.',ff)
def page00(im):
    table_common(im,'Controls','<Bokujou Monogatari Mobile Life&Love>')
    f=font(F_BOLD,30)
    for (y0,y1),s in zip(ROWS[:3],['START Button','A Button','B Button']):
        erase_opaque(im,(40,y0+2,440,y1-2),LEFT); text_opaque(im,(56,(y0+y1)//2+1),s,f,(255,255,255,255))
    y0,y1=ROWS[3]; erase_opaque(im,(100,y0+2,440,y1-2),LEFT); text_opaque(im,(104,(y0+y1)//2+1),'Stick / D-Pad',f,(255,255,255,255))
def page01(im): table_common(im,'Keyboard Controls','<Bokujou Monogatari Mobile Life&Love>')
def logo(im,logo_img):
    erase_clear(im,(30,50,900,150))
    w,h=logo_img.size; s=min(795/w,85/h); lg=logo_img.resize((int(w*s),int(h*s)),Image.LANCZOS)
    a=np.array(im); la=np.array(lg); x=465-lg.size[0]//2; y=100-lg.size[1]//2
    a[y:y+lg.size[1],x:x+lg.size[0]]=la; im.paste(Image.fromarray(a))
def paragraphs(im,paras,y_start,gaps,size,pitch,maxw=790):
    f=font(F_SEMI,size); y=y_start
    for i,p in enumerate(paras):
        for ln in wrap_px(p,f,maxw):
            text_white(im,(465,y),ln,f); y+=pitch
        y+=gaps
    return y
def page02(im,logo_img):
    logo(im,logo_img); erase_clear(im,(20,200,910,600))
    paragraphs(im,['G-MODE Archives+ is a revival project that faithfully recreates classic feature phone app games, just as they were back then.',
     '*In porting these from feature phone apps, we have changed and adjusted some controls and features so they are more comfortable to play.',
     '*The in-game instructions and menus are unchanged from the original, so for how to operate this software, please see "How to Play" in this menu.'],232,26,22,31)
def page03(im,logo_img):
    logo(im,logo_img); erase_clear(im,(20,200,910,600))
    text_white(im,(465,250),'<Notice>',font(F_BOLD,36))
    paragraphs(im,['Because this game faithfully recreates the original app, menus and buttons that do not function, such as those below, may be displayed. ("WEB (Site)", "Catalog", "Backlight", etc.)',
     'Also, help text may mention communication charges, but playing this game does not incur any separate communication charges.'],318,26,22,31)
