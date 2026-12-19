import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,'.')
from lib import foil, text_mask, place, FD
PAGES=int(sys.argv[1]); PER=float(sys.argv[2]); OUT=sys.argv[3]
DPI=300; B=0.125; TW,TH=6.0,9.0
SP=PAGES*PER
Wd=B+TW+SP+TW+B; Hd=TH+2*B
W=round(Wd*DPI); H=round(Hd*DPI)
X_SP0=round((B+TW)*DPI); X_SP1=round((B+TW+SP)*DPI)
print('spine in',round(SP,4),'size px',W,H,'in',round(Wd,4),Hd)
C0=np.array([40,86,160],np.float32); C1=np.array([14,30,78],np.float32)
PW=(B+TW)*DPI
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def dist(cx):
    return np.sqrt(((xx-cx)/(PW*0.6))**2+((yy-H*0.36)/(H*0.6))**2)
d=np.minimum(dist(X_SP1+PW/2-B*DPI/2), dist(PW/2+B*DPI/2)).clip(0,1.3)
t=(d**1.3).clip(0,1)[...,None]; bg=C0*(1-t)+C1*t
rng=np.random.default_rng(7)
g=np.array(Image.fromarray((rng.normal(0,1,(H,W))*20+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)),np.float32)-128
bg+=g[...,None]*0.3
cv=Image.fromarray(bg.clip(0,255).astype(np.uint8)).convert('RGBA')
# ---------- FRONT ----------
fg=Image.open('fg_blu.png'); fh=round(8.55*DPI); fw=round(fg.size[0]*fh/fg.size[1])
fgs=fg.resize((fw,fh),Image.LANCZOS)
fcx=X_SP1+TW*DPI/2; fcy=H/2
cv.alpha_composite(fgs,(round(fcx-fw/2),round(fcy-fh/2)))
# ---------- SPINE ----------
def F(n,s): return ImageFont.truetype(FD+n,s,layout_engine=ImageFont.Layout.RAQM)
IVORY=[(0,(255,252,240)),(0.45,(252,240,214)),(0.75,(240,220,176)),(1,(226,198,146))]
spw=X_SP1-X_SP0; usable=spw-2*0.0625*DPI
sp=Image.new('RGBA',(H,spw),(0,0,0,0))  # horizontal strip, rotate later
def strip_text(txt,fn,size,stops,x_center,stroke=True,track=0):
    m=text_mask(txt,F(fn,size),tracking=track)
    # fit height
    y=(spw-m.size[1])//2
    if stroke:
        st=m.filter(ImageFilter.MaxFilter(5))
        sp.alpha_composite(foil(st,emboss=False),(int(x_center-m.size[0]/2),y))
    sp.alpha_composite(foil(m,stops,emboss=False),(int(x_center-m.size[0]/2),y))
    return m.size
def fitsize(txt,fn,maxh,track=0):
    s=200
    while True:
        m=text_mask(txt,F(fn,s),tracking=track)
        if m.size[1]-80<=maxh: return s
        s-=2
