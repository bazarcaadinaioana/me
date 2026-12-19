import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/tmp/claude-0/s/008400734252/scratchpad/cover/fonts/'
S=2; W,H=2048*S,3072*S
name=sys.argv[1]; C0=tuple(map(int,sys.argv[2].split(','))); C1=tuple(map(int,sys.argv[3].split(',')))
GLOWC=tuple(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else (255,206,120)
FGONLY=os.environ.get('FG')
k=lambda v:int(round(v*S))
def font(n,size,wght=None):
    f=ImageFont.truetype(FD+n,k(size),layout_engine=ImageFont.Layout.RAQM)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
rng=np.random.default_rng(4)
# ---- background (computed at half res then upscaled smoothly: it is a gradient)
h2,w2=H//4,W//4
y_,x_=np.mgrid[0:h2,0:w2].astype(np.float32)
d=np.sqrt(((x_-w2/2)/(w2*0.6))**2+((y_-h2*0.33)/(h2*0.6))**2).clip(0,1.3)
t=(d**1.3).clip(0,1)[...,None]
bg=np.array(C0,np.float32)*(1-t)+np.array(C1,np.float32)*t
bgI=Image.fromarray(bg.clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
bgA=np.asarray(bgI).astype(np.float32)
g=np.array(Image.fromarray((rng.normal(0,1,(H,W))*20+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9*S)),np.float32)-128
bgA=bgA+g[...,None]*0.22
cv=Image.new('RGBA',(W,H),(0,0,0,0)) if FGONLY else Image.fromarray(bgA.clip(0,255).astype(np.uint8)).convert('RGBA')
# ---- art
SC=0.95; OY=k(40)
a0=Image.open(sys.argv[5] if len(sys.argv)>5 else 'R3.png').convert('RGBA')
r=a0.resize((int(W*SC),int(H*SC)),Image.LANCZOS)
rgb=r.convert('RGB').filter(ImageFilter.UnsharpMask(radius=2.2,percent=70,threshold=2)); rgb.putalpha(r.split()[3]); r=rgb
art=Image.new('RGBA',(W,H),(0,0,0,0)); art.alpha_composite(r,((W-r.size[0])//2,OY))
al=art.split()[3]; _al=np.asarray(al)>30
ARTBOT=int(np.where(_al.any(1))[0].max())
gl=al.filter(ImageFilter.GaussianBlur(k(30))); c=Image.new('RGBA',(W,H),GLOWC+(0,)); c.putalpha(gl.point(lambda v:int(v*0.14))); cv.alpha_composite(c)
sh=al.filter(ImageFilter.GaussianBlur(k(10))); s_=Image.new('RGBA',(W,H),(0,0,10,0)); s_.putalpha(sh.point(lambda v:int(v*0.55))); cv.alpha_composite(s_,(k(8),k(14)))
cv.alpha_composite(art)
# ---- sparkles (white)
def star(x,y,r,a=1.0):
    Sz=int(r*8); m=Image.new('L',(Sz,Sz),0); dd=ImageDraw.Draw(m); c=Sz/2
    dd.polygon([(c,c-r*3),(c+r*0.33,c-r*0.33),(c+r*3,c),(c+r*0.33,c+r*0.33),(c,c+r*3),(c-r*0.33,c+r*0.33),(c-r*3,c),(c-r*0.33,c-r*0.33)],fill=int(255*a))
    dd.ellipse((c-r*0.55,c-r*0.55,c+r*0.55,c+r*0.55),fill=int(255*a))
    glw=m.filter(ImageFilter.GaussianBlur(r*1.2))
    for mm,col,kk in ((glw,(255,236,190),0.8),(m,(255,253,245),1)):
        L=Image.new('RGBA',(Sz,Sz),col+(0,)); L.putalpha(mm.point(lambda v:int(v*kk))); cv.alpha_composite(L,(int(x-c),int(y-c)))
alpha=np.asarray(al)
pts=0
while pts<70:
    x=rng.uniform(150,1898); y=rng.uniform(250,2900)
    if alpha[k(y),k(x)]>10: continue
    if 480<x<1570 and 250<y<1650 and rng.random()<0.7: continue
    if 400<x<1650 and (y<230 or y>ARTBOT/S-20): continue
    rr=float(rng.choice([2,2,3,3,4,6,9])); star(k(x),k(y),rr*S,rng.uniform(0.6,1)); pts+=1
dd=ImageDraw.Draw(cv)
for _ in range(260):
    x=rng.uniform(120,1928); y=rng.uniform(200,2950)
    if alpha[k(y),k(x)]>10: continue
    if 400<x<1650 and (y<230 or y>ARTBOT/S-20): continue
    rr=rng.uniform(1,2.6)*S; dd.ellipse((k(x)-rr,k(y)-rr,k(x)+rr,k(y)+rr),fill=(255,248,225,int(rng.uniform(90,220))))
# ---- typography
def masks(text,f,tracking,strokes):
    """returns list of L masks (one per stroke width) on a common canvas, cropped to the largest"""
    pad=k(150); asc,desc=f.getmetrics()
    w=int(f.getlength(text)+tracking*len(text))+2*pad; h=asc+desc+2*pad
    out=[]
    for sw in strokes:
        m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m); x=pad
        for i,ch in enumerate(text):
            d.text((x,pad),ch,font=f,fill=255,stroke_width=sw,stroke_fill=255)
            nxt=text[i:i+2]
            x+=(f.getlength(nxt)-f.getlength(text[i+1]) if len(nxt)==2 else f.getlength(ch))+tracking
        out.append(m)
    b=out[-1].getbbox(); m2=k(60)
    box=(b[0]-m2,b[1]-m2,b[2]+m2,b[3]+m2)
    return [m.crop(box) for m in out]
def gradfill(mask,stops,bevel=0,bev_amt=1.0,light=(-0.7,-0.7),tex=0.0):
    a=np.asarray(mask,np.float32)/255; h,w=a.shape
    tt=np.linspace(0,1,h); ts=[p[0] for p in stops]
    col=np.stack([np.interp(tt,ts,[p[1][j] for p in stops]) for j in range(3)],-1)[:,None,:].repeat(w,1).astype(np.float32)
    if tex:
        n=rng.normal(0,1,(h,w)).astype(np.float32)
        n=np.array(Image.fromarray((n*40+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0*S)),np.float32)/128-1
        col*=(1+tex*n[...,None])
    if bevel:
        hg=np.array(mask.filter(ImageFilter.GaussianBlur(bevel)),np.float32)/255
        gy,gx=np.gradient(hg); sh=(gx*light[0]+gy*light[1])*bevel*2.2
        sh=np.clip(sh,-1,1)
        col+=np.where(sh[...,None]>0, sh[...,None]*np.array([255,240,200])*0.55*bev_amt, sh[...,None]*np.array([120,95,60])*0.9*bev_amt)
    return Image.fromarray(np.dstack([col.clip(0,255),a*255]).astype(np.uint8),'RGBA')
def soft(mask,blur,color,op,off=(0,0)):
    P=int(blur*3)+abs(off[1])+4
    pm=Image.new('L',(mask.size[0]+2*P,mask.size[1]+2*P),0); pm.paste(mask,(P,P))
    g=pm.filter(ImageFilter.GaussianBlur(blur)); L=Image.new('RGBA',pm.size,color+(0,)); L.putalpha(g.point(lambda v:int(v*op))); return L,P
IVORY=[(0,(255,255,250)),(0.38,(255,248,230)),(0.7,(246,228,190)),(1,(226,196,140))]
GOLD=[(0,(255,240,180)),(0.25,(240,200,105)),(0.5,(170,116,36)),(0.7,(244,204,112)),(1,(150,96,28))]
FTITLE='CinzelDecorative-Bold.ttf'
TM=[]
def title_line(text,size,maxw,tr,y):
    while True:
        f=font(FTITLE,size); rim=max(3,int(size*0.018)); 
        face,gold,dark=masks(text,f,k(tr),[0,k(rim),k(rim)+2*S])
        if face.getbbox()[2]-face.getbbox()[0]<=k(maxw): break
        size-=4
    x=(W-face.size[0])//2
    L,P=soft(dark,k(24),(255,205,120),0.26); cv.alpha_composite(L,(x-P,y-P))              # warm glow
    TM.append((x,y,np.asarray(dark)>40))
    L,P=soft(dark,k(10),(0,0,14),0.75,(0,k(9))); cv.alpha_composite(L,(x-P,y-P+k(9)))      # drop shadow
    darkL=Image.new('RGBA',dark.size,(36,20,4,0)); darkL.putalpha(dark); cv.alpha_composite(darkL,(x,y))  # hairline
    cv.alpha_composite(gradfill(gold,GOLD,bevel=k(1.6),bev_amt=1.1,tex=0.0),(x,y))       # gold rim
    # thin inner shadow line where face meets rim
    inner=face.filter(ImageFilter.MinFilter(3)); edge=Image.fromarray((np.asarray(face,np.float32)-np.asarray(inner,np.float32)).clip(0,255).astype(np.uint8))
    cv.alpha_composite(gradfill(face,IVORY,bevel=k(3),bev_amt=1.05,tex=0.0),(x,y))
    eL=Image.new('RGBA',face.size,(120,84,30,0)); eL.putalpha(edge.point(lambda v:int(v*0.35))); cv.alpha_composite(eL,(x,y))
    return y+face.size[1]
def small_line(text,fn,size,wght,tr,y,col):
    f=font(fn,size,wght); (m,)=masks(text,f,k(tr),[0])
    x=(W-m.size[0])//2
    L,P=soft(m,k(4),(0,0,12),0.8,(0,k(3))); cv.alpha_composite(L,(x-P,y-P+k(3)))
    c=Image.new('RGBA',m.size,col+(0,)); c.putalpha(m); cv.alpha_composite(c,(x,y)); return y+m.size[1]
CREAM=(252,242,214)
y=small_line('THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE','CinzelVar.ttf',30,650,5,k(62)-k(60)+k(40),CREAM)-k(36)-k(80)+k(40)
y=small_line('A COZY MIDLIFE FANTASY','CinzelVar.ttf',40,600,12,y,CREAM)+k(230)-k(80)
import os as _o
G=[int(v) for v in _o.environ.get('GAPS','150,140,150').split(',')]
MW=[int(v) for v in _o.environ.get('MAXW','1420,1280,1460').split(',')]
y+=k(int(_o.environ.get('TOPADJ','0')))
y=title_line('LEMONS',540,MW[0],10,y)-k(G[0])
y=title_line('&',int(_o.environ.get('AMP','270')),999,0,y)-k(G[1])
y=title_line('LOOSE',500,MW[1],8,y)-k(G[2])
y=title_line('THREADS',500,MW[2],8,y)
# overlap checks
full=[]
for (x0,y0,m) in TM:
    Z=np.zeros((H,W),bool); h_,w_=m.shape; Z[y0:y0+h_,x0:x0+w_]=m[:H-y0,:W-x0] if y0+h_>H else m; full.append(Z)
artm=np.asarray(al)>30
print('overlap art', [int((Z&artm).sum()) for Z in full])
print('overlap lines', [int((full[i]&full[i+1]).sum()) for i in range(3)])
print('title bottom',y/S,'art bottom',ARTBOT/S)
# author
f=font('CormorantSC-SemiBold.ttf',138); face,rimm=masks('DIANA MORETTI',f,k(28),[0,max(2,S)])
x=(W-face.size[0])//2; ya=ARTBOT+k(40)-k(60)+k(40)
L,P=soft(rimm,k(18),(255,200,110),0.35); cv.alpha_composite(L,(x-P,ya-P))
L,P=soft(rimm,k(6),(0,0,12),0.8,(0,k(5))); cv.alpha_composite(L,(x-P,ya-P+k(5)))
dl=Image.new('RGBA',rimm.size,(60,36,8,0)); dl.putalpha(rimm); cv.alpha_composite(dl,(x,ya))
cv.alpha_composite(gradfill(face,GOLD,bevel=k(2),bev_amt=0.9,tex=0.03),(x,ya))
print('author bottom',(ya+face.size[1])/S)
if FGONLY: cv.save(name)
else:
    cv.convert('RGB').save(name.replace('.jpg','-4096.png'))
    cv.convert('RGB').resize((2560,3840),Image.LANCZOS).save(name,quality=96)
