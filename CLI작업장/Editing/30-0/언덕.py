"""30-0 겨울잠 설원 언덕화 설계(높이 지도만, 세계 쓰기 0). 언덕.py → 설계.npz (좌표 X0..X1, Z0..Z1, 높이는 게임 y)"""
import sys; sys.argv=['x']; exec(open('위지도.py',encoding='utf8').read().split("if __name__")[0]); import collections
X0,X1,Z0,Z1=3400,5900,0,1500; M=load('설원'); W=np.s_[Z0:Z1,X0-2048:X1-2048]; hg=M['hg'][W].astype(np.float32)-64; nm=M['names']; top=nm[M['top'][W]]; bio=M['bn'][M['bio'][W]]
zz,xx=np.mgrid[Z0:Z1,X0:X1].astype(np.float32); G=ndi.gaussian_filter
def noise(s,seed):
    r=np.random.default_rng(seed); n=ndi.zoom(r.standard_normal((int((Z1-Z0)/s)+5,int((X1-X0)/s)+5)),s,order=3)[int(s):int(s)+Z1-Z0,int(s):int(s)+X1-X0]; return (n/n.std()).astype(np.float32)
def disc(m,r): return ndi.distance_transform_edt(~m)<=r
# 1 얼음 칼날·건물이 얹힌 열은 걷고 둘레 땅으로 메운 맨땅
ice=np.isin(top,['ice','packed_ice','blue_ice']); obj=((hg-ndi.median_filter(hg[::3,::3],15).repeat(3,0).repeat(3,1)[:Z1,:X1-X0]>5)&ice)|(M['art'][W]>0); obj=ndi.binary_dilation(obj,iterations=4)
i=ndi.distance_transform_edt(obj,return_distances=False,return_indices=True); nat=hg[i[0],i[1]]; nat=np.where(obj,G(nat,4),nat)
# 2 산 범위: 매끈한 높이가 y40 넘는 눈 덩이. 교회 언덕·고원·사당 12호는 빼 둠
sm=G(nat,7); m=sm>36; m[(zz>1290)]=0; m|=(sm>24+noise(60,71)*2)&(xx>4800+noise(50,70)*14)&(xx<5480)&(zz>1040)&(zz<1285+noise(40,72)*12); ex=((xx-4400)/185)**2+((zz-585)/145)**2<1; m&=~ex; lab,n=ndi.label(m); sz=np.bincount(lab.ravel()); m=np.isin(lab,[k for k in range(1,n+1) if sz[k]>12000]); m=ndi.binary_fill_holes(m)
road=np.isin(top,['dirt_path','coarse_dirt','stone_bricks','polished_andesite'])&(M['art'][W]==0)&(zz>740); road=ndi.binary_dilation(ndi.binary_opening(np.isin(top,['dirt_path'])|road,iterations=1),iterations=10)&~m
keep=ndi.binary_dilation(ex,iterations=6)|ndi.binary_dilation(sm<8,iterations=14)&(xx>3860)&(xx<4080)|ndi.binary_dilation(sm<3,iterations=8)|road; keep|=(np.hypot(xx-4135,zz-545)<50)|(np.hypot(xx-5311,zz-736)<60)|(zz>1275+noise(45,80)*12)|ndi.binary_dilation((G(hg,3)>120)&(zz>1290),iterations=25)
foot=(np.hypot(*np.gradient(G(nat,9)))>.22)&(sm>20); foot=ndi.binary_dilation(ndi.binary_propagation(m,mask=m|(foot&~keep)),iterations=26)&~keep; dd=ndi.distance_transform_edt(~m); m|=foot&(dd<95); m=G(m.astype(np.float32),6)>.5; m=ndi.binary_fill_holes(m)&~(keep&(sm<30)); lab,n=ndi.label(m); sz=np.bincount(lab.ravel()); m=np.isin(lab,[k for k in range(1,n+1) if sz[k]>12000]); hl,n=ndi.label(~m); sz=np.bincount(hl.ravel()); m|=np.isin(hl,[k for k in range(1,n+1) if sz[k]<9000])
SH=np.zeros_like(m)
for a,b,c,d in((3546,3600,684,745),(5272,5351,693,779),(4105,4166,516,575),(3565,3620,1313,1374),(5576,5660,1196,1281)): SH[c-4-Z0:d+5-Z0,a-4-X0:b+5-X0]=1
m&=~SH
print('산 범위 칸',int(m.sum()),'안 최고',int(nat[m].max()),'평균',round(float(nat[m].mean())))
# 3 바탕: 둘레 높이를 안쪽으로 이음(라플라스), 1/4 축척
q=4; mk=m[::q,::q]; b=np.where(mk,30,sm[::q,::q]).astype(np.float32)
for s in(64,32,16,8,4,2,1): 
    for _ in range(60): f=G(b,s); b=np.where(mk,f,sm[::q,::q])
