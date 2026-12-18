from lib import *
import sys
out=sys.argv[1]
BGC=(2,56,60)
cv=background(BGC)
# gold double border
bd=Image.new('L',(W,H),0); d=ImageDraw.Draw(bd); m=70
d.rectangle((m,m,W-m,H-m),outline=255,width=5); d.rectangle((m+18,m+18,W-m-18,H-m-18),outline=255,width=2)
cv.alpha_composite(foil(bd,emboss=False))
CREAM=(240,228,196)
TITLE='CinzelDecorative-Bold.ttf'
def fitmask(txt,fn,size,maxw,tr):
    while True:
        mm=text_mask(txt,font(fn,size),tracking=tr)
        if mm.size[0]-80<=maxw: return mm
        size-=4
G=((255,214,140),34,0.30)
m_=text_mask('A COZY MIDLIFE FANTASY',font('CinzelVar.ttf',52,600),tracking=18); y=place(cv,m_,W/2,130,CREAM,shadow=(0,10,10,170),sblur=4,soff=(0,3))-20
mL=fitmask('LEMONS',TITLE,520,float(sys.argv[2]) if len(sys.argv)>2 else 1560,10); y=place(cv,mL,W/2,y,foil(mL),shadow=(0,12,14,190),glow=G)-110
mA=text_mask('&',font(TITLE,250)); y=place(cv,mA,W/2,y,foil(mA),shadow=(0,12,14,190),glow=G)-105
mT=fitmask('LOOSE THREADS',TITLE,300,1660,4); y=place(cv,mT,W/2,y,foil(mT),shadow=(0,12,14,190),glow=G)-40
print('title bottom',y)
# wreath from e4
src=Image.open('../e4.png').convert('RGB')
cx,cy,rx,ry=517,775,455,505          # ellipse around wreath in source px
crop=src.crop((cx-rx,cy-ry,cx+rx,cy+ry))
mk=Image.new('L',crop.size,0); ImageDraw.Draw(mk).ellipse((40,40,crop.size[0]-40,crop.size[1]-40),fill=255); mk=mk.filter(ImageFilter.GaussianBlur(28))
bottom_limit=2600
top=y+10; s=min((bottom_limit-top)/crop.size[1], 1500/crop.size[0]); print('scale',s)
nw,nh=int(crop.size[0]*s),int(crop.size[1]*s)
crop=crop.resize((nw,nh),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)); mk=mk.resize((nw,nh),Image.LANCZOS)
px,py=(W-nw)//2,top+(bottom_limit-top-nh)//2
# match bg tone in feather ring
a=np.asarray(crop,np.float32); mm=np.asarray(mk,np.float32)/255
ring=(mm>0.15)&(mm<0.6)
canvas=np.asarray(cv.convert('RGB'),np.float32)[py:py+nh,px:px+nw]
off=canvas[ring].mean(0)-a[ring].mean(0); print('offset',off)
w8=(1-mm)[...,None]*0.0+1
a=(a+off*0.9).clip(0,255).astype(np.uint8)
patch=Image.fromarray(a).convert('RGBA'); patch.putalpha(mk)
cv.alpha_composite(patch,(px,py))
yb=py+nh-25
m_=text_mask('THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE',font('CinzelVar.ttf',42,600),tracking=8); yb=place(cv,m_,W/2,yb,CREAM,shadow=(0,10,10,170),sblur=4,soff=(0,3))
mD=text_mask('DIANA MORETTI',font('CormorantSC-SemiBold.ttf',128),tracking=28); yb=place(cv,mD,W/2,yb-34,foil(mD),shadow=(0,12,14,190),glow=((255,214,140),20,0.22))
print('author bottom',yb)
cv.convert('RGB').save(out,quality=95)
