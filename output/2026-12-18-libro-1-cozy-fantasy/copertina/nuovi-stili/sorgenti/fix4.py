from PIL import Image,ImageFilter
import numpy as np
from scipy import ndimage as nd
im=Image.open('R1.png'); a=np.array(im).astype(float)
R,G,B,A=a[...,0],a[...,1],a[...,2],a[...,3]
hsv=np.array(im.convert('RGB').convert('HSV')).astype(float)
H=hsv[...,0]*360/255; S=hsv[...,1]/255; V=hsv[...,2]/255
box=np.zeros(A.shape,bool); box[1750:2800,450:1600]=True
reddish=box&(A>20)&((H<26)|(H>330))&(S>0.07)
core=reddish&(S>0.32)
core=nd.binary_opening(core,iterations=2)
region=nd.binary_fill_holes(nd.binary_closing(core,iterations=6))
red=region&reddish
gray=reddish&~nd.binary_dilation(region,iterations=2)
L=(R+G+B)/3; lo,hi=np.percentile(L[red],[2,99.5]); t=np.clip((L-lo)/(hi-lo),0,1)
xs=[0,0.3,0.55,0.8,1.0]
cols=np.array([(70,40,6),(160,108,22),(215,160,48),(246,210,105),(255,243,185)],float)
out=a.copy()
sm=np.array(Image.fromarray((red*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.0))).astype(float)/255
for k in range(3): out[...,k]=a[...,k]*(1-sm)+np.interp(t,xs,cols[:,k])*sm
Y=0.3*R+0.59*G+0.11*B
for k in range(3): out[...,k]=np.where(gray,Y*[1.0,1.0,1.03][k],out[...,k])
print('red px',int(red.sum()),'gray',int(gray.sum()))
gold=(A>40)&(H>28)&(H<49)&(S>0.35)&(V>0.35)
pts=[(191,486),(78,1167),(309,2010),(1866,483),(1971,1157),(1735,2010)]
kill=np.zeros(A.shape,bool)
for x,y in pts:
  w=72; m=np.zeros_like(gold); m[y-w:y+w,x-w:x+w]=gold[y-w:y+w,x-w:x+w]
  lab,n=nd.label(nd.binary_closing(m,iterations=2))
  if n==0: print('none',x,y); continue
  idx=range(1,n+1); cs=nd.center_of_mass(m,lab,idx); sz=nd.sum(m,lab,idx)
  best=min(range(n),key=lambda i:((cs[i][0]-y)**2+(cs[i][1]-x)**2) if sz[i]>150 else 1e12)
  c=lab==best+1; yy,xx=np.where(c); print(x,y,int(c.sum()),xx.min(),xx.max(),yy.min(),yy.max())
  kill|=nd.binary_dilation(c,iterations=4)
  g2=gold&~nd.binary_dilation(c,iterations=4); w2=140
  win=np.zeros_like(gold); win[y-w2:y+w2,x-40:x+40]=g2[y-w2:y+w2,x-40:x+40]
  l2,n2=nd.label(win)
  for j in range(1,n2+1):
    cc=l2==j
    ring=nd.binary_dilation(cc,iterations=4)&~cc
    opaque_ring=((A>60)&ring&~kill).sum()/max(ring.sum(),1)
    if cc.sum()<700 and opaque_ring<0.25: kill|=nd.binary_dilation(cc,iterations=3)
soft=np.array(Image.fromarray((kill*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5))).astype(float)/255
out[...,3]=A*(1-soft)
o=Image.fromarray(np.clip(out,0,255).astype('uint8')); o.save('R2.png')
bg=Image.new('RGBA',im.size,(30,60,130,255)); bg.alpha_composite(o)
sheet=Image.new('RGB',(1800,300))
for i,(x,y) in enumerate(pts): sheet.paste(bg.crop((x-150,y-150,x+150,y+150)).convert('RGB'),(i*300,0))
sheet.save('stars2.jpg')
bg.crop((450,1750,1600,2800)).resize((700,640)).convert('RGB').save('spool.jpg')