base=ndi.zoom(b,q,order=1)[:Z1,:X1-X0]; coast=ndi.distance_transform_edt(sm>-14); fl=np.clip((coast-40)/170,0,1); fl=fl*fl*(3-2*fl); base=np.clip(base,None,34); base=G(np.maximum(base,31*fl),14)
# 4 언덕들 (x, z, 반지름 x·z, 기울기°, 꼭대기 y)
H=[(3752,378,215,165,-15,74),(3575,330,95,150,10,58),(3630,560,150,105,35,57),(3890,285,120,95,-20,57),(3985,205,120,75,0,48),
   (4095,255,105,105,20,61),(4290,265,135,105,-10,66),(4460,330,120,85,15,54),(4625,275,140,95,-25,58),(4700,400,110,90,30,50),
   (4760,520,95,125,10,62),(4835,735,125,105,-30,70),(4965,630,100,80,40,46),(4850,945,150,110,25,73),(4745,1125,80,125,-12,63),
   (5070,1035,150,85,-15,64),(5245,1070,130,80,10,54),(5100,880,120,80,30,47),(5390,1010,120,75,-20,42),(4990,1165,110,65,0,45),(5180,1210,120,60,15,43),(5350,1150,95,60,-20,38)]
wx,wz=xx+noise(110,1)*20+noise(38,2)*5,zz+noise(110,3)*20+noise(38,4)*5; acc=np.zeros_like(xx)
for x,z,rx,rz,a,t in H:
    t=31+(t-31)*.82; rx*=1.22; rz*=1.22
    a=np.radians(a); u=(wx-x)*np.cos(a)+(wz-z)*np.sin(a); v=-(wx-x)*np.sin(a)+(wz-z)*np.cos(a); r=np.hypot(u/rx,v/rz); bump=np.where(r<1,.5+.5*np.cos(np.pi*np.clip(r,0,1)),0)**.9
    hh=np.maximum(t-base,0)*bump; k=7.; acc=np.log(np.exp(acc/k)+np.exp(hh/k)-1)*k   # 겹치는 언덕을 부드럽게 합침
rx_=ndi.gaussian_filter(np.random.default_rng(9).standard_normal((1700,2900)).astype(np.float32),(3,10)); rx_/=rx_.std(); a_=np.radians(24); U,V_=(xx-X0)+noise(90,8)*14,(zz-Z0)+noise(90,18)*14; rx_=ndi.map_coordinates(rx_,[(-U*np.sin(a_)+V_*np.cos(a_))%1699,(U*np.cos(a_)+V_*np.sin(a_))%2899],order=1)   # 바람결(동서로 길쭉한 눈결)
new=base+noise(170,7)*4+acc+noise(60,5)*2.2*(1-np.exp(-acc/12))+noise(26,6)*1.0+rx_*.45
# 5 바위 턱: 언덕 한쪽만 짧게 드러난 벼랑 (x, z, 방향°, 길이, 높이)
BL=[(3868,452,60,70,11),(3560,470,200,55,9),(4180,318,75,60,10),(4390,215,-60,55,9),(4742,640,170,60,7),(4925,820,-20,75,12),(4700,1010,185,70,7),(5010,985,-80,60,9),(5170,1130,95,65,9),(4640,350,100,50,8)]
bluff=np.zeros_like(m)
for x,z,a,L_,h in BL:
    a=np.radians(a); d=(wx-x)*np.cos(a)+(wz-z)*np.sin(a)+noise(16,int(x))*4.2+noise(7,int(x)+1)*1.6; s=-(wx-x)*np.sin(a)+(wz-z)*np.cos(a); e=np.clip(1-(np.abs(s)/L_)**2,0,1); bk=np.clip(1+d/60,0,1)**2*(3-2*np.clip(1+d/60,0,1))
    sg=np.clip(noise(13,int(z))*.95+.35,0,1.35); e=e*sg; up=h*np.clip(e,0,1.35)*np.where(d<0,bk,np.clip(1-d/2.5,0,1)); tal=np.where((d>=1)&(d<11),np.clip(1-d/11,0,1)*h*.42*np.clip(e+noise(5,int(z)+2)*.35,0,1.2)*(e>.12),0); new+=np.maximum(up,tal); bluff|=((d>-1.5)&(d<4)&(e*h>3))|((d>=4)&(tal>1.2)&(noise(4,int(z)+3)>.2))
