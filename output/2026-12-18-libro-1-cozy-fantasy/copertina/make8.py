from comp import *
from magic import *
OUT='/tmp/claude-0/s/008400734252/scratchpad/cover/pro/'
SER='THE MENDING SHOP OF CASTELLARE  ·  BOOK ONE'
# --- A: acquerello (e1b) ---
cv=base('e1b.png')
soft(cv,(200,330,1400,1600),(250,246,228),120,170)
lower=[(110,1180),(260,1420),(520,1500),(740,1450),(830,1380),(760,1320),(690,1380),(770,1480),(1040,1510),(1300,1430),(1460,1260),(1500,1120)]
upper=[(1480,300),(1330,430),(1390,560),(1250,600)]
thread(cv,lower,6); thread(cv,upper,4)
m=tmask('A COZY MIDLIFE FANTASY',F('CormorantSC-SemiBold',50),track=10); paste_text(cv,m,800,330,[(0,(70,92,62)),(1,(70,92,62))],shadow=None,noise=False)
y=430
m=fit('LEMONS','CinzelDecorative-Bold',230,980,4); y=paste_text(cv,m,800,y,BRONZE,shadow=(60,40,10,110),stroke=((255,248,225),5))-10
m=tmask('&',F('CormorantUpright-SemiBold',190)); y=paste_text(cv,m,800,y-5,GOLD,shadow=(60,40,10,110),stroke=((110,70,20),3))-15
m=fit('LOOSE','CinzelDecorative-Bold',230,980,4); y=paste_text(cv,m,800,y,BRONZE,shadow=(60,40,10,110),stroke=((255,248,225),5))+0
m=fit('THREADS','CinzelDecorative-Bold',230,1000,4); y=paste_text(cv,m,800,y,BRONZE,shadow=(60,40,10,110),stroke=((255,248,225),5))+0

soft(cv,(150,2230,1450,2680),(250,246,228),50,250)
m=tmask(SER,F('Cinzel',34),track=5); paste_text(cv,m,800,2325,[(0,(48,70,42)),(1,(48,70,42))],shadow=None,noise=False)
m=tmask('DIANA MORETTI',F('Cinzel',96),track=22); paste_text(cv,m,800,2415,[(0,(58,82,52)),(1,(40,62,40))],shadow=(255,255,240,160),noise=False)
random.seed(7)
for (x,y,r) in [(1505,1110,9),(1250,600,8),(240,560,7),(1370,820,6),(215,1000,6),(1420,1010,5),(300,800,5),(800,1385,7),(560,1500,4),(1060,1515,5),(1180,420,5),(380,420,4)]:
    star(cv,x,y,r)
for _ in range(70):
    x=random.choice([random.uniform(180,330),random.uniform(1270,1430)]); y=random.uniform(420,1500)
    star(cv,x,y,random.uniform(1.2,2.8),200)
cv.convert('RGB').save(OUT+'A2.jpg',quality=93)
