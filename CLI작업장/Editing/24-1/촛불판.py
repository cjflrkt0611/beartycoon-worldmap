"""촛불 사당 판 뽑기: 가장 적은 초 수를 정수계획으로 정확히 구하고, 눈대중(가까운 것부터 잇기)보다 적게 드는 판만 고름.
인자: 판이름(1|2|3) 씨앗 → 촛불판_<이름>_<씨앗>.json"""
import sys,json,time,numpy as np; from scipy.optimize import milp,LinearConstraint,Bounds; from scipy.sparse import coo_matrix; from collections import deque
def nb(c,W,H): return [(c[0]+a,c[1]+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=c[0]+a<W and 0<=c[1]+b<H]
def solve(W,H,bad,trees,tl=6):      # trees: [(샘,[목표..]),..]; 반환 (초 수, [칸들..])
    free=[(x,y) for x in range(W) for y in range(H) if (x,y) not in bad]; ix={c:i for i,c in enumerate(free)}; n=len(free); K=len(trees)
    E=[(ix[a],ix[b]) for a in free for b in nb(a,W,H) if b in ix]; m=len(E); fix=set(); [fix.update([s]+t) for s,t in trees]
    nv=K*n+K*m; c=np.zeros(nv); lo=np.zeros(nv); hi=np.ones(nv); I=[];J=[];V=[];L=[];U=[]; r=0
    for k,(s,T) in enumerate(trees):
        c[k*n:k*n+n]=[0 if q in fix else 1 for q in free]; hi[K*n+k*m:K*n+(k+1)*m]=len(T)
        for q in [s]+T: lo[k*n+ix[q]]=1
        for v in range(n):
            for e,(a,b) in enumerate(E):
                if a==v or b==v: I.append(r);J.append(K*n+k*m+e);V.append(1 if b==v else -1)
            d=-len(T) if free[v]==s else 1 if free[v] in T else 0; L.append(d);U.append(d); r+=1
        for e,(a,b) in enumerate(E):
            for v in(a,b): I+=[r,r];J+=[K*n+k*m+e,k*n+v];V+=[1,-len(T)];L.append(-np.inf);U.append(0); r+=1
    if K==2:
        for i in range(n): I+=[r,r];J+=[i,n+i];V+=[1,1];L.append(0);U.append(1); r+=1
        for a,b in E: I+=[r,r];J+=[a,n+b];V+=[1,1];L.append(0);U.append(1); r+=1
    it=np.r_[np.ones(K*n),np.zeros(K*m)]; R=milp(c,constraints=LinearConstraint(coo_matrix((V,(I,J)),(r,nv)).tocsr(),L,U),bounds=Bounds(lo,hi),integrality=it,options=dict(time_limit=tl))
    if R.status!=0: return None
    return round(R.fun),[[free[i] for i in range(n) if R.x[k*n+i]>.5 and free[i] not in fix] for k in range(K)]
def greedy(W,H,bad,s,T):         # 가까운 목표부터 하나씩 잇는 눈대중
    tree={s}; T=set(T); used=0
    while T:
        D={c:(0,None) for c in tree}; q=deque(tree); hit=None
        while q:
            c=q.popleft()
            if c in T: hit=c; break
            for b in nb(c,W,H):
                if b not in bad and b not in D: D[b]=(1,c); q.append(b)
        if hit is None: return None
        c=hit
        while c not in tree: tree.add(c); used+=c not in T and c!=hit; c=D[c][1]
        T-=tree
    return used
CFG={'1':(8,8,10,[2],1),'2':(10,10,18,[4],2),'3':(12,12,24,[3,3],2)}
if __name__=='__main__':
    nm,seed=sys.argv[1],int(sys.argv[2]); W,H,nbad,nt,gap=CFG[nm]; rng=np.random.default_rng(seed); t=time.time(); best=None; tried=0
    while time.time()-t<42:
        tried+=1; cs=[(x,y) for x in range(W) for y in range(H)]; rng.shuffle(cs); cs=[tuple(map(int,c)) for c in cs]; src=[(W//2,0)] if len(nt)==1 else [(2,0),(W-3,0)]; bad=set(c for c in cs[:nbad] if c not in src); pool=[c for c in cs[nbad:] if c[1]>=2 and c not in src]; trees=[]; 
        for s,k in zip(src,nt):
            T=[]
            for c in pool:
                if len(T)<k and all(abs(c[0]-d[0])+abs(c[1]-d[1])>=4 for d in T+[s]+[q for _,TT in trees for q in TT]+src): T.append(c)
            trees.append((s,T))
        if any(len(T)<k for (_,T),k in zip(trees,nt)) or max(c[1] for _,T in trees for c in T)<H-3: continue
        g=[greedy(W,H,bad,s,T) for s,T in trees]
        if None in g: continue
        if len(nt)==2 and len({c[0]>W//2 for c in trees[0][1]})==1: continue        # 두 불의 목표가 좌우로 갈리지 않고 엇갈리게
        S=solve(W,H,bad,trees)
        if not S: continue
        if len(nt)==1: sc=(sum(g)-S[0])*10+S[0]
        else:
            al=[solve(W,H,bad,[q]) for q in trees]; 
            if None in al: continue
            sc=(S[0]-al[0][0]-al[1][0])*8+(sum(g)-al[0][0]-al[1][0])*4+S[0]*.5
            if S[0]-al[0][0]-al[1][0]<1: continue
        if len(nt)==1 and sum(g)-S[0]<gap: continue
        if best is None or sc>best['점수']: best=dict(점수=float(sc),W=W,H=H,막힘=sorted(bad),나무=[dict(샘=s,목표=T) for s,T in trees],초=S[0],풀이=S[1],눈대중=g)
    print(nm,seed,'본 판',tried,best and {k:best[k] for k in('점수','초','눈대중')}); best and json.dump(best,open(f'촛불판_{nm}_{seed}.json','w',encoding='utf8'),ensure_ascii=False)
