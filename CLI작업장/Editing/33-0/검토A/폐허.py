import sys; sys.path.insert(0,'검토A'); from 공 import *; from 길재기 import route
from PIL import Image
im=[]
for t in '가나다라마바':
    tag='합_폐허_'+t; b=box([tag],16,16); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,[tag]); n=names(N); nv=names(V)
    for lab,A in(('전',V),('후',N)): topmap(A,O,f'_검토A_10위_{t}_{lab}.png',scale=5,grid=20)
    a,c=[Image.open(PV/f'_검토A_10위_{t}_{q}.png') for q in('전','후')]; w=Image.new('RGB',(a.width+c.width+6,a.height)); w.paste(a,(0,0)); w.paste(c,(a.width+6,0)); im.append(w)
W=Image.new('RGB',(max(i.width for i in im[:3])+max(i.width for i in im[3:])+10,max(sum(i.height+8 for i in im[:3]),sum(i.height+8 for i in im[3:]))),(40,40,40)); y=0
for i in im[:3]: W.paste(i,(0,y)); y+=i.height+8
x=max(i.width for i in im[:3])+10; y=0
for i in im[3:]: W.paste(i,(x,y)); y+=i.height+8
W.thumbnail((1900,1500)); W.save(PV/'_검토A_10위모음.png')
