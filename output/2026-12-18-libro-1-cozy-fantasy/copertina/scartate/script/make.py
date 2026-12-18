from comp import *
OUT='/tmp/claude-0/s/008400734252/scratchpad/cover/pro/'
SER='THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE'
# --- A: acquerello (e1b) ---
cv=base('e1b.png')
soft(cv,(200,330,1400,1600),(250,246,228),120,170)
m=tmask('A COZY MIDLIFE FANTASY',F('CormorantSC-SemiBold',50),track=10); paste_text(cv,m,800,330,[(0,(70,92,62)),(1,(70,92,62))],shadow=None,noise=False)
y=430
m=fit('LEMONS','CinzelDecorative-Bold',230,980,4); y=paste_text(cv,m,800,y,BRONZE,shadow=(60,40,10,110),stroke=((255,248,225),5))-10
m=tmask('&',F('CormorantUpright-SemiBold',190)); y=paste_text(cv,m,800,y-5,GOLD,shadow=(60,40,10,110),stroke=((110,70,20),3))-15
m=fit('LOOSE','CinzelDecorative-Bold',230,980,4); y=paste_text(cv,m,800,y,BRONZE,shadow=(60,40,10,110),stroke=((255,248,225),5))+0
m=fit('THREADS','CinzelDecorative-Bold',230,1000,4); y=paste_text(cv,m,800,y,BRONZE,shadow=(60,40,10,110),stroke=((255,248,225),5))+0

soft(cv,(150,2230,1450,2680),(250,246,228),50,250)
m=tmask(SER,F('Cinzel',34),track=5); paste_text(cv,m,800,2325,[(0,(48,70,42)),(1,(48,70,42))],shadow=None,noise=False)
m=tmask('DIANA MORETTI',F('Cinzel',96),track=22); paste_text(cv,m,800,2415,[(0,(58,82,52)),(1,(40,62,40))],shadow=(255,255,240,160),noise=False)
cv.convert('RGB').save(OUT+'A.jpg',quality=93)
# --- B: carruggio (e2) ---
cv=base('e2.png')
g=Image.new('L',(W,H),0); d=ImageDraw.Draw(g)
for yy in range(1600,H): d.line([(0,yy),(W,yy)],fill=int(210*((yy-1600)/(H-1600))**1.2))
c=Image.new('RGBA',(W,H),(20,10,30,0)); c.putalpha(g); cv.alpha_composite(c)
m=tmask('A COZY MIDLIFE FANTASY',F('Cinzel',46),track=8); paste_text(cv,m,800,120,GOLD,shadow=(0,0,0,255),glow=((20,10,50),18,1.6),noise=False)
t=F('CinzelDecorative-Bold',228)
y=1800
m=fit('LEMONS','CinzelDecorative-Bold',230,1100,4)
y=paste_text(cv,m,800,y,GOLD,shadow=(10,5,20,220),glow=((255,190,80),28,0.7),stroke=((70,40,10),4))
m=tmask('&',F('PinyonScript',220)); paste_text(cv,m,800,y-120,GOLD,shadow=(0,0,0,200),glow=((255,190,80),20,0.6)) if False else None
m=fit('& LOOSE THREADS','CinzelDecorative-Bold',160,1330,2)
y=paste_text(cv,m,800,y+10,GOLD,shadow=(10,5,20,220),glow=((255,190,80),24,0.6),stroke=((70,40,10),3))
m=tmask(SER,F('Cinzel',34),track=6); paste_text(cv,m,800,y+50,[(0,(240,220,180)),(1,(240,220,180))],shadow=(0,0,0,220),noise=False)
m=tmask('DIANA MORETTI',F('Cinzel',92),track=22); paste_text(cv,m,800,2410,GOLD,shadow=(0,0,0,220),glow=((255,190,80),14,0.4))
cv.convert('RGB').save(OUT+'B.jpg',quality=93)
# --- C: ornamentale (e3) ---
cv=base('e4.png')
m=tmask('A COZY MIDLIFE FANTASY',F('Cinzel',46),track=14); paste_text(cv,m,800,140,GOLD,shadow=(0,0,0,150),noise=False)
y=205
m=fit('LEMONS','CinzelDecorative-Bold',200,960,4); y=paste_text(cv,m,800,y,GOLD,shadow=(0,20,20,200),glow=((255,210,120),20,0.35),stroke=((60,40,10),4))
m=fit('& LOOSE THREADS','CinzelDecorative-Bold',150,1180,2); y=paste_text(cv,m,800,y+15,GOLD,shadow=(0,20,20,200),glow=((255,210,120),18,0.3),stroke=((60,40,10),3))
m=tmask(SER,F('Cinzel',34),track=6); paste_text(cv,m,800,2090,[(0,(232,214,170)),(1,(232,214,170))],shadow=(0,0,0,160),noise=False)
m=tmask('DIANA MORETTI',F('Cinzel',96),track=22); paste_text(cv,m,800,2200,GOLD,shadow=(0,0,0,200),glow=((255,210,120),12,0.3))
cv.convert('RGB').save(OUT+'C.jpg',quality=93)
s=Image.new('RGB',(532*3,768),'white')
for i,n in enumerate('ABC'): s.paste(Image.open(OUT+n+'.jpg').resize((512,819)).crop((0,0,512,768)) if False else Image.open(OUT+n+'.jpg').resize((480,768)),(i*532,0))
s.save(OUT+'sheet.jpg')
