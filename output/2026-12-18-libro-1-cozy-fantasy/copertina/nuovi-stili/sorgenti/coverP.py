from lib import *
import sys
cv=Image.open('P1.png').convert('RGBA')
CREAM=(250,240,216); NAVY=(14,42,72)
TITLE='CinzelDecorative-Bold.ttf'
def fitmask(txt,fn,size,maxw,tr):
    while True:
        mm=text_mask(txt,font(fn,size),tracking=tr)
        if mm.size[0]-80<=maxw: return mm
        size-=4
warm=[(0,(255,247,226)),(0.5,(250,236,205)),(1,(236,214,170))]
sh=(6,22,40,200)
m_=text_mask('A COZY MIDLIFE FANTASY',font('CinzelVar.ttf',50,600),tracking=18); y=place(cv,m_,W/2,200,CREAM,shadow=sh,sblur=6,soff=(0,4))-10
mL=fitmask('LEMONS',TITLE,440,1270,10); y=place(cv,mL,W/2,y,foil(mL,warm,emboss=False),shadow=sh,sblur=14,soff=(0,8))-110
mA=text_mask('&',font(TITLE,230)); y=place(cv,mA,W/2,y,foil(mA,warm,emboss=False),shadow=sh,sblur=12,soff=(0,6))-100
mT=fitmask('LOOSE THREADS',TITLE,260,1380,4); y=place(cv,mT,W/2,y,foil(mT,warm,emboss=False),shadow=sh,sblur=14,soff=(0,8))
print('title bottom',y)
yb=2655
m_=text_mask('THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE',font('CinzelVar.ttf',42,600),tracking=8); yb=place(cv,m_,W/2,yb,NAVY,shadow=None)
mD=text_mask('DIANA MORETTI',font('CormorantSC-SemiBold.ttf',150),tracking=30); yb=place(cv,mD,W/2,yb-30,NAVY,shadow=(120,30,30,90),sblur=3,soff=(0,3))
print('author bottom',yb)
cv.convert('RGB').save(sys.argv[1],quality=95)
