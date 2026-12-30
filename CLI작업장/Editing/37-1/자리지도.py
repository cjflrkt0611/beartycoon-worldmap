from 공용 import *
S={'마구간':(2854,3498,40),'성벽':(2401,2557,48),'뼈':(2740,2088,56),'거상':(1421,2633,48),'다리':(4010,2752,60),'들머리':(3240,3330,70)}
n=sys.argv[1]; x,z,r=S[n] if len(sys.argv)<3 else map(int,sys.argv[2:5])
b=(x-r,x+r,z-r,z+r,-64,320); V=rdw(*b); O=(b[0],b[4],b[2]); h=hmap(V,O); lo=int(np.percentile(h,2))-6; hi=int(h.max())+30
V=V[max(0,lo+64):hi+64]; O=(b[0],max(-64,lo),b[2]); np.savez_compressed(f'_{n}.npz',V=V,O=O,names=np.array(io.REG.names),keys=np.array(io.REG.keys))
topmap(V,O,f'지도_{n}.png',scale=8,grid=10); print(n,O,V.shape,'지면',int(np.median(h)),collections.Counter(names(V)[V!=0].tolist()).most_common(25))
