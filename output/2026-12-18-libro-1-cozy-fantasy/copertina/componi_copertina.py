from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import sys
import os; FD=os.path.dirname(os.path.abspath(__file__))+"/font/"
src=Image.open(sys.argv[1]).convert("RGB"); w,h=src.size
src=src.crop((32,0,w-32,h)); W,H=1600,2560
img=src.resize((W,H),Image.LANCZOS).convert("RGBA")
ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(H-330,H):
    t=(y-(H-330))/330; d.line([(0,y),(W,y)],fill=(12,18,48,int(225*t**1.2)))
for y in range(0,260):
    t=1-y/260; d.line([(0,y),(W,y)],fill=(8,12,40,int(90*t)))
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
if v=="1":
    text(70,"THE MENDING SHOP OF CASTELLARE · BOOK ONE",F("Cinzel.ttf",40,[700]),cream,glow=None,tracking=3)
    text(150,"LEMONS",F("CinzelDecorative-Bold.ttf",230))
    text(390,"& Loose Threads",F("GreatVibes-Regular.ttf",200))
    text(640,"A Cozy Midlife Fantasy in an Italian Seaside Village",F("Almendra-Bold.ttf",43),cream,glow=None)
    text(H-175,"DIANA MORETTI",F("Cinzel.ttf",110,[700]),glow=(255,220,140),tracking=6)
elif v=="2":
    text(70,"The Mending Shop of Castellare · Book One",F("Almendra-Bold.ttf",46),cream,glow=None)
    text(150,"Lemons",F("BerkshireSwash-Regular.ttf",250))
    text(420,"& Loose Threads",F("BerkshireSwash-Regular.ttf",170))
    text(650,"A Cozy Midlife Fantasy in an Italian Seaside Village",F("Almendra-Bold.ttf",43),cream,glow=None)
    text(H-180,"Diana Moretti",F("BerkshireSwash-Regular.ttf",130),glow=(255,220,140))
else:
    text(70,"The Mending Shop of Castellare · Book One",F("Macondo-Regular.ttf",48),cream,glow=None)
    text(140,"Lemons",F("Macondo-Regular.ttf",270))
    text(420,"& Loose Threads",F("Macondo-Regular.ttf",170))
    text(650,"A Cozy Midlife Fantasy in an Italian Seaside Village",F("Macondo-Regular.ttf",45),cream,glow=None)
    text(H-180,"Diana Moretti",F("Macondo-Regular.ttf",130),glow=(255,220,140))
sf={"1":F("Cinzel.ttf",64,[700]),"2":F("Almendra-Bold.ttf",70),"3":F("Macondo-Regular.ttf",72)}[v]
sd=ImageDraw.Draw(img); t="SARTORIA"; tr=10
tw=sum(sd.textlength(c,font=sf) for c in t)+tr*7; cx=(663+1197)/2-tw/2
bb=sd.textbbox((0,0),"S",font=sf); y=1546-(bb[1]+bb[3])/2
for c in t: sd.text((cx,y),c,font=sf,fill=(64,92,66,255)); cx+=sd.textlength(c,font=sf)+tr
img.convert("RGB").save(sys.argv[2],quality=95)
