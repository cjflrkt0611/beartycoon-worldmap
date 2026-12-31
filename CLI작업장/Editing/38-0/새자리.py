"""동선 지도에서 무리마다 길목 → 그 둘레 70칸에서 평평한 자리 → 길에서 보이는지. 결과 새자리.json"""
import sys,json,math; sys.path.insert(0,'../37-1')
import numpy as np, scipy.ndimage as ND; from multiprocessing import Pool; from 방랑자 import 무리; from 동선 import 마을
# 무리마다 길목 범위 (x0,x1,z0,z1): 자기 던전으로 갈리는 갈림길·병목이 들어가게(동선 그림에서)
범위={5:(4040,4290,1930,2200)}
def f(a):
    g,(x0,x1,z0,z1)=a; from 공용 import rdw,io; from 걷는땅 import walk
    z=np.load('동선.npz'); G=lambda q:ND.gaussian_filter(z[q],2.0); fl=G('flow'); my=G('던_'+무리[g-1][1]); s=np.sqrt(fl*my); m=np.zeros_like(s,bool); m[z0//8:z1//8,x0//8:x1//8]=1; m&=z['w']<.2
    for k,(vx,vz) in 마을.items(): yy,xx=np.mgrid[:750,:750]; m&=np.hypot(xx*8-vx,yy*8-vz)>170
    out=[]; q=np.where(m,s,-1); 
    for _ in range(3):
        i=np.unravel_index(q.argmax(),q.shape); X,Z=int(i[1]*8+4),int(i[0]*8+4); yy,xx=np.mgrid[:750,:750]; q=np.where(np.hypot(xx-i[1],yy-i[0])<14,-1,q)
        R=76; V=rdw(X-R,X+R,Z-R,Z+R,-64,250); nm=np.array(io.REG.names).astype(str); air,sol,st,ok,L=walk(V,nm); air=air>0; sk=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0); w0=(ok>0)&sk
        if not w0.any(): continue
        c=np.bincount(L[w0]); W=(L==c.argmax())&sk&(st>0)&(ok>0); H=np.where(W.any(0),W.argmax(0)-64,-999); r=9; yy,xx=np.mgrid[-r:r+1,-r:r+1]; D=yy**2+xx**2<=r*r+2
        path=ND.zoom(z['flow'][(Z-R)//8:(Z-R)//8+20,(X-R)//8:(X-R)//8+20],8,order=0)[(Z-R)%8:(Z-R)%8+2*R,(X-R)%8:(X-R)%8+2*R]; th=np.sort(path.ravel())[-int(.04*path.size)]; P=np.argwhere((path>=max(th,1e-6))&(H>-900)); dp=ND.distance_transform_edt(~((path>=max(th,1e-6))))
        opq=~air; best=[]
        for a_ in range(r+2,2*R-r-2,3):
            for b_ in range(r+2,2*R-r-2,3):
                h=H[a_,b_]
                if h<-900 or not 9<=dp[a_,b_]<=34: continue
                k=H[a_-r:a_+r+1,b_-r:b_+r+1][D]; fla=(abs(k-h)<=1).mean()
                if fla<.8: continue
                best.append((fla*10-dp[a_,b_]*.05-abs(np.where(k>-900,k,h+6)-h).mean()*2,a_,b_,h,fla))
        best.sort(reverse=True)
        for sc,a_,b_,h,fla in best[:14]:
            # 길 위 눈높이에서 깃발(땅+4)이 보이는 몫
            rng=np.random.default_rng(0); T=P[rng.permutation(len(P))[:60]]; v=0
            for p in T:
                e=np.array((H[tuple(p)]+64+1.6,p[0]+.5,p[1]+.5)); t=np.array((h+64+4.,a_+.5,b_+.5)); n=int(np.linalg.norm(t-e)*2)+2; I=(e+(t-e)*np.linspace(0.02,.98,n)[:,None]).astype(int); v+=not opq[I[:,0],I[:,1],I[:,2]].any()
            out.append((round(sc+6*v/max(1,len(T)),2),X-R+b_,int(h),Z-R+a_,round(float(fla),2),'길까지',int(dp[a_,b_]),'보이는 몫',round(v/max(1,len(T)),2),'흐름',round(float(fl.flat[i[0]*750+i[1]]),1),'내 던전',round(float(my.flat[i[0]*750+i[1]]),2)))
    out.sort(reverse=True); K=[]
    for o in out:
        if all(math.hypot(o[1]-k[1],o[3]-k[3])>20 for k in K): K.append(o)
    z_=[int(무리[g-1][4][0])//8,int(무리[g-1][4][1])//8]; return g,무리[g-1][0],'옛 자리 흐름',round(float(fl[z_[1],z_[0]]),1),K[:4]
if __name__=='__main__':
    N={}
    with Pool(5) as p:
        for r in p.imap(f,범위.items(),chunksize=1):
            print(*r[:4]); [print('    ',k) for k in r[4]]
            if r[4]: N[r[0]]=[int(v) for v in r[4][0][1:4]]
    json.dump(N,open('새자리.json','w',encoding='utf8'))
