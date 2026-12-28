import sys; sys.path.insert(0,'검토A'); from 공 import *
t=sys.argv[1]; tag='합_풍화바위_'+t; b=box([tag],40,24); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,[tag])
eyes(N,O,json.loads(sys.argv[2]),f'_검토A_5_{t}.png')
if t in('북동','남'):
    h0,h1=hmap(V,O),hmap(N,O); ch=(V!=N).any(0); x0,z0,x1,z1={'북동':(5341,1472,5397,1527),'남':(5111,2151,5137,2182)}[t]; m=np.zeros(ch.shape,bool); m[z0-O[2]:z1-O[2]+1,x0-O[0]:x1-O[0]+1]=1; m&=ch; lo=m&(h0<(148 if t=='북동' else 128)); print('낮은 땅에 닿은 칸',int(lo.sum()),[(int(x+O[0]),int(h0[z,x]),int(h1[z,x]),int(z+O[2])) for z,x in np.argwhere(lo)][:16])
if t=='남':
    n=names(N); q=np.char.endswith(n,'spruce_planks'); g=np.argwhere(q); g=g[(np.abs(g[:,2]+O[0]-4962)<12)&(np.abs(g[:,1]+O[2]-2275)<12)]; print('널 구조물',len(g),P(O,g.min(0)),P(O,g.max(0)))
