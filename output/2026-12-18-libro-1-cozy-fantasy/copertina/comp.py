import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
FD='/tmp/claude-0/s/008400734252/scratchpad/cover/fonts/'
SRC='/tmp/claude-0/s/008400734252/scratchpad/cover/'
W,H=1600,2560
def F(n,s): return ImageFont.truetype(FD+n+'.ttf',s)
def base(name):
    im=Image.open(SRC+name).convert('RGB'); w,h=im.size
    return im.crop((32,0,w-32,h)).resize((W,H),Image.LANCZOS).convert('RGBA')
def tmask(text,font,track=0):
    tw=font.getlength(text)+track*(len(text)-1)
    asc,desc=font.getmetrics()
    m=Image.new('L',(int(tw)+200,asc+desc+120),0); d=ImageDraw.Draw(m); x=100
    if track==0: d.text((x,40),text,font=font,fill=255)
    else:
        for c in text:
            d.text((x,40),c,font=font,fill=255); x+=font.getlength(c)+track
    b=m.getbbox(); return m.crop((b[0]-12,b[1]-12,b[2]+12,b[3]+12))
def fit(text,name,size,maxw,track=0):
    while True:
        f=F(name,size); m=tmask(text,f,track)
        if m.size[0]-24<=maxw: return m
        size-=4
def grad(size,stops):
    w,h=size; g=Image.new('RGB',(1,h))
    for y in range(h):
        t=y/max(1,h-1)
        for i in range(len(stops)-1):
            if stops[i][0]<=t<=stops[i+1][0]:
                a,b=stops[i],stops[i+1]; u=(t-a[0])/(b[0]-a[0]+1e-9)
                g.putpixel((0,y),tuple(int(a[1][k]+(b[1][k]-a[1][k])*u) for k in range(3))); break
    return g.resize((w,h))
GOLD=[(0,(255,236,170)),(0.35,(232,186,88)),(0.55,(176,122,36)),(0.75,(236,196,104)),(1,(150,98,28))]
BRONZE=[(0,(176,120,48)),(0.4,(140,88,28)),(0.6,(104,62,18)),(1,(150,98,40))]
def paste_text(cv,m,cx,y,stops,shadow=(0,0,0,150),glow=None,stroke=None,noise=True):
    w,h=m.size; x=int(cx-w/2)
    pad=60
    if glow:
        gl=Image.new('L',(w+2*pad,h+2*pad),0); gl.paste(m,(pad,pad)); gl=gl.filter(ImageFilter.GaussianBlur(glow[1]))
        col=Image.new('RGBA',gl.size,glow[0]+(0,)); col.putalpha(gl.point(lambda v:min(255,int(v*glow[2]))))
        cv.alpha_composite(col,(x-pad,y-pad))
    if shadow:
        sh=Image.new('L',(w+2*pad,h+2*pad),0); sh.paste(m,(pad,pad)); sh=sh.filter(ImageFilter.GaussianBlur(6))
        col=Image.new('RGBA',sh.size,shadow[:3]+(0,)); col.putalpha(sh.point(lambda v:int(v*shadow[3]/255)))
        cv.alpha_composite(col,(x-pad+4,y-pad+6))
    if stroke:
        st=m.filter(ImageFilter.MaxFilter(2*stroke[1]+1))
        col=Image.new('RGBA',m.size,stroke[0]+(0,)); col.putalpha(st); cv.alpha_composite(col,(x,y))
    fill=grad(m.size,stops).convert('RGBA')
    if noise:
        random.seed(1); n=Image.effect_noise(m.size,40).filter(ImageFilter.GaussianBlur(1))
        fill=Image.blend(fill,Image.merge('RGBA',[ImageChops.multiply(c,n.point(lambda v:200+v//5)) for c in fill.convert('RGB').split()]+[Image.new('L',m.size,255)]),0.5)
    # bevel highlight: top-edge
    hi=ImageChops.subtract(m,m.transform(m.size,Image.AFFINE,(1,0,0,0,1,-3))).filter(ImageFilter.GaussianBlur(1))
    fill.putalpha(m); cv.alpha_composite(fill,(x,y))
    hl=Image.new('RGBA',m.size,(255,250,225,0)); hl.putalpha(hi.point(lambda v:int(v*0.6))); cv.alpha_composite(hl,(x,y))
    return y+h
def soft(cv,box,color,blur,alpha):
    l=Image.new('L',cv.size,0); ImageDraw.Draw(l).ellipse(box,fill=alpha); l=l.filter(ImageFilter.GaussianBlur(blur))
    c=Image.new('RGBA',cv.size,color+(0,)); c.putalpha(l); cv.alpha_composite(c)
