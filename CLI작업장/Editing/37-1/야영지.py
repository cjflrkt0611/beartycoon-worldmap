"""37-13 방랑자무리 야영지 자리 고르기(정본 읽기만). 목표 둘레 90칸에서 넓고 평평하고 걸어 닿는 하늘 밑 땅. python 야영지.py [이름…]"""
import sys,math,json; from 공용 import *; from 걷는땅 import walk; import scipy.ndimage as ND; from multiprocessing import Pool
목표={1:('가운데 들 갈림길',2860,2660),2:('숲 동쪽 들머리',1830,3040),3:('사막 서쪽 들머리',4340,3180),4:('화산 남쪽 기슭',1530,1880),5:('유성의 폭포 앞',4250,2110),6:('설원 남쪽 들머리',3860,1180),7:('늪 북쪽 들머리',1960,3760),8:('노을숲 남쪽 들머리',2790,2010),9:('남쪽 바닷가',3560,4230),
 90:('남쪽 뭍 끝',3150,3960),91:('참방대는물가 서',3600,4440)}
def f(a):
    n,(nm_,x,z)=a; R=100; V=rdw(x-R,x+R,z-R,z+R,-64,240); nm=np.array(io.REG.names).astype(str); air,sol,st,ok,L=walk(V,nm); air=air>0
    sk=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0); c=np.bincount(L[ok&sk]); W=(L==np.argmax(c))&sk&((st>0)&(ok>0)); H=np.where(W.any(0),W.argmax(0)-64,-999)
    under=np.array(list(nm)+['?'])[V]; good=H>-900
    r=9; yy,xx=np.mgrid[-r:r+1,-r:r+1]; disc=(yy**2+xx**2<=r*r+2); B=[]
    for i in range(r+2,2*R-r-2,2):
        for j in range(r+2,2*R-r-2,2):
            h=H[i,j]
            if h<-900: continue
            q=H[i-r:i+r+1,j-r:j+r+1][disc]; fl=(abs(q-h)<=1).mean(); 
            if fl<.8: continue
            B.append((fl*10-math.hypot(i-R,j-R)*.02-np.abs(q[q>-900]-h).mean()*2,x-R+j,h,z-R+i,round(fl,2),str(under[h+64-1,i,j])))
    B.sort(reverse=True); K=[]
    for b in B:
        if all(math.hypot(b[1]-k[1],b[3]-k[3])>25 for k in K): K.append(b)
        if len(K)==5: break
    return n,nm_,(x,z),int(good.sum()),[(round(float(b[0]),1),int(b[1]),int(b[2]),int(b[3]),float(b[4]),b[5]) for b in K]
if __name__=='__main__':
    with Pool(5) as p:
        for r in p.imap(f,[(k,v) for k,v in 목표.items() if len(sys.argv)<2 or str(k) in sys.argv[1:]]): print(*r,sep=' | ',flush=True)
