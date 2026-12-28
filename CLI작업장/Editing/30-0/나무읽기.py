"""설원 상자의 나무 칸(통나무·잎·그 위 눈)을 덩이로 묶어 둠 → 나무칸.npz (읽기만)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; from concurrent.futures import ProcessPoolExecutor
def one(a):
    rx,rz=a; V=C.load_box(Path(L.AR),rx*512,rx*512+512,rz*512,rz*512+512,-40,240); T=C.tables(); t=T['tree'][V]; sn=T['snow'][V]; s=t.copy(); s[1:]|=sn[1:]&t[:-1]; q=np.argwhere(s); u=V[s]; un=np.unique(u); return q+[-40,rz*512,rx*512],np.array([io.REG.keys[k] for k in un]),np.searchsorted(un,u),t[s]
if __name__=='__main__':
    A=[];K={};I=[];Tr=[]
    with ProcessPoolExecutor(6) as ex:
        for q,k,i,t in ex.map(one,[(x,z) for x in range(6,12) for z in range(3)]):
            lu=np.array([K.setdefault(str(n),len(K)) for n in k],int); A.append(q); I.append(lu[i]); Tr.append(t)
    q=np.concatenate(A); i=np.concatenate(I); t=np.concatenate(Tr); from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    KN=np.array(list(K)); print(len(q),[(str(KN[k]).split(':')[-1],int(c)) for k,c in sorted(enumerate(np.bincount(i)),key=lambda w:-w[1])[:16]])
    # 통나무 덩이를 먼저 묶고 잎은 가까운 덩이에 붙임(이웃 나무의 잎이 닿아도 한 덩이가 되지 않게)
    lg=np.array(['_log' in k or '_wood' in k or '_stem' in k or 'roots' in k for k in KN])[i]; p=cKDTree(q[lg]).query_pairs(1.8,output_type='ndarray'); n=int(lg.sum()); _,l=connected_components(coo_matrix((np.ones(len(p)),(p[:,0],p[:,1])),(n,n)),directed=False); d,j=cKDTree(q[lg]).query(q[~lg],distance_upper_bound=9); lab=np.full(len(q),-1); lab[lg]=l; r=np.full(len(j),-1); ok=np.isfinite(d); r[ok]=l[j[ok]]; lab[~lg]=r
    print('덩이',lab.max()+1,'통나무 없는 잎',int((lab<0).sum())); np.savez_compressed('나무칸.npz',q=q.astype(np.int16),i=i.astype(np.int16),keys=KN,lab=lab,log=lg)
