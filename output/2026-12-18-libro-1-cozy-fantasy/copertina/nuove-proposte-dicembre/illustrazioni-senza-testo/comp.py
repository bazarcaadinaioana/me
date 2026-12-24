import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/home/user/me/output/2026-12-18-libro-1-cozy-fantasy/copertina/font/'
def font(n,s): return ImageFont.truetype(F+n,s)
def tw(d,s,f,tr): return sum(d.textlength(c,font=f) for c in s)+tr*(len(s)-1)
def draw_line(L,cx,y,s,f,fill,tr=0,stroke=0,sc=None):
    d=ImageDraw.Draw(L); x=cx-tw(d,s,f,tr)/2
    for c in s:
        d.text((x,y),c,font=f,fill=fill,anchor='ls',stroke_width=stroke,stroke_fill=sc); x+=d.textlength(c,font=f)+tr
def layer(im,fn,glow=None,shadow=(0,0,20,200),blur=10,off=(0,8)):
    L=Image.new('RGBA',im.size,(0,0,0,0)); fn(L)
    a=L.split()[3]
    if shadow:
        S=Image.new('RGBA',im.size,shadow); S.putalpha(a.point(lambda v:int(v*shadow[3]/255))); S=S.filter(ImageFilter.GaussianBlur(blur))
        im.alpha_composite(S,off)
    if glow:
        G=Image.new('RGBA',im.size,glow[:3]+(0,)); G.putalpha(a.point(lambda v:int(v*glow[3]/255))); G=G.filter(ImageFilter.GaussianBlur(28)); im.alpha_composite(G)
    im.alpha_composite(L)
