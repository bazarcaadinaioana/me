import torch, torch.nn as nn, torch.nn.functional as F, numpy as np, sys
from PIL import Image
class RDB(nn.Module):
    def __init__(s, nf=64, gc=32):
        super().__init__()
        s.conv1=nn.Conv2d(nf,gc,3,1,1); s.conv2=nn.Conv2d(nf+gc,gc,3,1,1); s.conv3=nn.Conv2d(nf+2*gc,gc,3,1,1)
        s.conv4=nn.Conv2d(nf+3*gc,gc,3,1,1); s.conv5=nn.Conv2d(nf+4*gc,nf,3,1,1); s.l=nn.LeakyReLU(0.2,True)
    def forward(s,x):
        x1=s.l(s.conv1(x)); x2=s.l(s.conv2(torch.cat((x,x1),1))); x3=s.l(s.conv3(torch.cat((x,x1,x2),1)))
        x4=s.l(s.conv4(torch.cat((x,x1,x2,x3),1))); x5=s.conv5(torch.cat((x,x1,x2,x3,x4),1)); return x5*0.2+x
class RRDB(nn.Module):
    def __init__(s,nf=64,gc=32):
        super().__init__(); s.rdb1=RDB(nf,gc); s.rdb2=RDB(nf,gc); s.rdb3=RDB(nf,gc)
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*0.2+x
class RRDBNet(nn.Module):
    def __init__(s,nb=6,nf=64):
        super().__init__()
        s.conv_first=nn.Conv2d(3,nf,3,1,1); s.body=nn.Sequential(*[RRDB(nf) for _ in range(nb)])
        s.conv_body=nn.Conv2d(nf,nf,3,1,1); s.conv_up1=nn.Conv2d(nf,nf,3,1,1); s.conv_up2=nn.Conv2d(nf,nf,3,1,1)
        s.conv_hr=nn.Conv2d(nf,nf,3,1,1); s.conv_last=nn.Conv2d(nf,3,3,1,1); s.l=nn.LeakyReLU(0.2,True)
    def forward(s,x):
        f=s.conv_first(x); f=f+s.conv_body(s.body(f))
        f=s.l(s.conv_up1(F.interpolate(f,scale_factor=2,mode='nearest')))
        f=s.l(s.conv_up2(F.interpolate(f,scale_factor=2,mode='nearest')))
        return s.conv_last(s.l(s.conv_hr(f)))
def carica(p):
    m=RRDBNet(); sd=torch.load(p,map_location='cpu'); sd=sd.get('params_ema',sd.get('params',sd)); m.load_state_dict(sd); m.eval(); return m
def ingrandisci(m, im, tile=256):
    x=torch.from_numpy(np.array(im.convert('RGB'))).float().permute(2,0,1)[None]/255
    _,_,h,w=x.shape; out=torch.zeros(1,3,h*4,w*4); pad=16
    with torch.no_grad():
        for y in range(0,h,tile):
            for xx in range(0,w,tile):
                y0,x0=max(0,y-pad),max(0,xx-pad); y1,x1=min(h,y+tile+pad),min(w,xx+tile+pad)
                o=m(x[:,:,y0:y1,x0:x1])
                oy,ox=(y-y0)*4,(xx-x0)*4; th,tw=min(tile,h-y)*4,min(tile,w-xx)*4
                out[:,:,y*4:y*4+th,xx*4:xx*4+tw]=o[:,:,oy:oy+th,ox:ox+tw]
    return Image.fromarray((out[0].clamp(0,1).permute(1,2,0).numpy()*255+0.5).astype(np.uint8))
if __name__=='__main__':
    torch.set_num_threads(4)
    m=carica(sys.argv[1]); ingrandisci(m, Image.open(sys.argv[2])).save(sys.argv[3])
