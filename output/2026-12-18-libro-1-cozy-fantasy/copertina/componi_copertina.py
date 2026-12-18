from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import sys
import os; FD=os.path.dirname(os.path.abspath(__file__))+"/font/"
src=Image.open(sys.argv[1]).convert("RGB"); w,h=src.size
src=src.crop((32,0,w-32,h)); W,H=1600,2560
img=src.resize((W,H),Image.LANCZOS).convert("RGBA")
ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
pass
img=Image.alpha_composite(img,ov)
def F(n,s,var=None):
    f=ImageFont.truetype(FD+n,s)
    if var: f.set_variation_by_axes(var)
    return f
def gold(size,top=(255,240,170),bot=(222,160,40)):
    g=Image.new("RGBA",size)
    gd=ImageDraw.Draw(g)
    for y in range(size[1]):
        t=y/max(1,size[1]-1); c=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
        gd.line([(0,y),(size[0],y)],fill=c+(255,))
    return g
def text(y,txt,f,style="gold",glow=(255,210,90),tracking=0,shadow=True):
    m=Image.new("L",(W,H),0); md=ImageDraw.Draw(m)
    tw=sum(md.textlength(c,font=f) for c in txt)+tracking*(len(txt)-1) if tracking else md.textlength(txt,font=f)
    x=(W-tw)/2
    if tracking:
        cx=x
        for c in txt: md.text((cx,y),c,font=f,fill=255); cx+=md.textlength(c,font=f)+tracking
    else: md.text((x,y),txt,font=f,fill=255)
    if shadow:
        sh=Image.new("RGBA",(W,H),(5,8,30,0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.85)))
        img.alpha_composite(sh,(0,6))
    if glow:
        gl=Image.new("RGBA",(W,H),glow+(0,)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(22)).point(lambda v:int(v*0.55)))
        img.alpha_composite(gl)
    bb=m.getbbox()
    fill=gold((W,bb[3]-bb[1]+2)) if style=="gold" else Image.new("RGBA",(W,bb[3]-bb[1]+2),style)
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); layer.paste(fill,(0,bb[1]))
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"),m))
    img.alpha_composite(layer)
cream=(255,247,228,255)
v=sys.argv[3]
if v=="7":
    text(470,"THE MENDING SHOP OF CASTELLARE",F("Cinzel.ttf",40,[700]),cream,glow=None,tracking=4)
    text(530,"BOOK ONE",F("Cinzel.ttf",40,[700]),cream,glow=None,tracking=8)
    text(640,"LEMONS",F("CinzelDecorative-Bold.ttf",215))
    text(870,"& Loose Threads",F("GreatVibes-Regular.ttf",175))
    text(1130,"A Cozy Midlife Fantasy",F("Almendra-Bold.ttf",52),cream,glow=None)
    text(1195,"in an Italian Seaside Village",F("Almendra-Bold.ttf",52),cream,glow=None)
    text(1560,"DIANA MORETTI",F("Cinzel.ttf",92,[700]),glow=(255,220,140),tracking=6)
elif v=="8":
    dg=(38,66,48,255); gl=(250,245,220)
    text(430,"THE MENDING SHOP OF CASTELLARE · BOOK ONE",F("Cinzel.ttf",36,[700]),dg,glow=None,tracking=3,shadow=False)
    text(490,"LEMONS",F("CinzelDecorative-Bold.ttf",215),dg,glow=gl,shadow=False)
    text(715,"& Loose Threads",F("GreatVibes-Regular.ttf",175),(150,100,20,255),glow=gl,shadow=False)
    text(960,"A Cozy Midlife Fantasy in an Italian Seaside Village",F("Almendra-Bold.ttf",42),dg,glow=None,shadow=False)
    text(1240,"DIANA MORETTI",F("Cinzel.ttf",88,[700]),dg,glow=gl,tracking=6,shadow=False)
else:
    text(40,"THE MENDING SHOP OF CASTELLARE · BOOK ONE",F("Cinzel.ttf",40,[700]),(240,205,120,255),glow=None,tracking=4,shadow=False)
    text(2350,"DIANA MORETTI",F("Cinzel.ttf",110,[700]),glow=(255,220,140),tracking=8)
img.convert("RGB").save(sys.argv[2],quality=95)
