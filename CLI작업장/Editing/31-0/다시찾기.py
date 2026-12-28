"""정본 전체에서 땅과 이어지지 않은 덩이 찾기(읽기만). 뜬것찾기.py <몫> <나눔> → 뜬_<rx>_<rz>.npz"""
import sys,json,time,collections; sys.path.insert(0,'../26-0'); from 공통 import *
AR=Path(L.AR); M=64; Y0,Y1=-40,320; VN=('vine','glow_lichen','snow','moss_carpet','pale_moss_carpet','leaf_litter','lily_pad','hanging_roots','pale_hanging_moss','cobweb','tripwire','light')
def solid():
    T=C.tables(); n=len(io.REG.names); s=~(T['air'][:n]|T['fluid'][:n]|T['plant'][:n]); s&=~np.isin(np.array(io.REG.names),VN); return np.append(s,False)
def run(rx,rz):
    f=Path(f'다시/뜬_{rx}_{rz}.npz')
    if f.exists(): return
    t=time.time(); X,Z=rx*512,rz*512; x0,x1,z0,z1=X-M,X+512+M,Z-M,Z+512+M; V=C.load_box(AR,x0,x1,z0,z1,Y0,Y1).astype(np.int32); S=solid()[V]; h=np.flatnonzero(S.any((1,2))); S=S[:h[-1]+2] if len(h) else S[:2]
    lb,n=ndi.label(S,np.ones((3,3,3),bool)); an=np.zeros(n+1,bool); an[0]=1
    for e in(lb[0],lb[:,0],lb[:,-1],lb[:,:,0],lb[:,:,-1]): an[np.unique(e)]=1
    fl=~an[lb]; idx=np.argwhere(fl); l=lb[fl]; o=np.argsort(l,kind='stable'); idx,l=idx[o],l[o]; u,s=np.unique(l,return_index=True); C_=[];K=[]; k=0; ks={}; v_=[]
    for a,b in zip(s,np.append(s[1:],len(l))):
        q=idx[a:b]; p=q[0]
        if not(M<=p[1]<M+512 and M<=p[2]<M+512): continue
        C_.append(np.stack([q[:,2]+x0,q[:,0]+Y0,q[:,1]+z0],1)); v_.append([ks.setdefault(io.REG.keys[i],len(ks)) for i in V[q[:,0],q[:,1],q[:,2]].tolist()]); K.append(np.full(b-a,k)); k+=1
    np.savez_compressed(f,c=np.concatenate(C_).astype(np.int32) if C_ else np.zeros((0,3),np.int32),v=np.concatenate(v_).astype(np.int32) if v_ else np.zeros(0,np.int32),k=np.concatenate(K) if K else np.zeros(0,int),keys=np.array(list(ks) or ['minecraft:air'])); print(rx,rz,'덩이',k,'칸',sum(map(len,C_)),round(time.time()-t),'초',flush=True)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); R=[(1,4),(1,5),(1,6),(2,4),(2,5),(2,6),(3,2),(3,3),(3,8),(4,1),(4,2),(4,3),(6,8),(6,9),(7,5),(8,5)]; R.sort(key=lambda q:(q!=(1,5),q!=(2,5),q))
    for q in R[a::b]: run(*q)
