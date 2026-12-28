"""30-0 시안(설계.npz)을 블록 계획으로: 통째로 옮길 자리·얼음 칼날·나무·볼거리 → 계획.npz (세계 쓰기 0)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections,json,time
X0,Z0,NX,NZ=3400,0,2500,1500; D=np.load('설계.npz'); m=D['m'].copy(); nat=D['nat'].astype(np.int32); f=D['newf'].copy(); pond=D['pond'].copy(); bluff=D['bluff'].copy(); M=np.load('지도_설원.npz'); W=np.s_[0:NZ,X0-2048:X0-2048+NX]; N=M['names']; top=N[M['top'][W]]; art=M['art'][W]>0; hg=M['hg'][W].astype(np.int32)-64; G=ndi.gaussian_filter; zz,xx=np.mgrid[0:NZ,X0:X0+NX]; dist=lambda q:ndi.distance_transform_edt(~q)
K={}; key=lambda s:K.setdefault(s if s.startswith('minecraft:') else 'minecraft:'+s,len(K)); OV={}   # 덧놓을 칸: (y,z,x)→상태
def put(x,y,z,s,force=True):
    if force or (y,z,x) not in OV: OV[(int(y),int(z),int(x))]=s
def noise(s,seed):
    r=np.random.default_rng(seed); n=ndi.zoom(r.standard_normal((int(NZ/s)+5,int(NX/s)+5)),s,order=3)[int(s):int(s)+NZ,int(s):int(s)+NX]; return (n/n.std()).astype(np.float32)
# 0 검토 고침(12/28): 남은 옛 산등·골·고리·이빨 바위를 둘레 땅으로 매끈하게
_n1,_n2=noise(34,301)*1.6+noise(11,302)*.6,noise(20,303)
def ell(x,z,a,b,t=0,j=.10): t=np.radians(t); u,v=(xx-x)*np.cos(t)+(zz-z)*np.sin(t),-(xx-x)*np.sin(t)+(zz-z)*np.cos(t); return np.hypot(u/a,v/b)+_n2*j*.6<1
def heal(q,extra=None):
    global f,m; F_=np.where(m,f,hg).astype(np.float32); _w=np.argwhere(q); s=tuple(slice(int(p),int(r_)+1) for p,r_ in zip(_w.min(0),_w.max(0))); s=tuple(slice(max(k.start-24,0),k.stop+24) for k in s); Q=q[s]; b=F_[s].copy(); i=ndi.distance_transform_edt(Q,return_distances=False,return_indices=True); fx=G(np.where(Q,0,b),2.5)/np.maximum(G((~Q).astype(np.float32),2.5),1e-3); b=np.where(Q,fx[i[0],i[1]],b); fx=np.where(Q,b,fx)
    for r in(16,8,4,2,1):
        for _ in range(140): b=np.where(Q,G(b,r),fx)
    d=ndi.distance_transform_edt(Q); w=np.clip(d/5,0,1); y=b+(_n1[s]*np.clip(d/14,0,1)); y=y if extra is None else y+extra[s]*np.clip(d/18,0,1); f[s]=np.where(Q,F_[s]*(1-w)+y*w,f[s]); m[s]|=Q
_sh=np.zeros_like(m)
for a,b,c,d in((3546,3600,684,745),(5272,5351,693,779),(4105,4166,516,575),(3565,3620,1313,1374),(5576,5660,1196,1281)): _sh[c-4:d+5,a-4-X0:b+5-X0]=1
heal(ell(4403,436,122,33,-1)&~_sh)                                              # 교회 언덕 북쪽 산등
cap=31+_n1; q=ell(4040,462,78,62,-55)&(hg>8); f=np.where(q,np.minimum(np.where(m,f,hg),cap),f); m|=q&(hg>cap); wq=m&ell(4040,462,100,84,-55); g_=G(np.where(m,f,0),9)/np.maximum(G(m.astype(np.float32),9),1e-3); dw=np.clip(ndi.distance_transform_edt(~((~m)&(hg<18)))/14,0,1)*np.clip(ndi.distance_transform_edt(wq)/18,0,1); f=np.where(wq,f*(1-dw)+np.minimum(g_,cap)*dw,f)   # 강 머리 벽
q=ell(3612,664,50,34,-20,.05)&m&~_sh; k_=np.clip(ndi.distance_transform_edt(q)/8,0,1); f=np.where(q,f*(1-k_)+np.minimum(f,62+_n1)*k_,f); f=np.where(q,f*.4+(G(np.where(m,f,hg),3))*.6,f)     # 사당 11호 북쪽
q=m&(xx>3690)&(xx<3945)&(zz<262); w=np.clip(ndi.distance_transform_edt(q)/9,0,1); lo_=20.5+_n1*.8; hi_=np.where(zz<215,24+_n1,99); t_=np.minimum(np.maximum(f,lo_),hi_); f=np.where(q,f*(1-w)+t_*w,f); f=np.where(q,f*(1-w)+G(np.where(m,f,hg).astype(np.float32),4)*w,f)       # 바닷가 안쪽 골
heal(ell(4922,1196,102,72,18)&(zz<1250)&m,extra=-6*np.exp(-((xx-4915)/60.)**2-((zz-1205)/40.)**2).astype(np.float32))      # 옛 벽 고리
heal(ell(4759,1281,34,23,0,.04))                                                 # 이빨 바위
# 1 통째로 옮길 자리(산장 언덕, 돌 유적들). rig>0 인 열은 열 전체를 dy만큼
rig=np.zeros((NZ,NX),np.int16); dyc=np.zeros((NZ,NX),np.int32); LOG=np.char.find(top.astype(str),'stripped')>=0
a=art&m&(~np.isin(N[M['sf'][W]],['stripped_spruce_log','oak_leaves','spruce_leaves'])); lod=np.zeros_like(m); lod[318:430,3698-X0:3814-X0]=1
A=a&lod
for x0,x1,z0,z1 in((3732,3757,386,410),(3758,3781,382,402),(3708,3727,395,413),(3726,3744,357,376)): A[z0:z1,x0-X0:x1-X0]=1
_e=a&(xx>=3774)&(xx<=3812)&(zz>=326)&(zz<=366)&np.isin(top,['dirt_path','brown_terracotta','bee_nest','beehive']); A[326:367,3774-X0:3813-X0]=0; heal(((xx>3792+_n2*2)&(xx<3838+_n2*3)&(zz>300+_n2*3)&(zz<372+_n2*3))&m&(dist(A|_e)>7)); q=ell(3792,344,27,22)&m&(dist(A)>6); k_=np.clip(ndi.distance_transform_edt(q)/5,0,1); f=np.where(q,f*(1-k_)+G(np.where(m,f,hg).astype(np.float32),5)*k_,f); R0=(dist(A)<=5)|(dist(_e)<=1.5); A|=_e; rig[R0]=1; dyc[R0]=-90; g=[(1,-90,'산장 언덕')]
lab,n=ndi.label(dist(a&~lod)<=4)
ice=np.isin(top,['ice','packed_ice','blue_ice']); BL=ndi.binary_opening(ice&(hg-nat>5),iterations=1); bl,nb=ndi.label(dist(BL)<=4)
bdy={}
for i,s in enumerate(ndi.find_objects(bl)):
    q=(bl[s]==i+1)&BL[s]
    if q.sum()<60 or m[s][q].mean()<=.5: continue
    d=int(np.median((f-nat)[s][q])); x=s[1].start+X0; bdy[i+1]=-90 if 3600<x<3720 and s[0].start<400 else (0 if abs(d)<=3 else d)
for i,s in enumerate(ndi.find_objects(lab)):
    q=lab[s]==i+1; c=int((a[s]&q).sum())
    if c<4: continue
    d=int(round(float(np.median((f-nat)[s][q])))); o=[bdy[k] for k in np.unique(bl[s][q]) if k in bdy]; d=o[0] if o else d; rig[s][q]=len(g)+1; dyc[s][q]=d; g.append((len(g)+1,d,f'{s[1].start+X0},{s[0].start} {c}칸'))
rig[~m]=0; print('통째로',g); print('칼날 내림',bdy)
R=rig>0; di,ix=ndi.distance_transform_edt(~R,return_indices=True); tg=(hg+dyc).astype(np.float32); base=np.where(R,np.where(np.isin(top,['x']),tg,nat+dyc),0).astype(np.float32); e=G(base,1.5)/np.maximum(G(R.astype(np.float32),1.5),1e-3); w_=np.clip(1-di/16,0,1); w_=w_*w_*(3-2*w_); f=np.where(m,np.where(R,base,f*(1-w_)+base[ix[0],ix[1]]*w_),f)
# 2 볼거리: 썰매 비탈(산장 언덕 → 언 강)
PT=np.array([(3764,436),(3778,462),(3796,492),(3806,528),(3826,560),(3858,583),(3890,582),(3914,566),(3938,559),(3957,561),(3969,571),(3976,586),(3975,603),(3970,621),(3966,638)],float); t=np.linspace(0,len(PT)-1,1400)
from scipy.interpolate import CubicSpline; cs=CubicSpline(np.arange(len(PT)),PT); L=cs(t); sl=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; F=np.where(m,f,hg).astype(np.float32); gh=ndi.map_coordinates(G(F,2),[L[:,1],L[:,0]-X0],order=1); lo=np.minimum.accumulate(gh); lo=ndi.gaussian_filter1d(lo,30,mode='nearest'); lo=np.minimum.accumulate(lo); riv=-18; iv=int(np.flatnonzero((hg[L[:,1].astype(int),L[:,0].astype(int)-X0]<=-16)&(L[:,0]>3950))[0]); lo[iv:]=riv; print('강 닿는 곳',L[iv].round())
mg=np.where(sl>sl[iv]-60,1.12,.8)*np.gradient(sl)   # 두세 칸에 한 칸 넘게 떨어지지 않게 뒤에서 앞으로 깎음
for i in range(len(lo)-2,-1,-1): lo[i]=min(lo[i],lo[i+1]+mg[i])
lo=np.minimum.accumulate(lo); print('썰매 길이',round(sl[-1]),'위',round(float(lo[0])),'아래',round(float(lo[-1])),'들보다 깊은 곳 최대',round(float((gh-lo).max()),1))
from scipy.spatial import cKDTree; box=np.s_[420:640,3740-X0:4030-X0]; q=np.stack([xx[box],zz[box]],-1).reshape(-1,2); d,j=cKDTree(L).query(q); d=d.reshape(xx[box].shape); j=j.reshape(d.shape); sled=np.zeros_like(m); lev=np.zeros((NZ,NX),np.float32); sled[box]=(d<4.2)&(j>0)&(j<len(L)-1); lev[box]=np.floor(lo[j]); bank=np.zeros((NZ,NX),np.float32)+99; bank[box]=np.where((j>0)&(j<len(L)-1),d,99); rv=(hg<=-16)&~D['m']; nb=(xx>=3984)&(zz>=566)&(zz<650); sled&=~nb
jj=np.zeros((NZ,NX),np.int32)+9999; jj[box]=j; sb=(bank<np.where(jj<iv-6,34,0))&~sled; tgt=lev+np.where(bank<6.4,1.6,1.6+(bank-6.4)*.9); cut=sb&(F>tgt); f=np.where(sled,lev,np.where(cut&~rv,tgt,np.where(sb&(bank<6.4)&~rv,np.maximum(F,lev+1.3),f))); fix=sled&rv&(hg>-18); f=np.where(rv&~fix,hg,f); f=np.where(nb,F,f); chg=((sled|cut|(sb&(bank<6.4)))&~rv&~R|fix)&~nb; m|=chg; sled&=chg|m
# 3 온천
SX,SZ=4846,1055; r=np.hypot(xx-SX,zz-SZ); lv=int(round(float(np.percentile(f[r<14],35)))); wob=noise(7,91)*.10+noise(14,92)*.10; pools=[(4844,1052,7.5,6,lv),(4857,1060,4.6,4,lv-1),(4848,1066,3.4,3.6,lv-1)]; e=np.clip((r-17)/14,0,1); e=e*e*(3-2*e); f=np.where((r<31)&m,(lv+np.where(zz+xx*.5>SZ+SX*.5+9,-.0,0))*(1-e)+f*e,f); water=np.zeros((NZ,NX),np.int32)-999; rim=np.zeros_like(m)
for x,z,a_,b_,y in pools:
    q=np.hypot((xx-x)/a_,(zz-z)/b_)+wob; water[(q<1)]=y; rim|=(q>=1)&(q<1.42)
rim&=water<-900; ho=np.floor(f+.5); f=np.where(water>-900,water-2,np.where(rim,np.maximum(water[ndi.distance_transform_edt(water<-900,return_indices=True)[1][0],ndi.distance_transform_edt(water<-900,return_indices=True)[1][1]],lv-1)+(noise(4,93)>.35)*1.0,f)); warm=(r<24+noise(9,94)*4)&(water<-900)&~rim
# 4 정수 높이와 눈 겹(소수 자리를 눈 겹으로 → 비탈이 부드러움)
H=np.where(m,np.floor(f+(R|sled|bluff|rim|(water>-900)|pond)*.5),hg).astype(np.int32); H=np.where(R,nat+dyc,H); fr=np.clip(np.floor((f-H)*8),0,7).astype(np.int8); fr[R|sled|bluff|rim|pond|(water>-900)|warm|~m]=0
# 갇히는 구덩이·꼭대기 고르기
from scipy import sparse; from scipy.sparse.csgraph import connected_components
def free(h):
    I=np.arange(NZ*NX).reshape(NZ,NX); a_=[];b_=[]
    for A_,B_,ha,hb in((I[:-1],I[1:],h[:-1],h[1:]),(I[:,:-1],I[:,1:],h[:,:-1],h[:,1:])):
        d=(hb-ha).ravel(); A_=A_.ravel(); B_=B_.ravel()
        for p,q,e in((A_,B_,d),(B_,A_,-d)): k=(e<=1)&(e>=-3); a_.append(p[k]); b_.append(q[k])
    a_=np.concatenate(a_); b_=np.concatenate(b_); n,l=connected_components(sparse.csr_matrix((np.ones(len(a_),np.int8),(a_,b_)),(NZ*NX,)*2),connection='strong'); l=l.reshape(NZ,NX); return l==l[850,4040-X0]
for it in range(6):
    bad=m&~free(H)&~R&(water<-900); lb,k=ndi.label(bad); c=0
    for i,s in enumerate(ndi.find_objects(lb)):
        s=tuple(slice(max(u.start-1,0),u.stop+1) for u in s); q=lb[s]==i+1
        if q.sum()<4: continue
        rg_=ndi.binary_dilation(q)&~q; y=H[s]; lo_,hi_=y[rg_].min(),y[rg_].max(); c+=1
        if y[q].mean()<=np.median(y[rg_]): y[q]=np.maximum(y[q],np.minimum(lo_,y[q]+3)); y[q&ndi.binary_dilation(~q)]+=(it>2)
        else: y[q]=np.minimum(y[q],np.maximum(lo_+1,y[q]-2))
        fr[s][q]=0
    print('갇힌 덩이',c,end=' '); 
    if not c: break
print()
# 5 얼음 칼날: 내리고 밑은 얼음으로 땅까지 잇기 / 옛 칸은 비움
np.savez_compressed('계획_땅.npz',m=m,H=H,fr=fr,rig=rig,dyc=dyc,nat=nat,sled=sled,water=water,rim=rim,warm=warm,pond=pond,bluff=bluff,f=f.astype(np.float32),bl=bl.astype(np.int16),bk=np.array(list(bdy)),bv=np.array(list(bdy.values())),bank=bank.astype(np.float32),SL=L,lo=lo,BLm=BL,lv=lv)
print('바꿀 열',int(m.sum()),'온천 물 y',lv,'통째 열',int(R.sum()))
