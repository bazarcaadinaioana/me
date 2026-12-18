from lib import *
import sys
rng=np.random.default_rng(4)
y_,x_=np.mgrid[0:H,0:W].astype(np.float32)
d=np.sqrt(((x_-W/2)/(W*0.62))**2+((y_-H*0.45)/(H*0.62))**2).clip(0,1.2)
C0=np.array([251,246,232],np.float32); C1=np.array([170,192,212],np.float32)
t=(d**1.6).clip(0,1)[...,None]
bg=C0*(1-t)+C1*t
g=np.array(Image.fromarray((rng.normal(0,1,(H,W))*20+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)),np.float32)-128
bg=bg+g[...,None]*0.25
cv=Image.fromarray(bg.clip(0,255).astype(np.uint8)).convert('RGBA')
art=Image.open('M1_s.png').convert('RGBA')
sh=art.split()[3].filter(ImageFilter.GaussianBlur(10)); s=Image.new('RGBA',(W,H),(60,70,90,0)); s.putalpha(sh.point(lambda v:int(v*0.35))); cv.alpha_composite(s,(8,14))
cv.alpha_composite(art)
TITLE='CinzelDecorative-Bold.ttf'
BLUE=[(0,(70,110,160)),(0.35,(30,62,112)),(0.55,(14,36,78)),(0.75,(40,80,132)),(1,(12,30,66))]
DEEP=(20,44,88)
def fitmask(txt,fn,size,maxw,tr):
    while True:
        mm=text_mask(txt,font(fn,size),tracking=tr)
        if mm.size[0]-80<=maxw: return mm
        size-=4
shd=(40,40,60,120)
m_=text_mask('DIANA MORETTI',font('CormorantSC-SemiBold.ttf',132),tracking=26); y=place(cv,m_,W/2,75,foil(m_,BLUE),shadow=shd,sblur=6,soff=(0,5))
y+=55
mL=fitmask('LEMONS',TITLE,470,1340,10); y=place(cv,mL,W/2,y,foil(mL,BLUE),shadow=shd,sblur=10,soff=(0,9),glow=((255,255,250),26,0.9))-115
mA=text_mask('&',font(TITLE,240)); y=place(cv,mA,W/2,y,foil(mA,BLUE),shadow=shd,sblur=8,soff=(0,7),glow=((255,255,250),22,0.9))-105
mT=fitmask('LOOSE',TITLE,440,1180,8); y=place(cv,mT,W/2,y,foil(mT,BLUE),shadow=shd,sblur=10,soff=(0,9),glow=((255,255,250),26,0.9))-115
mT=fitmask('THREADS',TITLE,440,1380,8); y=place(cv,mT,W/2,y,foil(mT,BLUE),shadow=shd,sblur=10,soff=(0,9),glow=((255,255,250),26,0.9))-30
print('title bottom',y)
m_=text_mask('A COZY MIDLIFE FANTASY',font('CinzelVar.ttf',44,600),tracking=14); y=place(cv,m_,W/2,y+20,DEEP,shadow=None)-40
m_=text_mask('THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE',font('CinzelVar.ttf',31,600),tracking=5); y=place(cv,m_,W/2,y,DEEP,shadow=None)
print('series bottom',y)
cv.convert('RGB').save(sys.argv[1],quality=95)
