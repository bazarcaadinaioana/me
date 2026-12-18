from lib import *
import sys
bg=background((60,80,50))
art=Image.open('art1.png').convert('RGBA').resize((W,H),Image.LANCZOS)
cv=bg.copy()
# thin gold border with small inset
bd=Image.new('L',(W,H),0); d=ImageDraw.Draw(bd); m=70
d.rectangle((m,m,W-m,H-m),outline=255,width=5); d.rectangle((m+18,m+18,W-m-18,H-m-18),outline=255,width=2)
cv.alpha_composite(foil(bd,emboss=False))
# art
sh=art.split()[3].filter(ImageFilter.GaussianBlur(14)); s=Image.new('RGBA',(W,H),(15,22,12,0)); s.putalpha(sh.point(lambda v:int(v*0.45))); cv.alpha_composite(s,(0,10))
cv.alpha_composite(art)
CREAM=(244,232,200)
TITLE='CinzelDecorative-Bold.ttf'
m_=text_mask('A COZY MIDLIFE FANTASY',font('CinzelVar.ttf',62,600),tracking=14); place(cv,m_,W/2,165,CREAM,shadow=(10,15,8,160),sblur=4,soff=(0,3))
y=300
def fitmask(txt,fn,size,maxw,tr):
    while True:
        mm=text_mask(txt,font(fn,size),tracking=tr)
        if mm.size[0]-80<=maxw: return mm
        size-=6
mL=fitmask('LEMONS',TITLE,330,1250,8); y=place(cv,mL,W/2,y,foil(mL),glow=((255,214,140),30,0.25))-70
mA=text_mask('&',font(TITLE,220)); y=place(cv,mA,W/2,y,foil(mA),glow=((255,214,140),24,0.22))-70
mT=fitmask('LOOSE THREADS',TITLE,200,1330,4); y=place(cv,mT,W/2,y,foil(mT),glow=((255,214,140),26,0.22))
print('title bottom',y)
m_=text_mask('THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE',font('CinzelVar.ttf',36,600),tracking=7); place(cv,m_,W/2,y+12,CREAM,shadow=(10,15,8,160),sblur=4,soff=(0,3))
m_=text_mask('DIANA MORETTI',font('CinzelVar.ttf',112,600),tracking=30); place(cv,m_,W/2,2860,CREAM,shadow=(10,15,8,180),sblur=6,soff=(0,4))
cv.convert('RGB').save(sys.argv[1] if len(sys.argv)>1 else 'draft.jpg',quality=95)
