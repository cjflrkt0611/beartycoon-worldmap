"""42-0 바람 고원 폭포 밑: 구덩이 못(Y9)을 Y22까지 올려 석회 계단 못과 잇고, 동쪽에 18단 못을 더함. 폭포.py → 물.py와 같은 꼴의 파일(_폭.npz 등)"""
from 물 import *
k='폭'; B=자리.S[k]['box']; O=(B[0],B[4],B[2]); V=rdw(*B).astype(np.int32); H,Z,X=V.shape; N=V.copy(); zz,xx=np.mgrid[B[2]:B[3],B[0]:B[1]]; yi=lambda y:y-O[1]
CAL,STO,GRV,SRC=SN('calcite'),SN('stone'),SN('gravel'),SN('water',level='0'); F1,F8=SN('water',level='1'),SN('water',level='8'); nm=NM(); so=~(TT['air']|TT['plant']|TT['tree']|TT['fluid']); K=np.array(list(io.REG.keys)+['?']); src0=V==SRC
n2=lambda s,q:(lambda a:a/a.std())(ND.gaussian_filter(np.random.default_rng(46100+q).standard_normal((Z,X)),s))
def surf(A): a=so[A]; a[yi(30):]=0; return np.where(a.any(0),H-1-np.argmax(a[::-1],0),0)+O[1]
g=surf(V); wold=np.where(src0[:yi(30)].any(0),yi(30)-1-np.argmax(src0[:yi(30)][::-1],0)+O[1],-999); wold=np.where(wold>=g,wold,-999)
old9=(wold==9)&(zz<=2405)                                         # 지금 폭포 못
# 1) 폭포 못: Y22에서 빈 칸을 폭포 자리부터 채워 본 모양. 동쪽과 남쪽은 굽은 물가로 막음
L=22; free=~so[V[yi(L)]]|old9|(V[yi(L)]==SRC); lim=(xx<=5138.5+1.6*n2(3,1))&(zz<=2400.6+1.3*n2(3,2)+np.clip((5126-xx)*.05,-1,1))&(zz>=2380)&(xx>=5111)
m=free&lim&(wold!=22)&(wold!=20); l,_=ND.label(m); m=l==l[2394-B[2],5131-B[0]]; core=ND.binary_opening(m,np.ones((3,3))); l,_=ND.label(core); core=l==l[2394-B[2],5131-B[0]]; nook=m&~core
# 2) 동쪽 18단 못
th=np.arctan2(zz-2396.6,xx-5144.2); e18=np.hypot((xx-5144.2)/5.6,(zz-2396.6)/4.4)+.10*np.sin(3*th+1)+.08*n2(2.5,3)<1; e18&=(wold==-999)&(ND.distance_transform_edt(~core)>3.2)&(ND.distance_transform_edt(wold!=13)>=0)&(ND.distance_transform_edt(~(wold==13))>1.5); e18=ND.binary_opening(e18,np.ones((3,3)))
th=np.arctan2(zz-2406.,xx-5155.); e11=ND.binary_opening((np.hypot((xx-5155.)/5.4,(zz-2406.)/4.2)+.13*np.sin(3*th+2.2)+.09*n2(2.5,5)<1)&(wold==-999),np.ones((3,3))); wat=core|e18|e11; LV=np.where(core,22,np.where(e18,18,np.where(e11,11,-99))); oldw=(wold>-999)&~old9
# 3) 서쪽 22단 못으로 이어지는 같은 높이 물목
w22=wold==22; ch=np.zeros((Z,X),bool); cz,cx=np.nonzero(core&(xx<5130)); wz,wx=np.nonzero(w22); T=cKDTree(np.c_[cz,cx]); d,i=T.query(np.c_[wz,wx]); j=np.argmin(d+.15*abs(wx+B[0]-5121)); p0,p1=np.array([cz[i[j]],cx[i[j]]],float),np.array([wz[j],wx[j]],float); print('물목',p0+[B[2],B[0]],p1+[B[2],B[0]],round(float(d[j]),1))
for t in np.linspace(-.1,1.1,30): q=p0+(p1-p0)*t; ch|=np.hypot(zz-B[2]-q[0],xx-B[0]-q[1]-.8*np.sin(t*5))<=2.3
ch&=~oldw&~core; LV=np.where(ch,22,LV); wat|=ch
# 둘레 높이: 못 둘레는 물높이 석회 턱, 바깥은 1:1로 흘러내린 석회 비탈
al=wat|oldw; LL=np.where(wat,LV,np.where(oldw,wold,-99)); G=g.copy(); G=np.where(old9&~core,-60,G); mat=np.zeros((Z,X),bool)
for Lq,M,sp in((22,core|ch,1.),(18,e18,1.45),(11,e11,1.)):
    D=ND.distance_transform_edt(~M); s=Lq-np.maximum(0,np.round((D-1.9)*(1+.28*n2(6,Lq+2).clip(-1.6,1.6))+.5*n2(1.6,Lq)+.5*n2(4,Lq+1)+1.1*n2(3,Lq+3)*np.clip((D-3)/5,0,1)+np.maximum(0,D-8)*.95)*sp); r=~al&(D<16)&(s>G); G=np.where(r,s,G).astype(int); mat|=r
