import sys; sys.path.insert(0,'.')
from comp import *
src,out=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGBA').resize((2560,3840),Image.LANCZOS)
W=2560; CX=W//2
CREAM=(250,242,222,255); GOLD=(236,196,110,255); DARK=(20,24,60,255)
import numpy as np
g=np.zeros((3840,1),float); y=np.arange(3840)
g[:,0]=np.clip(1-y/420,0,1)*0.55+np.clip((y-3330)/510,0,1)*0.6
G=Image.new('RGBA',im.size,(8,12,40,0)); G.putalpha(Image.fromarray((g*255).astype('uint8')).resize(im.size)); im.alpha_composite(G)
B_=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(B_).rounded_rectangle((CX-1050,1825,CX+1050,1935),radius=55,fill=(8,12,40,150)); im.alpha_composite(B_.filter(ImageFilter.GaussianBlur(40)))
def series(L):
    draw_line(L,CX,150,'A COZY MIDLIFE FANTASY',font('Cinzel.ttf',64),GOLD,tr=18)
    draw_line(L,CX,1905,'THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE',font('Cinzel.ttf',70),GOLD,tr=6,stroke=3,sc=DARK)
layer(im,series,blur=8,off=(0,5))
ft=font('CinzelDecorative-Bold.ttf',360); fa=font('CinzelDecorative-Bold.ttf',300)
def title(L):
    draw_line(L,CX,830,'LEMONS',ft,CREAM,tr=4,stroke=5,sc=DARK)
    draw_line(L,CX,1120,'&',fa,GOLD,stroke=5,sc=DARK)
    draw_line(L,CX,1450,'LOOSE',ft,CREAM,tr=4,stroke=5,sc=DARK)
    draw_line(L,CX,1760,'THREADS',font('CinzelDecorative-Bold.ttf',300),CREAM,tr=4,stroke=5,sc=DARK)
layer(im,title,glow=(255,215,140,90),blur=14,off=(0,12))
def author(L):
    draw_line(L,CX,3700,'DIANA MORETTI',font('Cinzel.ttf',190),GOLD,tr=26,stroke=4,sc=DARK)
layer(im,author,blur=12,off=(0,10))
im.convert('RGB').save(out,quality=95)
