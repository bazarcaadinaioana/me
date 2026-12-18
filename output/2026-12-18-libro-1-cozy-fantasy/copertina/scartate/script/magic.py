from comp import *
import math, random
def catmull(pts,n=40):
    out=[]
    P=[pts[0]]+pts+[pts[-1]]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; t2=t*t; t3=t2*t
            out.append(tuple(0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0,1)))
    out.append(pts[-1]); return out
def thread(cv,pts,width=5):
    path=catmull(pts)
    L=Image.new('L',cv.size,0); d=ImageDraw.Draw(L)
    for i in range(len(path)-1):
        f=i/len(path); w=max(1,int(width*(0.35+0.65*math.sin(math.pi*f))))
        d.line([path[i],path[i+1]],fill=255,width=w)
    glow=L.filter(ImageFilter.GaussianBlur(14))
    g=Image.new('RGBA',cv.size,(255,200,90,0)); g.putalpha(glow.point(lambda v:min(255,int(v*1.6)))); cv.alpha_composite(g)
    c=Image.new('RGBA',cv.size,(214,160,60,0)); c.putalpha(L); cv.alpha_composite(c)
    core=L.filter(ImageFilter.MinFilter(3))
    c=Image.new('RGBA',cv.size,(255,240,190,0)); c.putalpha(core); cv.alpha_composite(c)
    return path
def star(cv,x,y,r,a=255):
    L=Image.new('L',(int(r*4)+4,)*2,0); d=ImageDraw.Draw(L); c=L.size[0]/2
    d.polygon([(c,c-2*r),(c+r*0.25,c-r*0.25),(c+2*r,c),(c+r*0.25,c+r*0.25),(c,c+2*r),(c-r*0.25,c+r*0.25),(c-2*r,c),(c-r*0.25,c-r*0.25)],fill=a)
    gl=L.filter(ImageFilter.GaussianBlur(r*0.8))
    g=Image.new('RGBA',L.size,(255,210,110,0)); g.putalpha(gl); cv.alpha_composite(g,(int(x-c),int(y-c)))
    s=Image.new('RGBA',L.size,(255,248,215,0)); s.putalpha(L); cv.alpha_composite(s,(int(x-c),int(y-c)))