low12=ND.binary_dilation(wold==12,np.ones((3,3)),iterations=4)&(zz>=2411)&~al; G=np.where(low12&(G>g),np.maximum(g,np.minimum(G,12)),G); mat&=~(low12&(G<=g))
for q_ in(13,17): low=ND.binary_dilation(wold==q_,np.ones((3,3)),iterations=3)&~al&~ND.binary_dilation(core|ch|e18,np.ones((3,3)),iterations=2); G=np.where(low&(G>g),np.maximum(g,np.minimum(G,q_)),G); mat&=~(low&(G<=g))
near22=~al&(ND.binary_dilation(core|ch,np.ones((3,3)),iterations=2)); hi=near22&(g>22)&(g<=27)&(zz>2391)                     # 서남쪽 언덕에서 물로 내려서는 완만한 턱
D=ND.distance_transform_edt(~(core|ch)); step=~al&(g>22)&(g<=27)&(zz>=2392)&(D<9); G=np.where(step,np.minimum(g,22+np.maximum(0,np.round(.75*(D-1.2)))),G).astype(int); cutm=step&(G<g)
G=np.where(nook&~wat,np.maximum(G,22),G); mat|=nook&~wat
# 블록
Y=np.arange(H)[:,None,None]+O[1]; dep=np.clip(np.round(1.3+.55*ND.distance_transform_edt(wat)),1,6).astype(int); dep=np.where(e18|e11,np.minimum(dep,3),dep); dep=np.where(ch,2,dep); bed=np.where(wat,LV-dep,0)
free3=~so[N]; c=wat[None]
N[c&(Y<=LV)&(Y>bed)]=SRC; N[c&(Y<=bed)&(Y>bed-2)]=CAL; N[c&(Y<=bed-2)&((Y>=2)|(Y>g))&free3]=STO
a=c&(Y>LV)&(Y<=28)&so[N]&(Y<=g); N[a]=AIR; N[c&(Y>LV)&(Y<=LV+2)&TT['plant'][N]]=AIR
r=(mat&(G>g)|((old9|nook)&~wat))[None]; N[r&(Y<=G)&(Y>G-3)]=CAL; N[r&(Y<=G-3)&((Y>=2)|(Y>g))&~so[N]]=STO; N[r&(Y>G)&(Y<=G+3)&(TT['plant']|TT['fluid'])[N]]=AIR; N[r&(Y<=G)&(Y>G-3)&~so[N]]=CAL
r=cutm[None]; N[r&(Y>G)&(Y<=g+2)]=AIR; lip=D<2.6+.8*n2(2,7); N[r&(Y==G)&~lip[None]]=SN('grass_block',snowy='false'); N[r&(Y==G)&lip[None]]=CAL
# 떠 있던 20단 못 밑을 채움
u=(oldw&(wold==20)|ND.binary_dilation(old9,iterations=2))&~wat; a=u[None]&(Y<19)&(Y>=2)&~so[N]&(Y<wold.clip(-60)-0); a&=ND.binary_dilation(old9,iterations=3)[None]; N[a]=STO
# 4) 단마다 물 떨어지는 어귀: (윗 못, 아랫 못, 가까운 자리, 폭)
cur=np.where(wat,LV,np.where(oldw,wold,-99)); allw=wat|oldw; PAIR=[(22,20,(5130,2401),2),(22,18,(5140,2396),2),(18,13,(5144,2400),2),(18,11,(5150,2401),.9),(20,9,(5131,2409),1.5),(22,17,(5110,2407),1.5),(17,12,(5110,2410),1),(22,12,(5119,2410),1),(12,6,(5113,2415),1)]; done=[]
for a_,b_,(px,pz),w in PAIR:
    A=np.argwhere((cur==a_)&(np.hypot(xx-px,zz-pz)<13)); Bq=np.argwhere((cur==b_)&(np.hypot(xx-px,zz-pz)<13))
    if not len(A) or not len(Bq): print('못 이음',a_,b_); continue
    d,i=cKDTree(A).query(Bq); j=np.argmin(d+.12*np.hypot(Bq[:,1]+B[0]-px,Bq[:,0]+B[2]-pz)); p,q=A[i[j]].astype(float),Bq[j].astype(float); n=int(np.hypot(*(q-p)))*3+2; cells=set()
    for t in np.linspace(0,1,n):
        r_=p+(q-p)*t
        for dz in range(-3,4):
            for dx in range(-3,4):
                z_,x_=int(round(r_[0]))+dz,int(round(r_[1]))+dx
                if np.hypot(z_-r_[0],x_-r_[1])<=w and cur[z_,x_]==-99: cells.add((z_,x_))
    cells=[c_ for c_ in cells if np.hypot(c_[0]-q[0],c_[1]-q[1])>=0]
    for z_,x_ in cells:                                          # 어귀는 윗물 높이 한 칸 물길, 밑은 석회
        N[yi(a_)+1:yi(a_)+4,z_,x_]=AIR; N[yi(a_),z_,x_]=SRC; h=yi(a_)-1
        while h>0 and (h>=yi(a_)-2 or not so[N[h,z_,x_]]): N[h,z_,x_]=CAL; h-=1
        cur[z_,x_]=a_; wat[z_,x_]=1; LV[z_,x_]=a_; dep[z_,x_]=1
    done.append((a_,b_,tuple(int(v) for v in(p[1]+B[0],p[0]+B[2])),len(cells)))
