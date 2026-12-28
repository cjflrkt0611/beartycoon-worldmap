"""32-0 벽 손질이 깎은 다리 끝 4·깃발 기둥 5·길 조각 1의 받침 땅 되살리기. 인자 이름... → 합_벽고침_<이름>.npz"""
from 도구 import *
SEG=dict(다리1=((4643,1893),(4660,1893)),다리2=((5054,1995),(5054,2008)),다리3=((5277,1906),(5277,1924)),다리4=((5277,2093),(5277,2105)),
 깃발1=((4923,1975),None),깃발2=((4964,1961),None),깃발3=((5471,1606),None),깃발4=((4680,1362),None),깃발5=((4659,1389),None),길조각=((5355,1753),None))
D=np.load('../32-0/합_바람벽.npz',allow_pickle=True); K=np.asarray(ids(D['keys'])); C=D['c']; BF=D['b']; AF=D['a']
def do(nm):
    p,q=SEG[nm]; m=30; q0=q or p; b=(min(p[0],q0[0])-m,max(p[0],q0[0])+m,min(p[1],q0[1])-m,max(p[1],q0[1])+m,0,185); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; H,Z,X=V.shape
    k=(C[:,0]>=b[0])&(C[:,0]<b[1])&(C[:,2]>=b[2])&(C[:,2]<b[3])&(C[:,1]>=0)&(C[:,1]<185); c=C[k]; i=(c[:,1],c[:,2]-O[2],c[:,0]-O[0]); bf,af=K[BF[k]],K[AF[k]]
    same=A[i]==af; P0=A.copy(); P0[tuple(a[same] for a in i)]=bf[same]          # 전 모습
    T=TT; hs=lambda W:hmap(W,O).astype(float); h0,h1=hs(P0),hs(A); zz,xx=np.mgrid[b[2]:b[3],b[0]:b[1]].astype(float)
    if q is None:                       # 가까운 온전한 고원 쪽으로 등성이
        keep=(h1>=h0-1)&(h1>h0[p[1]-b[2],p[0]-b[0]]-9); lb,n=ND.label(ND.binary_erosion(keep,iterations=2)); s=np.bincount(lb.ravel()); s[0]=0; big=np.isin(lb,np.nonzero(s>120)[0]); d=np.where(big,np.hypot(xx-p[0],zz-p[1]),1e9); j=np.unravel_index(d.argmin(),d.shape); q=(j[1]+b[0],j[0]+b[2]); print(nm,'고원 쪽',q,'거리',round(float(d.min()),1)); 
        if d.min()>1e8: return
    e=np.array(q,float)-p; L=max(e@e,1e-9); t=(((xx-p[0])*e[0]+(zz-p[1])*e[1])/L).clip(0,1); ds=np.hypot(xx-p[0]-t*e[0],zz-p[1]-t*e[1]); rn=np.random.default_rng(len(nm)*7+p[0]); nz=lambda s:(lambda a:a/a.std())(ND.gaussian_filter(rn.normal(0,1,(Z,X)),s))
    r0=(5.2 if nm[:2]=='다리' else 3.6)+nz(3)*.8; r1=8.5+nz(3.5)*2.6; w=np.clip(1-(ds-r0)/np.maximum(r1,3.5),0,1); w=w*w*(3-2*w); w=np.where(ds<r0,1,w); tgt=np.where(w>0,h1+w*(h0-h1)+nz(1.6)*1.3*((w>0.02)&(w<.98)),-99)
    x_=i; ok=same&(w[x_[1],x_[2]]>0); sb=~(T['air']|T['plant'])[bf]; sa=~(T['air']|T['plant'])[af]; ww=w[x_[1],x_[2]]; tt=tgt[x_[1],x_[2]]
    r=ok&(((ww>=.999))|(sb&~sa&(c[:,1]<=tt)))                                     # 가운데는 전 그대로, 둘레는 비탈까지만
    V[tuple(a[r] for a in i)]=bf[r]
    ch=V!=A; hn=hs(V)                                                             # 섞은 자리 윗면 재질
    for a,g in np.argwhere(ch.any(0)&(w<.999)):
        y=int(hn[a,g]); nm_=nx(V[y,a,g]); 
        if ch[y,a,g] and V[y+1,a,g]==AIR and nm_ in('stone','andesite','tuff','diorite','dirt') and max(abs(hn[a,g]-hn[min(a+1,Z-1),g]),abs(hn[a,g]-hn[a,min(g+1,X-1)]))<=1: V[y,a,g]=B.id('grass_block')
    V[:]=orphan(V,A); ch=V!=A; s26=~(T['air']|T['plant']|T['fluid'])[V]; lb,n=ND.label(s26,np.ones((3,3,3))); s=np.bincount(lb.ravel()); s[0]=0; edge=set(np.unique(np.concatenate([lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()])).tolist()); fl=s26&ch&~np.isin(lb,list(edge)); V[fl]=AIR
    print(nm,'되살림',int((V!=A).sum()),'뜬 칸 지움',int(fl.sum()),'물 바뀜',int((T['fluid'][A]&(V!=A)).sum()),'인공 바뀜',int((T['art'][A]&(V!=A)).sum())); lst('합_벽고침_'+nm,A,V,O)
    c0=(p[0]+q[0])/2,(p[1]+q[1])/2; y0=h0[p[1]-b[2],p[0]-b[0]]
    return A,V,O,p,q,y0
if __name__=='__main__':
    for nm in sys.argv[1:]:
        R=do(nm)
        if R and nm[:2]=='다리':
            A,V,O,p,q,y0=R; ax=(p[1]==q[1]); st=lambda W,x,z: (int(np.abs(np.nonzero((lambda s:s)(np.array([(TT['air']|TT['plant'])[W[y,z-O[2],x-O[0]]] and (TT['air']|TT['plant'])[W[y+1,z-O[2],x-O[0]]] and not (TT['air']|TT['plant'])[W[y-1,z-O[2],x-O[0]]] for y in range(1,W.shape[0]-2)])))[0]+1-y0).min()),)
            ends=((p[0]-24,p[1]),(q[0]+24,q[1])) if ax else ((p[0],p[1]-24),(q[0],q[1]+24))
            def snap(W,x,z):
                ys=[y for y in range(1,W.shape[0]-2) if (TT['air']|TT['plant'])[W[y,z-O[2],x-O[0]]] and (TT['air']|TT['plant'])[W[y+1,z-O[2],x-O[0]]] and not (TT['air']|TT['plant'])[W[y-1,z-O[2],x-O[0]]]]; return (min(ys,key=lambda y:abs(y-y0-2)),z-O[2],x-O[0])
            for t,W in(('지금',A),('고친 뒤',V)):
                s,e=snap(W,*ends[0]),snap(W,*ends[1]); d=walk(W,s)[0]; print('  ',nm,t,'걸어서 이어짐',bool(d[e]>=0),s,e)
            eyes(V,O,[(nm+' 고친 뒤 · 옆',(p[0]+(0 if ax else 26),y0+6,p[1]+(26 if ax else 0)),((p[0]+q[0])/2,y0-10,(p[1]+q[1])/2),80),(nm+' · 위',((p[0]+q[0])/2+16,y0+26,(p[1]+q[1])/2+16),((p[0]+q[0])/2,y0-4,(p[1]+q[1])/2),80)],f'_벽고침_{nm}.png')
