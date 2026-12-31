"""전/후 갇힌 칸을 '원래 못 가던 곳'과 '이번에 막힌 곳'으로 가름. 덩이마다 자리와 둘레 사다리·계단"""
from 살림 import *; from 설계 import 안; from 검사 import load; from 걷는땅 import walk; import 사람그림 as SG
def f(i):
    V,A,O,K=load(i); m=SG.GT.ids(K); V,A=m[V],m[A]; nm=np.array(io.REG.names).astype(str); r0=방(i,A,nm)[0]; r1=방(i,V,nm)[0]
    def big(W): *_,ok,L=walk(W,nm); c=np.bincount(L[ok&r0]); return ok,L,L==c[0:].argmax()
    o0,L0,W0=big(A); o1,L1,W1=big(V); out=[]
    for y in 안[i]:
        k=y-O[1]; tr=r1[k]&o1[k]&~W1[k]; new=tr&W0[k]; old=tr&~W0[k]; g=[]
        for lb in np.unique(L1[k][tr]):
            q=np.argwhere(tr&(L1[k]==lb))
            if len(q)<4: continue
            lad=[(int(x)+O[0],y+dy,int(z)+O[2]) for dy in(-1,0,1,2) for z,x in np.argwhere(nm[V[k+dy]]=='ladder')][:4]
            g.append((len(q),'이번에' if new[tuple(q.T)].mean()>.5 else '원래',(int(q[:,1].mean())+O[0],y,int(q[:,0].mean())+O[2]),'칸범위c,r',q.min(0)[::-1].tolist(),q.max(0)[::-1].tolist(),'사다리',lad))
        if tr.any(): out.append((y,'이번에 막힘',int(new.sum()),'원래 못 감',int(old.sum()),g))
    return i,out
if __name__=='__main__':
    with Pool(5) as p:
        for i,o in p.imap(f,list(안)):
            for a in o: print(i,이름[i],*a)
