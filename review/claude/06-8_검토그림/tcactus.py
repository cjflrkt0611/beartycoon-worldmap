import os,sys,numpy as np,collections
from multiprocessing import Pool
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"; sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
W=B+r"\CLI작업장\월드\BearTycoon_W07_6000\dimensions\minecraft\overworld\region"
G=('green_terracotta','lime_terracotta','green_glazed_terracotta','lime_glazed_terracotta','green_concrete','lime_concrete','green_wool','lime_wool','green_concrete_powder','moss_block')
def work(f):
    raw=open(os.path.join(W,f),'rb').read(); rx,rz=map(int,f.split('.')[1:3]); out=[]
    for i in range(1024):
        try: _,c=io.parse(io.payload(raw,i))
        except Exception: continue
        v=io.chunk_volume(c); N=io.REG.names
        m=np.isin(v,[j for j,n in enumerate(N) if n in G[:-1]])
        if m.any():
            for y,z,x in zip(*np.nonzero(m)): out.append((rx*512+(i%32)*16+int(x),int(y)-64,rz*512+(i//32)*16+int(z),N[v[y,z,x]]))
    return out
if __name__=='__main__':
    fs=[f for f in os.listdir(W) if f.endswith('.mca') and 7<=int(f.split('.')[1])<=11 and 4<=int(f.split('.')[2])<=8]
    with Pool(8) as p: res=[c for r in p.map(work,fs) for c in r]
    print(len(res),collections.Counter(r[3] for r in res))
    if not res: sys.exit()
    from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree; import scipy.sparse as sp
    P=np.array([r[:3] for r in res]); t=cKDTree(P); pr=t.query_pairs(1.8,output_type='ndarray')
    A=sp.coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(len(P),len(P))); n,lab=connected_components(A,directed=False)
    sz=collections.Counter(lab); big=[k for k,c in sz.most_common() if c>=4]
    print('덩어리',n,'4칸↑',len(big))
    for k in big[:40]:
        q=P[lab==k]; print(sz[k],'X',q[:,0].min(),q[:,0].max(),'Y',q[:,1].min(),q[:,1].max(),'Z',q[:,2].min(),q[:,2].max())
