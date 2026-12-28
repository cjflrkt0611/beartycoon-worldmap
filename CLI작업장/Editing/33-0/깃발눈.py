from 도구 import *
R=[]
for t,(x,y,z) in(('깃발1',(4923,160,1975)),('깃발2',(4964,161,1960)),('깃발3',(5471,149,1606)),('깃발4',(4680,152,1362)),('깃발5',(4659,155,1389)),('길조각',(5355,163,1753))):
    b=(x-45,x+46,z-45,z+46,60,200); V=rdw(*b); eyes(V,(b[0],60,b[2]),[(t+' 남동 위',(x+24,y+16,z+24),(x,y-3,z),80),(t+' 북서 위',(x-24,y+16,z-24),(x,y-3,z),80)],f'_깃발_{t}.png'); R.append(f'../../Preview/33-0/_깃발_{t}.png')
from PIL import Image
I=[Image.open(p).convert('RGB') for p in R]; I=[i.resize((760,int(i.height*760/i.width))) for i in I]; h=I[0].height; W=Image.new('RGB',(1520,h*3)); [W.paste(i,(760*(k%2),h*(k//2))) for k,i in enumerate(I)]; W.save('../../Preview/33-0/_깃발모음.png')
