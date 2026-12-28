import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections,json
D=np.load('설계.npz'); m=D['m']; AR=Path(L.AR); K=io.REG
def col(x,z,a,b): V=C.load_box(AR,x,x+1,z,z+1,a,b)[:,0,0]; o=[];p=None
for x,z in((3900,760),(4200,700),(4650,480),(3752,300),(4860,945),(5100,900),(4300,265),(5000,1200)):
    y=int(D['nat'][z,x-3400]); V=C.load_box(AR,x,x+1,z,z+1,-64,200)[:,0,0]; s=[K.keys[q].replace('minecraft:','') for q in V[y+64-40:y+64+4]]; r=[];
    for q in s:
        if r and r[-1][0]==q: r[-1][1]+=1
        else: r.append([q,1])
    print(x,z,'땅',y,r)
    raw=(AR/f'r.{x>>9}.{z>>9}.mca').read_bytes(); root=io.parse(io.payload(raw,((z&511)>>4)*32+((x&511)>>4)))[1]; b=np.array(io.chunk_biomes(root)).reshape(96,4,4)[:,(z&15)>>2,(x&15)>>2]; t=[]
    for i,q in enumerate(b):
        if not t or t[-1][1]!=io.BIO.names[q]: t.append((i*4-64,io.BIO.names[q]))
    print('   바이옴',t)
M=np.load('지도_설원.npz'); W=np.s_[0:1500,1352:3852]; nm=M['names']; f=~m&(D['nat']>14)&(D['nat']<34); f[:300]=0; f[1100:]=0; f[:,:100]=0; f[:,1300:]=0
print('눈밭 겉',collections.Counter(nm[M['sf'][W][f]].tolist()).most_common(14)); print('눈밭 땅',collections.Counter(nm[M['top'][W][f]].tolist()).most_common(8))
a=(M['art'][W]>0)&m; lab,n=ndi.label(ndi.binary_dilation(a,iterations=3)); 
for i,s in enumerate(ndi.find_objects(lab)):
    q=(lab[s]==i+1)&a[s]
    if q.sum()>=3: print(s[1].start+3400,s[1].stop+3400,s[0].start,s[0].stop,int(q.sum()),collections.Counter(nm[M['sf'][W][s][q]].tolist()).most_common(3),'땅',int(D['nat'][s][q].min()),int(D['nat'][s][q].max()),'→',int(D['new'][s][q].min()),int(D['new'][s][q].max()))