ts=fitsize('LEMONS & LOOSE THREADS','CinzelDecorative-Bold.ttf',usable*0.72)
as_=fitsize('DIANA MORETTI','CormorantSC-SemiBold.ttf',usable*0.62,8)
print('spine font sizes',ts,as_)
strip_text('LEMONS & LOOSE THREADS','CinzelDecorative-Bold.ttf',ts,IVORY,H*0.40)
m=text_mask('DIANA MORETTI',F('CormorantSC-SemiBold.ttf',as_),tracking=8)
sp.alpha_composite(foil(m,emboss=False),(int(H*0.80-m.size[0]/2),(spw-m.size[1])//2))
# small star ornaments
for xc in (H*0.115, H*0.675):
    m=text_mask('✦',F('CinzelVar.ttf',int(usable*0.45)) ) if False else None
spr=sp.rotate(-90,expand=True)   # top-to-bottom reading
cv.alpha_composite(spr,(X_SP0,0))
# ---------- BACK ----------
CREAM=(246,236,212); GOLDT=(236,200,120)
L=round((B+0.62)*DPI); R=round((B+TW-0.62)*DPI); BW=R-L
art=Image.open('R2.png').convert('RGBA')
head=art.crop((0,0,2048,640))
import numpy as _np
_h=_np.array(head).astype(float); _f=_np.ones(640); _f[500:]=_np.linspace(1,0,140)
_h[...,3]*=_f[:,None]; head=Image.fromarray(_h.astype('uint8')); hs=(B+TW-0.25)*DPI/2048
head=head.resize((round(2048*hs),round(640*hs)),Image.LANCZOS)
cv.alpha_composite(head,(round((B+TW)*DPI/2-head.size[0]/2),round((B+0.12)*DPI)))
def wrap_lines(words,font,maxw):
    lines=[];cur=[]
    for w in words:
        test=' '.join(cur+[w])
        if font.getlength(test)<=maxw or not cur: cur.append(w)
        else: lines.append(cur); cur=[w]
    if cur: lines.append(cur)
    return lines
d=ImageDraw.Draw(cv)
def para(text,y,font,fill,lh,align='justify',maxw=BW,x0=L,ifont=None):
    # supports *italic* segments when ifont is given: simple: whole-para font only
    words=text.split()
    lines=wrap_lines(words,font,maxw)
    for i,ln in enumerate(lines):
        last=(i==len(lines)-1)
        if align=='center' or (align=='justify' and last and False):
            s=' '.join(ln); w=font.getlength(s); d.text((x0+(maxw-w)/2,y),s,font=font,fill=fill)
        elif align=='justify' and not last and len(ln)>1:
            tot=sum(font.getlength(w) for w in ln); gap=(maxw-tot)/(len(ln)-1); x=x0
            for w in ln: d.text((x,y),w,font=font,fill=fill); x+=font.getlength(w)+gap
        else:
            d.text((x0,y),' '.join(ln),font=font,fill=fill)
        y+=lh
    return y
def shadowed(fn):
    pass
body=F('EBGaramond.ttf',47); body.set_variation_by_axes([450])
ital=F('EBGaramond-Italic.ttf',60); ital.set_variation_by_axes([500])
ital_b=F('EBGaramond-Italic.ttf',47); ital_b.set_variation_by_axes([500])
y=round((B+2.08)*DPI)
y=para('For nineteen years, she’s been “the lady in the back.” This summer, a whole town is about to learn her name.',y,ital,GOLDT,74,align='center',maxw=BW-80,x0=L+40)
y+=40
P=['At forty-eight, newly divorced Boston seamstress Rosa Benedetti is very good at being invisible. Then a call from Italy changes everything: her grandmother has left her a tiny tailor’s shop in Castellare, a sun-washed village of lemon terraces and painted houses on the Ligurian coast.',
'Rosa plans to sign the papers, sell to the charming developer from Milan, and fly home in two weeks. But the shop has other ideas.',
'There’s a silver spool whose thread never runs out—and whatever it mends in a garment, it can mend in the person who wears it. There’s a grumpy, olive-obsessed household spirit who has guarded the hearth for nineteen centuries and is fading fast. And there’s a widowed lemon grower who won’t let anyone touch his torn jacket.']
for p in P:
    y=para(p,y,body,CREAM,63)+26
y=para('If the shop isn’t back in business by the Night of the Falling Stars, the Lar will be gone for good.',y+6,ital_b,GOLDT,63,align='center')+40
cx=(L+R)/2; r=16; cy=y+18
d.polygon([(cx,cy-r*2),(cx+r*0.35,cy-r*0.35),(cx+r*2,cy),(cx+r*0.35,cy+r*0.35),(cx,cy+r*2),(cx-r*0.35,cy+r*0.35),(cx-r*2,cy),(cx-r*0.35,cy-r*0.35)],fill=(255,255,255)); y+=80
cl=F('CinzelVar.ttf',36); cl.set_variation_by_axes([600])
for ln in ['A WARM, FUNNY, SLOW-BURN COZY FANTASY','FOR ANY WOMAN WHO’S EVER NEEDED A SECOND CHAPTER']:
    d.text(((L+R)/2,y),ln,font=cl,fill=CREAM,anchor='mt'); y+=56
print('back text bottom',y,'limit',H-round((B+1.55)*DPI))
# bottom left: series
sf=F('CinzelVar.ttf',30); sf.set_variation_by_axes([600])
by=H-round((B+0.62)*DPI)
d.text((L,by-80),'THE MENDING SHOP',font=sf,fill=CREAM); d.text((L,by-40),'OF CASTELLARE · BOOK ONE',font=sf,fill=CREAM)
# barcode area reserved (bottom right, 2 x 1.2 in, 0.25in from trim)
bx1=round((B+TW-0.25)*DPI); by1=H-round((B+0.25)*DPI); bx0=bx1-2*DPI; by0=by1-round(1.2*DPI)
print('barcode area',bx0,by0,bx1,by1)
out=cv.convert('RGB'); out.save(OUT,quality=95,dpi=(300,300))
prev=out.copy(); pd=ImageDraw.Draw(prev)
# guides preview: trim, spine, safe, barcode
tr=(round(B*DPI),round(B*DPI),W-round(B*DPI),H-round(B*DPI))
pd.rectangle(tr,outline=(255,0,0),width=3); pd.line((X_SP0,0,X_SP0,H),fill=(0,255,0),width=3); pd.line((X_SP1,0,X_SP1,H),fill=(0,255,0),width=3)
pd.rectangle((bx0,by0,bx1,by1),outline=(255,255,0),width=4); pd.text((bx0+20,by0+20),'BARCODE (KDP)',fill=(255,255,0),font=F('CinzelVar.ttf',40))
prev.save(OUT.replace('.jpg','-guide.jpg'),quality=85)
