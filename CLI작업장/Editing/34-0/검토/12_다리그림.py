from 공통검 import *
from importlib import import_module; B=import_module('9_다리끝').B
k=int(sys.argv[1]); t,a,ax,e0,e1=B[k]; M=34; b=(a-70,a+77,e0-M,e1+M+1,95,205) if ax=='z' else (e0-M,e1+M+1,a-70,a+77,95,205); V=rdw(*b); O=(b[0],b[4],b[2]); W=before(V,O,[f'다리{k}'])
P=lambda q,i,y:(q+.5,y,i+.5) if ax=='z' else (i+.5,y,q+.5)
c=a+3; n=names(V); sp=np.isin(n,['spruce_planks','spruce_slab'])
def dy(i): 
    col=sp[:,i-O[2],c-O[0]] if ax=='z' else sp[:,c-O[2],i-O[0]]; ys=np.nonzero(col)[0]; return int(ys.max())+O[1]+1 if len(ys) else None
y0,y1=dy(e0),dy(e1); m=(e0+e1)//2; L=e1-e0; ym=dy(m)
S=[(t+' 옆(전체)',P(a-min(66,L*.62),m,ym+14),P(c,m,ym-2),100 if L>140 else 84),(t+' 위에서',P(c+.01,m-1,ym+min(L*.75,95)),P(c,m,ym),86),
(f'{t} 시작 밖에서',P(c,e0-9,y0+3.2),P(c,e0+20,y0-1),78),(f'{t} 끝 밖에서',P(c,e1+9,y1+3.2),P(c,e1-20,y1-1),78),
(f'{t} 다리 위→시작',P(c,e0+16,dy(e0+16)+1.7),P(c,e0-6,y0+.5),78),(f'{t} 다리 위→끝',P(c,e1-16,dy(e1-16)+1.7),P(c,e1+6,y1+.5),78)]
# 옆(전체)에서 화면 밖 하늘 나감 → 눈이 상자 안에 있도록 a-70
eyes(V,O,S,f'검토_다리{k}.png',size=(900,520))
