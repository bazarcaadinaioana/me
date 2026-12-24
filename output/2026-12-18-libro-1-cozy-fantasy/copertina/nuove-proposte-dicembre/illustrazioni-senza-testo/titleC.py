import sys, random, numpy as np; sys.path.insert(0,'.')
from comp import *
src,out,mode=sys.argv[1],sys.argv[2],sys.argv[3]
im=Image.open(src).convert('RGBA').resize((2560,3840),Image.LANCZOS)
W=2560
WHITE=(255,251,240,255); NAVY=(22,40,70,255); GOLD=(255,214,120,255)
FT='Almendra-Bold.ttf'
def hand(L,x,y,s,size,fill,anchor='l',seed=0,tr=0):
    r=random.Random(seed); f=font(FT,size); d=ImageDraw.Draw(L)
    widths=[d.textlength(c,font=f)+tr for c in s]; tot=sum(widths)-tr
    if anchor=='m': x-=tot/2
    if anchor=='r': x-=tot
    for c,wd in zip(s,widths):
        if c==' ': x+=wd; continue
        sz=int(size*r.uniform(0.95,1.06)); g=Image.new('RGBA',(int(size*2.2),int(size*2.2)),(0,0,0,0))
        ImageDraw.Draw(g).text((size*1.1,size*1.1),c,font=font(FT,sz),fill=fill,anchor='ms')
        g=g.rotate(r.uniform(-4,4),resample=Image.BICUBIC,center=(size*1.1,size*1.1))
        L.alpha_composite(g,(int(x+wd/2-size*1.1),int(y+r.uniform(-size*0.03,size*0.03)-size*1.1)))
        x+=wd
def rough(L,seed=3):
    a=np.array(L.split()[3]).astype(float)
    rng=np.random.default_rng(seed); n=rng.random(a.shape)
    n=np.array(Image.fromarray((n*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.6))).astype(float)/255
    a=np.where(n<0.30,a*0.55,a)
    L.putalpha(Image.fromarray(a.clip(0,255).astype('uint8')))
def band(y0,y1,alpha):
    g=np.zeros(3840); y=np.arange(3840)
    if y1>y0: g=np.clip((y-y0)/(y1-y0),0,1)*alpha
    else: g=np.clip((y-y0)/(y1-y0),0,1)*alpha
    G=Image.new('RGBA',im.size,(10,20,40,0)); G.putalpha(Image.fromarray((np.tile(g[:,None],(1,W))*255).astype('uint8'))); im.alpha_composite(G)
band(3200,3840,0.55)
if mode=='C':
    lines=[('LEMONS &',150,760,380),('LOOSE',150,1100,400),('THREADS',150,1430,380)]
    def T(L):
        for i,(s,x,y,sz) in enumerate(lines): hand(L,x,y,s,sz,WHITE,'l',seed=i+1,tr=6)
        rough(L)
    layer(im,T,shadow=(10,30,50,190),blur=16,off=(8,14))
    def S(L):
        draw_line(L,W//2,270,'THE MENDING SHOP OF CASTELLARE · BOOK ONE',font('Cinzel.ttf',54),WHITE,tr=4)
        draw_line(L,W//2,165,'A COZY MIDLIFE FANTASY',font('Cinzel.ttf',64),WHITE,tr=18)
    layer(im,S,shadow=(10,30,50,220),blur=8,off=(3,5))
else:
    lines=[('LEMONS &',1640,640,330),('LOOSE',1640,950,370),('THREADS',1640,1250,330)]
    def T(L):
        for i,(s,x,y,sz) in enumerate(lines): hand(L,x,y,s,sz,WHITE,'m',seed=i+7,tr=6)
        rough(L)
    layer(im,T,shadow=(60,20,40,170),blur=16,off=(8,14))
    def S(L):
        draw_line(L,1640,1420,'THE MENDING SHOP OF CASTELLARE · BOOK ONE',font('Cinzel.ttf',50),WHITE,tr=3,stroke=2,sc=(90,40,60,255))
        draw_line(L,1640,190,'A COZY MIDLIFE FANTASY',font('Cinzel.ttf',60),WHITE,tr=16)
    layer(im,S,shadow=(60,20,40,220),blur=8,off=(3,5))
def A(L): hand(L,W//2,3680,'DIANA MORETTI',210,WHITE,'m',seed=21,tr=14); rough(L,9)
layer(im,A,shadow=(10,20,40,220),blur=14,off=(6,10))
im.convert('RGB').save(out,quality=95)
