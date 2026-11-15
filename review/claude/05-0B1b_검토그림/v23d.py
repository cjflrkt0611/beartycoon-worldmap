import os,sys,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import v23b as V; io=V.io
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장"
c37=np.load(os.path.join(D,'b10','v11_r.3.7.mca.npz'))['chg']; c47=np.load(os.path.join(D,'b10','v11_r.4.7.mca.npz'))['chg']
b1=np.load(B+r"\Editing\05-0B1_경계.npz"); x0,z0,_,_=b1['창']; band=b1['남긴띠']
m=band[3584-z0:4096-z0, 1536-x0:2048-x0]
print('r.3.7 남긴띠 밖 블록',int(((c37&3)>0)[~m].sum()),'바이옴',int(((c37&8)>0)[~m].sum()),'| 남긴띠 안 변경',int((c37>0)[m].sum()))
ys,xs=np.where(c47>0); print('r.4.7 변경 범위 X',2048+xs.min(),2048+xs.max(),'Z',3584+ys.min(),3584+ys.max(),'열',len(xs))
SNOW=('windswept','grove','snowy','frozen','jagged','ice_spikes','taiga')
for f in ['r.3.7.mca','r.4.7.mca']:
    for src,dirp in (('전',V.O),('후',V.SNAP)):
        raw=open(os.path.join(dirp,f),'rb').read(); cnt={}
        for i in range(1024):
            try: _,c=io.parse(io.payload(raw,i)); b=io.chunk_biomes(c)
            except Exception: continue
            u,n=np.unique(b,return_counts=True)
            for a,k in zip(u,n): nm=io.BIO.names[a]; cnt[nm]=cnt.get(nm,0)+int(k)
        bad={k:v for k,v in cnt.items() if any(s in k for s in SNOW)}
        print(f,src,'눈 계열 바이옴 칸(전 높이)',bad)
# 2221,3767 기둥
raw=open(os.path.join(V.SNAP,'r.4.7.mca'),'rb').read(); x,z=2221,3767
_,c=io.parse(io.payload(raw,((z%512)//16)*32+(x%512)//16)); b=io.chunk_biomes(c)
k=((z%16)//4)*4+(x%16)//4
print('2221,3767 기둥 바이옴', sorted(set(io.BIO.names[b[s, (q)*16+k]] for s in range(24) for q in range(4))))
