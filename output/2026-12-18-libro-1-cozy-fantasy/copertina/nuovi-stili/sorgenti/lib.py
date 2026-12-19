import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/tmp/claude-0/s/008400734252/scratchpad/cover/fonts/'
W,H=2048,3072
def font(name,size,wght=None):
    f=ImageFont.truetype(FD+name,size,layout_engine=ImageFont.Layout.RAQM)
    if wght:
        try: f.set_variation_by_axes([wght] if 'opsz' not in name else [11,wght])
        except Exception as e: pass
    return f
def background(color=(62,82,52)):
    rng=np.random.default_rng(3)
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    # gentle radial light, centered upper-middle
    d=np.sqrt(((x-W/2)/W)**2+((y-H*0.38)/H)**2)
    light=1.10-0.32*np.clip(d,0,1)**1.4
    base=np.array(color,np.float32)[None,None,:]*light[...,None]
    # fine even paper grain
    g=rng.normal(0,1,(H,W)).astype(np.float32)
    g=np.array(Image.fromarray(((g*20)+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)),np.float32)-128
    g2=np.array(Image.fromarray((rng.normal(0,1,(H//8,W//8))*30+128).clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)),np.float32)-128
    out=base+g[...,None]*0.35+g2[...,None]*0.10
    return Image.fromarray(out.clip(0,255).astype(np.uint8)).convert('RGBA')
def text_mask(text,f,tracking=0):
    # tracking in px via per-char drawing using raqm advance; tracking 0 uses native kerning
    asc,desc=f.getmetrics(); pad=200
    if tracking==0:
        w=int(f.getlength(text))+2*pad
        m=Image.new('L',(w,asc+desc+2*pad),0); ImageDraw.Draw(m).text((pad,pad),text,font=f,fill=255)
    else:
        w=int(f.getlength(text)+tracking*len(text))+2*pad
        m=Image.new('L',(w,asc+desc+2*pad),0); d=ImageDraw.Draw(m); x=pad
        for i,c in enumerate(text):
            d.text((x,pad),c,font=f,fill=255)
            nxt=text[i:i+2]
            adv=f.getlength(nxt)-f.getlength(text[i+1]) if len(nxt)==2 else f.getlength(c)
            x+=adv+tracking
    b=m.getbbox(); return m.crop((b[0]-40,b[1]-40,b[2]+40,b[3]+40))
def foil(mask,stops=None,emboss=True):
    a=np.array(mask,np.float32)/255
    h,w=a.shape
    stops=stops or [(0,(250,230,170)),(0.30,(222,178,92)),(0.52,(168,118,44)),(0.70,(226,186,102)),(1,(150,100,36))]
    t=np.linspace(0,1,h)
    ts=[p[0] for p in stops]
    colv=np.stack([np.interp(t,ts,[p[1][k] for p in stops]) for k in range(3)],-1)
    col=np.repeat(colv[:,None,:],w,axis=1).astype(np.float32)
    # metallic micro-texture
    rng=np.random.default_rng(5); n=rng.normal(0,1,(h,w)).astype(np.float32)
    n=np.array(Image.fromarray((n*40+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)),np.float32)/128-1
    col*= (1+0.07*n[...,None])
    if emboss:
        hgt=np.array(mask.filter(ImageFilter.GaussianBlur(5)),np.float32)/255
        gy,gx=np.gradient(hgt)
        shade=(-gx*0.7-gy*0.7)*18
        col+=np.clip(shade,-1,1)[...,None]*np.array([70,60,40])
    rgba=np.dstack([col.clip(0,255),a*255]).astype(np.uint8)
    return Image.fromarray(rgba,'RGBA')
def place(cv,mask,cx,y,fill,shadow=(18,24,14,170),soff=(0,8),sblur=10,glow=None):
    x=int(cx-mask.size[0]/2)
    P=int(3*max(glow[1] if glow else 0, sblur if shadow else 0))+abs(soff[1])+4
    pm=Image.new('L',(mask.size[0]+2*P,mask.size[1]+2*P),0); pm.paste(mask,(P,P))
    if glow:
        g=pm.filter(ImageFilter.GaussianBlur(glow[1])); c=Image.new('RGBA',pm.size,glow[0]+(0,)); c.putalpha(g.point(lambda v:int(v*glow[2]))); cv.alpha_composite(c,(x-P,y-P))
    if shadow:
        s_=pm.filter(ImageFilter.GaussianBlur(sblur)); c=Image.new('RGBA',pm.size,shadow[:3]+(0,)); c.putalpha(s_.point(lambda v:int(v*shadow[3]/255))); cv.alpha_composite(c,(x-P+soff[0],y-P+soff[1]))
    if isinstance(fill,tuple):
        c=Image.new('RGBA',mask.size,fill+(0,)); c.putalpha(mask); cv.alpha_composite(c,(x,y))
    else:
        cv.alpha_composite(fill,(x,y))
    return y+mask.size[1]
