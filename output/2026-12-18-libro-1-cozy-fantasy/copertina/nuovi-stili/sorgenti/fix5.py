from PIL import Image, ImageFilter
import numpy as np
im=Image.open('R2.png').convert('RGBA'); a=np.array(im).astype(float)
A=a[...,3].copy()
hsv=np.array(im.convert('RGB').convert('HSV')).astype(float)
H=hsv[...,0]*360/255; S=hsv[...,1]/255; V=hsv[...,2]/255
rgb=a[...,:3]
# 1) thimble gold patch -> silver
box=np.zeros(A.shape,bool); box[2425:2725,1235:1515]=True; box[2400:2515,1415:1515]=False
gold=box&(S>0.18)&(H>20)&(H<65)
Y=(0.3*rgb[...,0]+0.59*rgb[...,1]+0.11*rgb[...,2])
w=np.array(Image.fromarray((gold*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5))).astype(float)/255
for k,t in enumerate([1.0,1.01,1.04]): rgb[...,k]=rgb[...,k]*(1-w)+np.clip(Y*t,0,255)*w
print('thimble px',int(gold.sum()))
# 2) olive vines -> warm gold (exclude bright lemons, greens)
ol=(A>20)&(H>=50)&(H<=74)&(S>0.35)&(V<0.80)
# keep away from spool/scissors area (already gold/silver)
ol[1750:2850,560:1500]=False
hsv2=hsv.copy()
t=np.where(ol,1.0,0.0)
t=np.array(Image.fromarray((t*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255
newH=H-(H-43)*0.85
hsv2[...,0]=np.where(t>0,(H*(1-t)+newH*t)*255/360,hsv[...,0])
hsv2[...,1]=np.where(t>0,np.clip(S*(1-0.15*t),0,1)*255,hsv[...,1])
hsv2[...,2]=np.where(t>0,np.clip(V*(1+0.18*t),0,1)*255,hsv[...,2])
rgb2=np.array(Image.fromarray(hsv2.clip(0,255).astype('uint8'),'HSV').convert('RGB')).astype(float)
m=(t>0)[...,None]
rgb=np.where(m,rgb2,rgb)
print('vine px',int(ol.sum()))
# 3) remove thin stubs
alpha=Image.fromarray(A.astype('uint8'))
op=alpha.filter(ImageFilter.MinFilter(17)).filter(ImageFilter.MaxFilter(17))
opA=np.asarray(op).astype(float)
for (x,y) in [(50,1242),(304,2100),(1745,2100)]:
    r=45; A[y-r:y+r,x-r:x+r]=np.minimum(A[y-r:y+r,x-r:x+r],opA[y-r:y+r,x-r:x+r])
op2=np.asarray(alpha.filter(ImageFilter.MinFilter(25)).filter(ImageFilter.MaxFilter(25))).astype(float)
for (x,y) in [(300,2112),(1748,2112)]:
    r=22; A[y-r:y+r,x-r:x+r]=np.minimum(A[y-r:y+r,x-r:x+r],op2[y-r:y+r,x-r:x+r])
out=np.dstack([rgb.clip(0,255),A]).astype('uint8')
o=Image.fromarray(out,'RGBA'); o.save('R3.png')
bg=Image.new('RGBA',o.size,(30,60,130,255)); bg.alpha_composite(o)
bg.crop((1180,2280,1560,2720)).convert('RGB').save('thim.jpg')
bg.crop((0,0,700,1300)).convert('RGB').resize((350,650)).save('vine.jpg')
s=Image.new('RGB',(720,240))
for i,(x,y) in enumerate([(50,1242),(304,2100),(1745,2100)]): s.paste(bg.crop((x-120,y-120,x+120,y+120)).convert('RGB'),(i*240,0))
s.save('stubs2.jpg')
