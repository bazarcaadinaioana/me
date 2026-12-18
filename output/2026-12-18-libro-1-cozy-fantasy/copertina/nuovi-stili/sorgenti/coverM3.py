from lib import *
import sys, math
name=sys.argv[1]; C0=tuple(map(int,sys.argv[2].split(','))); C1=tuple(map(int,sys.argv[3].split(',')))
rng=np.random.default_rng(4)
y_,x_=np.mgrid[0:H,0:W].astype(np.float32)
d=np.sqrt(((x_-W/2)/(W*0.6))**2+((y_-H*0.33)/(H*0.6))**2).clip(0,1.3)
t=(d**1.3).clip(0,1)[...,None]
bg=np.array(C0,np.float32)*(1-t)+np.array(C1,np.float32)*t
g=np.array(Image.fromarray((rng.normal(0,1,(H,W))*20+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)),np.float32)-128
bg=bg+g[...,None]*0.3
import os
cv=Image.new('RGBA',(W,H),(0,0,0,0)) if os.environ.get('FG') else Image.fromarray(bg.clip(0,255).astype(np.uint8)).convert('RGBA')
SC=float(sys.argv[4]) if len(sys.argv)>4 else 0.95
OY=int(sys.argv[8]) if len(sys.argv)>8 else 40
a0=Image.open(sys.argv[7] if len(sys.argv)>7 else 'N2.png').convert('RGBA')
r=a0.resize((int(W*SC),int(H*SC)),Image.LANCZOS)
art=Image.new('RGBA',(W,H),(0,0,0,0)); art.alpha_composite(r,((W-r.size[0])//2,OY))
_al=np.asarray(art)[:,:,3]>30
SPOOLTOP=int(np.where(_al[:,760:1290].any(1))[0].min()); ARTBOT=int(np.where(_al.any(1))[0].max())
# warm glow behind ornaments for magic
gl=art.split()[3].filter(ImageFilter.GaussianBlur(30)); c=Image.new('RGBA',(W,H),(255,206,120,0)); c.putalpha(gl.point(lambda v:int(v*0.35))); cv.alpha_composite(c)
sh=art.split()[3].filter(ImageFilter.GaussianBlur(10)); s=Image.new('RGBA',(W,H),(0,0,10,0)); s.putalpha(sh.point(lambda v:int(v*0.55))); cv.alpha_composite(s,(8,14))
cv.alpha_composite(art)
# sparkles
def star(cv,x,y,r,a=1.0):
    S=int(r*8); m=Image.new('L',(S,S),0); dd=ImageDraw.Draw(m); c=S/2
    dd.polygon([(c,c-r*3),(c+r*0.35,c-r*0.35),(c+r*3,c),(c+r*0.35,c+r*0.35),(c,c+r*3),(c-r*0.35,c+r*0.35),(c-r*3,c),(c-r*0.35,c-r*0.35)],fill=int(255*a))
    dd.ellipse((c-r*0.6,c-r*0.6,c+r*0.6,c+r*0.6),fill=int(255*a))
    glow=m.filter(ImageFilter.GaussianBlur(r*1.2))
    for mm,col,k in ((glow,(255,214,140),0.9),(m,(255,250,230),1)):
        L=Image.new('RGBA',(S,S),col+(0,)); L.putalpha(mm.point(lambda v:int(v*k))); cv.alpha_composite(L,(int(x-c),int(y-c)))
TB=float(sys.argv[5]) if len(sys.argv)>5 else 1660
alpha=np.asarray(art.split()[3])
pts=0
while pts<70:
    x=rng.uniform(150,W-150); y=rng.uniform(250,2900)
    if alpha[int(y),int(x)]>10: continue
    if 480<x<1570 and 250<y<1650 and rng.random()<0.7: continue
    if 400<x<1650 and (y<230 or y>ARTBOT-20): continue
    r=float(rng.choice([2,2,3,3,4,6,9])); star(cv,x,y,r,rng.uniform(0.6,1)); pts+=1
for _ in range(260):
    x=rng.uniform(120,W-120); y=rng.uniform(200,2950)
    if alpha[int(y),int(x)]>10: continue
    if 400<x<1650 and (y<230 or y>ARTBOT-20): continue
    rr=rng.uniform(1,2.6); dd=ImageDraw.Draw(cv); dd.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(255,230,170,int(rng.uniform(90,220))))
TITLE='CinzelDecorative-Bold.ttf'
IVORY=[(0,(255,252,240)),(0.45,(252,240,214)),(0.75,(240,220,176)),(1,(226,198,146))]
def fitmask(txt,fn,size,maxw,tr):
    while True:
        mm=text_mask(txt,font(fn,size),tracking=tr)
        if mm.size[0]-80<=maxw: return mm
        size-=4
def fancy(mask,y):
    st=mask.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(0.8))
    x=int(W/2-mask.size[0]/2)
    place(cv,st,W/2,y,foil(st),shadow=(0,0,12,200),sblur=14,soff=(0,10),glow=((255,200,110),30,0.55))
    cv.alpha_composite(foil(mask,IVORY),(x,y))
    return y+mask.size[1]
CREAM=(250,238,206)
TOPGAP=int(sys.argv[6]) if len(sys.argv)>6 else 120
m_=text_mask('THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE',font('CinzelVar.ttf',30,650),tracking=5); y=place(cv,m_,W/2,62,CREAM,shadow=(0,0,12,200),sblur=4,soff=(0,3))-36
m_=text_mask('A COZY MIDLIFE FANTASY',font('CinzelVar.ttf',40,600),tracking=12); y=place(cv,m_,W/2,y,CREAM,shadow=(0,0,12,200),sblur=4,soff=(0,3))+TOPGAP
y=fancy(fitmask('LEMONS',TITLE,540,1420,10),y)-130
y=fancy(text_mask('&',font(TITLE,270)),y)-118
y=fancy(fitmask('LOOSE',TITLE,500,1280,8),y)-130
y=fancy(fitmask('THREADS',TITLE,500,1460,8),y)-10
y=y+30
pass
print(name,'series bottom',y,'spool top',SPOOLTOP,'art bottom',ARTBOT)
m_=text_mask('DIANA MORETTI',font('CormorantSC-SemiBold.ttf',138),tracking=28); yb=place(cv,m_,W/2,ARTBOT+40,foil(m_),shadow=(0,0,12,210),sblur=6,soff=(0,5),glow=((255,200,110),18,0.35)); print('author bottom',yb)
cv.save(name) if os.environ.get('FG') else cv.convert('RGB').save(name,quality=95)
