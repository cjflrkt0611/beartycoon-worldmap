"""원래 못 가던 덩이와 큰 덩이 사이의 가장 가까운 두 칸과 그 사이 블록"""
from 살림 import *; from 검사 import load; from 걷는땅 import walk; import 사람그림 as SG; from scipy.spatial import cKDTree
def f(a):
    i,y=a; V,A,O,K=load(i); m=SG.GT.ids(K); V=m[V]; nm=np.array(io.REG.names).astype(str); r=방(i,V,nm)[0]; *_,ok,L=walk(V,nm); W=L==np.bincount(L[ok&r]).argmax(); k=y-O[1]; T=r[k]&ok[k]&~W[k]; out=[]
    for lb in np.unique(L[k][T]):
        q=np.argwhere(T&(L[k]==lb))
        if len(q)<20: continue
        full=np.argwhere(L==lb); lo=full.min(0)-5; hi=full.max(0)+6; w=np.argwhere(W); w=w[((w>=lo)&(w<hi)).all(1)]; d,j=cKDTree(w).query(full); 
        for s in np.argsort(d)[:200:67]:
            a_,b_=full[s],w[j[s]]; P=[tuple(np.round(a_+(b_-a_)*t).astype(int)) for t in np.linspace(0,1,int(max(abs(b_-a_)))+1)]
            out.append((len(q),round(float(d[s]),1),'갇힌',(int(a_[2])+O[0],int(a_[0])+O[1],int(a_[1])+O[2]),'열린',(int(b_[2])+O[0],int(b_[0])+O[1],int(b_[1])+O[2]),[nm[V[p]]+'/'+nm[V[p[0]+1,p[1],p[2]]] for p in P]))
    return i,y,out
if __name__=='__main__':
  with Pool(6) as p:
    for i,y,o in p.imap(f,[(3,96),(4,138),(7,112),(8,120),(11,102),(20,99)]):
        for a in o: print(i,y,*a)
