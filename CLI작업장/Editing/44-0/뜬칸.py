"""꾸밈 결과에서 땅과 이어지지 않은 딱딱한 칸·밑이 빈 풀·못 물샘. python 뜬칸.py"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44+'/../39-0',H44+'/../37-1']
N_=(sys.argv[1:] or ['꾸밈'])[0]
from 공용 import *; import numpy as np, scipy.ndimage as ND, collections; import 놓기
d=np.load(H44+f'/본/_{N_}.npz',allow_pickle=True); K=[str(k) for k in d['keys']]; O=d['O']; nm=np.array([k.split('[')[0].split(':')[-1] for k in K]); V,A=d['V'],d['A']
def f(V,tag):
    n=nm; air=np.isin(n,['air','cave_air','light'])[V]; w=np.isin(n,['water','seagrass'])[V]; pl=np.isin(n,['short_grass','tall_grass','fern','large_fern','bush','poppy','oxeye_daisy','cornflower','azure_bluet','leaf_litter','firefly_bush','sugar_cane','dandelion','wildflowers','moss_carpet','lily_pad','allium','sunflower','pink_petals','lily_of_the_valley','pink_tulip','white_tulip','blue_orchid','brown_mushroom','hanging_roots','red_mushroom'])[V]; so=~(air|w|pl); L,c=ND.label(so,np.ones((3,3,3))); g=set(np.unique(L[0])); sz=np.bincount(L.ravel()); bad=[i for i in range(1,c+1) if i not in g]; loc=ND.find_objects(L); q=[(int(sz[i]),n[V[loc[i-1]][L[loc[i-1]]==i]][0],[int(loc[i-1][a].start+O[b]) for a,b in((2,0),(0,1),(1,2))]) for i in bad]; print(tag,'안 이어진 덩이',len(bad),sorted(q,key=lambda a:-a[0])[:10])
    v=np.argwhere(pl[1:]&(air|w)[:-1]&~np.isin(n,['lily_pad'])[V][1:]); print('  밑이 빈 풀',len(v),[(n[V[y+1,z,x]],int(x+O[0]),int(y+1+O[1]),int(z+O[2])) for y,z,x in v[:5]])
    leak=0
    for a,b in((1,0),(-1,0),(0,1),(0,-1)): leak+=int((w&np.roll(air|pl,(a,b),(1,2))).sum())
    print('  물 옆이 빈 칸',leak,'물 밑 빈 칸',int((w[1:]&(air|pl)[:-1]).sum()))
f(A,'전'); f(V,'후'); ch=V!=A; print('바뀐 것 위',collections.Counter(nm[V[ch]]).most_common(40)); y,z,x=np.nonzero(ch); print('범위',x.min()+O[0],x.max()+O[0],y.min()+O[1],y.max()+O[1],z.min()+O[2],z.max()+O[2])