# 바람받이 바위: 북서쪽을 보는 비탈에 얼룩으로 드러남 + 바위 무더기
gz,gx=np.gradient(G(new,5)); face=(gx*.8+gz*.6); outc=(face>.20)&(noise(34,31)+noise(13,32)*.6>1.25)&(acc>8); new+=np.where(outc,1+np.clip(noise(7,33),0,2),0); rg=np.random.default_rng(12); crag=np.zeros_like(m)
for _ in range(150):
    j=rg.integers(0,int((acc>6).sum())) if _==0 else rg.integers(0,len(CJ))
    if _==0: CJ=np.argwhere((acc>5)&(acc<40)&(noise(90,40)>.2)); j=j%len(CJ)
    z,x=CJ[j]; hr=rg.uniform(2.5,7); a,b=rg.uniform(.7,1.4),rg.uniform(.7,1.4); z0,z1,x0,x1=max(z-12,0),z+13,max(x-12,0),x+13; Z,X=np.mgrid[z0:z1,x0:x1][:, :new[z0:z1,x0:x1].shape[0], :new[z0:z1,x0:x1].shape[1]]; r=np.hypot((X-x)/a,(Z-z)/b)/hr+noise(6,50)[z0:z1,x0:x1]*.13; c=np.clip(1-r,0,1)**.6*hr*rg.uniform(.6,1.2); k_=c>.5; new[z0:z1,x0:x1]+=np.where(k_,c,0); crag[z0:z1,x0:x1]|=k_
bluff|=outc|crag
# 6 얼어붙은 웅덩이: 언덕 사이 오목한 곳
PO=[(4965,745,38,24),(4195,425,34,20),(3700,505,30,18),(5155,960,30,18)]; pond=np.zeros_like(m)
for x,z,rx,rz in PO:
    r=np.hypot((wx-x)/rx,(wz-z)/rz)+noise(22,int(z))*.08; lv=float(np.percentile(new[r<1.5],12)); t=np.clip((r-1)/1.6,0,1); t=t*t*(3-2*t); new=np.where((r<1),lv,new); new=np.where((r>=1)&(r<2.6),lv+(np.maximum(new,lv+.6)-lv)*t+(r>1)*.0,new); pond|=r<1
# 7 산장 터(가운데 y74)·사당 11호는 평평하게/그대로
e=np.clip(1-np.hypot(np.maximum(np.abs(xx-3752)-50,0),np.maximum(np.abs(zz-372)-50,0))/62,0,1); e=e*e*(3-2*e); hut=e; new=new*(1-e)+np.clip(G(nat,7)-90,34,68)*e
r=np.hypot(np.maximum(np.abs(xx-3573)-31,0),np.maximum(np.abs(zz-714.5)-35,0)); e=np.clip(1-(r-3)/90,0,1); e=e*e*(3-2*e); new=new*(1-e)+nat*e
# 8 낮추기만 하고, 산 범위 테두리는 45칸에 걸쳐 원래 땅과 이음
di,ix=ndi.distance_transform_edt(m,return_indices=True); eg=G(nat[ix[0],ix[1]],4); t=np.clip(di/45,0,1); t=t*t*(3-2*t); new=np.where(m,np.where(r<26,nat,np.minimum(nat,np.maximum(eg,26)+3))*(1-t)+np.minimum(new,nat+6)*t,nat); new=np.where(m,np.maximum(new,0),nat); new=np.where(m,G(new,.8)*(~bluff)+new*bluff,nat); newf=new.copy(); new=np.where(m,np.round(new),nat)
tz=[]; dens=(noise(75,60)>.35)&(acc<26)&m&~pond&~bluff&(hut<.05)&(np.hypot(*np.gradient(G(new,3)))<.45)&(di>12)&~ndi.binary_dilation(obj,iterations=5); C_=np.argwhere(dens); occ=np.zeros_like(m); rg=np.random.default_rng(5)
for j in rg.permutation(len(C_)):
    z,x=C_[j]
    if occ[z,x]: continue
    r=int(3+rg.exponential(6)); occ[max(z-r,0):z+r+1,max(x-r,0):x+r+1]=1; tz.append((z+Z0,x+X0,int(rg.integers(8,20))))
    if len(tz)>=1300: break
np.save('나무자리.npy',np.array([(x,z,t) for z,x,t in tz])); print('가문비',len(tz))
np.savez_compressed('설계.npz',newf=newf.astype(np.float32),nat=nat.astype(np.int16),new=new.astype(np.int16),m=m,obj=obj,bluff=bluff&m,pond=pond&m,hg=hg.astype(np.int16))
def st(h,n):
    g=np.hypot(*np.gradient(G(h,3))); s=m; print(n,'최고',int(h[s].max()),'평균',round(float(h[s].mean()),1),'| 기울기 1:2 넘음 %.1f%% 1:1 넘음 %.1f%%'%((g[s]>.5).mean()*100,(g[s]>1).mean()*100),'| 두 칸 넘는 턱 %.1f%%'%((np.maximum(abs(np.diff(h,axis=0,append=h[-1:])),abs(np.diff(h,axis=1,append=h[:,-1:])))[s]>1).mean()*100))
st(nat,'전'); st(new,'후'); print('깎는 칸',f'{int(np.maximum(nat-new,0).sum()):,}','돋우는 칸',f'{int(np.maximum(new-nat,0).sum()):,}')
