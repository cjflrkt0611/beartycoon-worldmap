import os,sys,numpy as np,collections,json
from multiprocessing import Pool
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"; sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
W=B+r"\CLI작업장\월드\BearTycoon_W07_6000\dimensions\minecraft\overworld\region"
def work(f):
    raw=open(os.path.join(W,f),'rb').read(); rx,rz=map(int,f.split('.')[1:3]); out=[]
    for i in range(1024):
        try: _,c=io.parse(io.payload(raw,i))
        except Exception: continue
        v=io.chunk_volume(c); N=io.REG.names
        ids=[j for j,n in enumerate(N) if n=='cactus']
        if not ids: continue
        m=np.isin(v,ids)
        if not m.any(): continue
        AIR=[j for j,n in enumerate(N) if n in('air','cave_air')]
        ys,zs,xs=np.nonzero(m)
        for y,z,x in zip(ys,zs,xs):
            if y>0 and m[y-1,z,x]: continue  # only bottoms
            h=1
            while y+h<384 and m[y+h,z,x]: h+=1
            below=N[v[y-1,z,x]]
            side=[]
            for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
                zz,xx=z+dz,x+dx
                if 0<=zz<16 and 0<=xx<16:
                    for k in range(h):
                        n=N[v[y+k,zz,xx]]
                        if n not in('air','cave_air','cactus') and 'flower' not in n: side.append(n)
            top=N[v[y+h,z,x]] if y+h<384 else ''
            out.append((rx*512+(i%32)*16+int(x),int(y)-64,rz*512+(i//32)*16+int(z),h,below,sorted(set(side)),top))
    return out
if __name__=='__main__':
    fs=[f for f in os.listdir(W) if f.endswith('.mca') and 6<=int(f.split('.')[1])<=11 and 4<=int(f.split('.')[2])<=9]
    with Pool(8) as p: res=[c for r in p.map(work,fs) for c in r]
    json.dump(res,open('cactus.json','w'),default=int,ensure_ascii=False)
    print('선인장 기둥',len(res))
    print('높이',collections.Counter(r[3] for r in res).most_common())
    print('밑 블록',collections.Counter(r[4] for r in res).most_common(10))
    print('옆에 고체',sum(1 for r in res if r[5]),collections.Counter(s for r in res for s in r[5]).most_common(8))
    print('위',collections.Counter(r[6] for r in res).most_common(5))
    xs=np.array([r[0] for r in res]); zs=np.array([r[2] for r in res])
    print('범위 X',xs.min(),xs.max(),'Z',zs.min(),zs.max())
    # spacing regularity: nearest neighbor distances
    from scipy.spatial import cKDTree
    t=cKDTree(np.c_[xs,zs]); d,_=t.query(np.c_[xs,zs],k=2); nn=d[:,1]
    print('최근접 거리 분포',np.percentile(nn,[5,25,50,75,95]).round(1),collections.Counter(np.round(nn).astype(int)).most_common(6))
    print('16칸 격자 위치 mod',collections.Counter(zip(xs%16,zs%16)).most_common(5))
