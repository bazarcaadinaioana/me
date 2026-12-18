from lib import *
import sys
artf=sys.argv[1]; out=sys.argv[2]; authfont=sys.argv[3] if len(sys.argv)>3 else 'CormorantSC-SemiBold.ttf'
bg=background((60,80,50))
art0=Image.open(artf).convert('RGBA'); SC=float(sys.argv[4]) if len(sys.argv)>4 else 0.95
art=Image.new('RGBA',(W,H),(0,0,0,0)); r=art0.resize((int(W*SC),int(H*SC)),Image.LANCZOS); art.alpha_composite(r,((W-r.size[0])//2,40))
cv=bg.copy()
bd=Image.new('L',(W,H),0); d=ImageDraw.Draw(bd); m=70
d.rectangle((m,m,W-m,H-m),outline=255,width=5); d.rectangle((m+18,m+18,W-m-18,H-m-18),outline=255,width=2)
cv.alpha_composite(foil(bd,emboss=False))
sh=art.split()[3].filter(ImageFilter.GaussianBlur(14)); s=Image.new('RGBA',(W,H),(15,22,12,0)); s.putalpha(sh.point(lambda v:int(v*0.45))); cv.alpha_composite(s,(0,10))
cv.alpha_composite(art)
CREAM=(244,232,200)
TITLE='CinzelDecorative-Bold.ttf'
def fitmask(txt,fn,size,maxw,tr,**k):
    while True:
        mm=text_mask(txt,font(fn,size,**k),tracking=tr)
        if mm.size[0]-80<=maxw: return mm
        size-=4
G=((255,214,140),34,0.28)
m_=text_mask('A COZY MIDLIFE FANTASY',font('CinzelVar.ttf',50,600),tracking=16); y=place(cv,m_,W/2,118,CREAM,shadow=(10,15,8,160),sblur=4,soff=(0,3))-30
mL=fitmask('LEMONS',TITLE,420,1250,10); y=place(cv,mL,W/2,y,foil(mL),glow=G)-95
mA=text_mask('&',font(TITLE,230)); y=place(cv,mA,W/2,y,foil(mA),glow=G)-90
mT=fitmask('LOOSE THREADS',TITLE,240,1330,4); y=place(cv,mT,W/2,y,foil(mT),glow=G)
print('title bottom',y)
a=np.array(art)[:,:,3]; bot=np.where(a[:,400:1648].max(1)>40)[0].max(); print('art bottom',bot)
yb=bot+2
m_=text_mask('THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE',font('CinzelVar.ttf',40,600),tracking=8); yb=place(cv,m_,W/2,yb,CREAM,shadow=(10,15,8,170),sblur=4,soff=(0,3))
mD=text_mask('DIANA MORETTI',font(authfont,118),tracking=26); yb=place(cv,mD,W/2,yb-36,foil(mD),glow=((255,214,140),20,0.2))
print('author bottom',yb)
cv.convert('RGB').save(out,quality=95)
