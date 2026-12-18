from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
F="/home/user/me/studio/font/"
src=Image.open(sys.argv[1]).convert("RGB")
w,h=src.size  # 1024x1536
src=src.crop((32,0,w-32,h))  # 960x1536 = 1:1.6
W,H=1600,2560
img=src.resize((W,H),Image.LANCZOS)
# gradients top and bottom
ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(0,900):
    a=int(150*(1-y/900)**1.6); d.line([(0,y),(W,y)],fill=(8,14,40,a))
for y in range(H-900,H):
    t=(y-(H-900))/900; a=int(225*t**1.5); d.line([(0,y),(W,y)],fill=(15,10,5,a))
img=Image.alpha_composite(img.convert("RGBA"),ov)
def font(n,s): return ImageFont.truetype(F+n,s)
def ctext(layer,y,txt,f,fill,shadow=8,spacing=0):
    d=ImageDraw.Draw(layer)
    bw=d.textlength(txt,font=f)
    x=(W-bw)/2
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.text((x,y),txt,font=f,fill=(0,0,0,200))
    sh=sh.filter(ImageFilter.GaussianBlur(shadow))
    layer.alpha_composite(sh)
    ImageDraw.Draw(layer).text((x,y),txt,font=f,fill=fill)
    return d.textbbox((x,y),txt,font=f)
cream=(255,246,222,255); gold=(246,205,110,255)
ctext(img,95,"THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE",font("Montserrat-SemiBold.ttf",40),gold,6)
ctext(img,200,"Lemons",font("PlayfairDisplay-SemiBold.ttf",250),cream,12)
ctext(img,450,"& Loose Threads",font("PlayfairDisplay-Italic.ttf",168),cream,12)
# thin rule
d=ImageDraw.Draw(img); d.line([(W/2-170,690),(W/2+170,690)],fill=gold,width=3)
ctext(img,H-400,"A Cozy Midlife Fantasy in an Italian Seaside Village",font("PlayfairDisplay-Italic.ttf",54),cream,8)
ctext(img,H-270,"DIANA MORETTI",font("Montserrat-SemiBold.ttf",118),cream,10)
img.convert("RGB").save(sys.argv[2],quality=95)