print('어귀',done); allw=wat|oldw
for it in range(40):                                              # 물이 옆으로 새는 곳: 밑에 못이 있으면 떨어지는 물, 아니면 석회 턱
    fix=0; ap=(TT['air']|TT['plant'])
    for z_,x_ in np.argwhere(cur>-99):
        y=yi(cur[z_,x_])
        if N[y,z_,x_]!=SRC: continue
        for a,b in((0,1),(0,-1),(1,0),(-1,0)):
            q,l_=z_+a,x_+b
            if not(0<=q<Z and 0<=l_<X) or not ap[N[y,q,l_]]: continue
            if not (wat[z_,x_] or wat[max(0,z_-1):z_+2,max(0,x_-1):x_+2].any()): continue
            h=y-1
            while h>0 and ap[N[h,q,l_]]: h-=1
            if N[h,q,l_]==SRC and h<y-1: N[h+1:y,q,l_]=F8; N[y,q,l_]=F1
            elif N[h,q,l_] in(F1,F8): pass
            else: N[h+1:y+1,q,l_]=CAL
            fix+=1
    if not fix: break
print('샘 고침 돌림',it)
# 폭포 기둥 밑동: Y22 위는 그대로 떨어지는 물
a=core[None]&(Y>22)&(V==SRC); N[a&(Y<30)]=F8
cutb=(xx>=5102)&(xx<=5110)&(zz>=2368)&(zz<=2378); N=np.where(cutb[None]&~(N==SRC),V,N)
# 사람이 들어가면 못 나오는 좁은 틈·구덩이를 메움(새로 생긴 것만)
import 틈; kp=np.zeros((Z,X),bool); kp|=(cur>-99); pk=(xx>=5126)&(xx<=5138)&(zz>=2400)&(zz<=2408)&(cur==-99); a=pk[None]&(Y>=5)&(Y<=18)&~so[N]&(N!=F1)&(N!=F8)&ND.binary_dilation(~so[V]&(Y<=9),np.ones((3,3,3)),iterations=2); N=N.astype(np.int32); N=틈.fill(N,V,list(io.REG.keys),surf(V)-O[1],STO,CAL,kp)
N=orphan(N,V); allw=(N==SRC)[:yi(30)].any(0); c2=(N!=V).any(0); print('바뀐 칸',int((N!=V).sum()),'폭포 못 물 칸',int(core.sum()),'18단',int(e18.sum()),'물목',int(ch.sum()),'메운 땅',int((mat).sum()))
g2=surf(N); y,z,x=np.nonzero(N!=V); n=len(y); u,i=np.unique(np.r_[V[y,z,x],N[y,z,x]],return_inverse=True); np.savez_compressed('_폭.npz',c=np.c_[x+O[0],y+O[1],z+O[2]].astype(np.int32),b=i[:n].astype(np.int32),a=i[n:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u]))
np.save('_V폭.npy',V.astype(np.uint16)); np.save('_N폭.npy',N.astype(np.uint16)); json.dump(list(io.REG.keys),open('_이름폭.json','w')); wn=wat; LV=np.where(wn,LV,np.where(oldw,wold,LV)); np.savez_compressed('_면폭.npz',g=g,G=g2,wat=wn,LV=LV,dep=dep,ch=c2,allw=allw,wold=np.where(oldw,wold,-999),built=np.zeros((Z,X),bool),Din=ND.distance_transform_edt(wn),lipr=np.zeros((Z,X),bool),PI=np.array([(5128,23,2402)]))
topmap(N,O,'블록_폭.png',8,10,30)
