"""32-0 용암의 신전: 대장간굴 서쪽 벽 → 내리막 굴 → 전망턱 → 용암 못 다리 → 신전. 정본 쓰기 0, 판 npz만"""
from 도구 import *; t0=time.time()
X0,X1,Z0,Z1,Y0,Y1=796,1000,1024,1166,-12,100; O=(X0,Y0,Z0); A=rdw(X0,X1,Z0,Z1,Y0,Y1); B=Bd(A,O); V=B.V; b=B.id; H,ZZ,XX=V.shape; r=np.random.default_rng(320); R=random.Random(320) if 'random' in globals() else __import__('random').Random(320)
yy,zz,xx=np.ogrid[0:H,0:ZZ,0:XX]; yy=yy+Y0; zz=zz+Z0; xx=xx+X0; zg,xg=np.mgrid[Z0:Z1,X0:X1]
def ns(s,sh=V.shape): n=ND.gaussian_filter(r.standard_normal(sh).astype(np.float32),s,mode='wrap'); return n/n.std()
n9,n4=ns(8),ns(3); p12,p5,p2=ns(11,(ZZ,XX)),ns(5,(ZZ,XX)),ns(2,(ZZ,XX)); CX,CZ=882,1095; LAVA=12; FL=25
# 1) 큰 굴
D=np.sqrt(((xx-CX)/66)**2+((zz-CZ)/52)**2+((yy-18)/np.where(yy>18,55,30))**2); D=np.minimum(D,np.sqrt(((xx-924)/23)**2+((zz-1133)/17)**2+((yy-47)/14)**2)); 
a_,b_=np.array([922.,46,1127]),np.array([888.,40,1103]); ab=b_-a_; tt=np.clip(((xx-a_[0])*ab[0]+(yy-a_[1])*ab[1]+(zz-a_[2])*ab[2])/(ab@ab),0,1); D=np.minimum(D,np.sqrt((xx-a_[0]-tt*ab[0])**2+((yy-a_[1]-tt*ab[1])*1.05)**2+(zz-a_[2]-tt*ab[2])**2)/(11+tt*8))      # 전망턱에서 신전이 보이게 트인 자리
D=D+.13*n9+.05*n4; ed=np.minimum(np.minimum(xx-X0-8,969-xx),np.minimum(zz-Z0-8,Z1-9-zz)); D=D+np.clip((8-ed)/8,0,1)
# 바닥: 용암 못, 동쪽 물가, 신전 바위섬
F=4+p12*2+p5; east=np.clip((xg-921-p12*4-p5*2)/5,0,1); F=F*(1-east)+(23+p5*.9)*east
dx=np.maximum(np.maximum(806-xg,xg-(893+p5*1.4)),0); dz=np.maximum(np.abs(zg-CZ)-(28+p5*1.6+p12*1.4),0); isl=np.hypot(dx,dz); q=np.clip(1-isl/4.5,0,1)**.7; F=np.maximum(F,q*FL+(1-q)*F); F=np.rint(F).astype(int); F[isl==0]=FL
D=D+np.clip((yy-66)/16,0,2)**1.5*.5; CAVE=(D<1)&(yy>F[None]); 
# 못 둘레 발치 바위(주상절리)
sd=r.random((1100,2))*[ZZ,XX]; from scipy.spatial import cKDTree; _,cel=cKDTree(sd).query(np.stack([zg-Z0,xg-X0],-1).reshape(-1,2)); cel=cel.reshape(ZZ,XX); ch=r.random(1100)
JJ=[(846,1053,9,17),(873,1050,8,12),(842,1138,10,18),(868,1141,8,11),(905,1062,8,13),(938,1066,8,9),(915,1080,4,6),(908,1108,4,5),(836,1062,8,24),(832,1130,8,26)]
HJ=np.zeros((ZZ,XX),int)
for x,z,rr,h in JJ: dd=np.hypot(sd[cel][...,1]+X0-x,sd[cel][...,0]+Z0-z); HJ=np.maximum(HJ,np.rint(np.clip(1-dd/rr,0,1)**.7*h*(.5+.7*ch[cel])).astype(int))
HJ[(isl<7)|(np.abs(zg-CZ)<8)]=0
V[CAVE]=AIR; J=CAVE&(yy<=LAVA+HJ[None])&(HJ>0)[None]; V[J]=b('basalt'); lake=CAVE&(yy<=LAVA)&~J; V[lake]=b('lava')
# 굴 껍질 재질
op=(V==AIR)|(V==b('lava')); sh=ND.binary_dilation(op,iterations=3)&~op; ok=np.isin(names(V),['stone','smooth_basalt','basalt','blackstone','tuff','andesite','deepslate','dripstone_block']); m=n9*.7+n4*.6; pal=np.select([m>1.1,m>.35,m>-.35,m>-1.1],[b('tuff'),b('smooth_basalt'),b('blackstone'),b('basalt')],b('deepslate')); V[sh&ok]=pal[sh&ok]
hot=sh&ok&(yy<=LAVA+2+(n4>0))&ND.binary_dilation(V==b('lava'),iterations=2)&(n4>.35); V[hot]=b('magma_block'); print('굴',int(CAVE.sum()),round(time.time()-t0,1))
def ceil(x,z,y):
    c=V[y-Y0:,z-Z0,x-X0]!=AIR; return y+int(np.argmax(c)) if c.any() else Y1
def col(x,z,y0,y1,R_,ty,wv=.6):
    for y in range(int(y0),int(y1)+1):
        s=(y-y0)/max(1,y1-y0); rr=R_(s); cx=x+wv*np.sin(y*.21+x); cz=z+wv*np.cos(y*.17+z); m=int(rr)+2; i0,j0=int(cz)-Z0,int(cx)-X0; sl=np.s_[max(0,i0-m):i0+m+1,max(0,j0-m):j0+m+1]; h=np.hypot(xg[sl]-cx,zg[sl]-cz)+n4[y-Y0][sl]*.4; k=(h<rr)&((V[y-Y0][sl]==AIR)|(V[y-Y0][sl]==b('lava'))); V[y-Y0][sl][k]=b(ty)
for x,z,q in((909,1053,3.4),(862,1048,3),(858,1143,3.2),(884,1141,2.8),(938,1072,2.3)): col(x,z,6,ceil(x,z,LAVA+14)+2,lambda s:q*(.8+2.2*abs(s-.45)**1.8*2),'smooth_basalt',1.4)
c=0
for _ in range(900):
    x,z=int(r.integers(830,945)),int(r.integers(1048,1145)); 
    if V[LAVA+20-Y0,z-Z0,x-X0]!=AIR or abs(z-CZ)<26 and x<900 or abs(z-CZ)<9: continue
    h=ceil(x,z,LAVA+20); L=int(r.integers(3,14)); col(x,z,h-L,h+2,lambda s:(.5+L*.13)*s**.8+.25,['basalt','smooth_basalt','dripstone_block'][r.integers(3)],.3); c+=1
    if c>85: break
# 2) 길: 내리막 굴 → 전망턱 → 벽 따라 내려가 다리 앞
PT=[(990,1112,63),(983,1114,63),(975,1115,62.5),(966,1118,60),(958,1124,56.5),(951,1132,52.5),(942,1138,48.5),(932,1138,45),(922,1133,43),(921,1126,41.5),(927,1119,38.5),(933,1112,35),(936,1104,31),(935,1098,27.5),(930,1095,24),(922,1095,24)]
from scipy.interpolate import PchipInterpolator, CubicSpline
q=np.array(PT,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; S=np.arange(0,s[-1],.25); LX,LZ=CubicSpline(s,q[:,:2])(S).T; LY=PchipInterpolator(s,q[:,2])(S); tr=cKDTree(np.c_[LX,LZ]); L=s[-1]; print('길이',round(L,1),'내려감',q[0,2]-q[-1,2])
dd,ii=tr.query(np.c_[xg.ravel(),zg.ravel()]); dd=dd.reshape(ZZ,XX); ii=ii.reshape(ZZ,XX); ST=S[ii]; W_=np.where(ST<18,3.1,np.where((ST>66)&(ST<84),5.2+p5*.5,2.9)); PY=np.floor(LY[ii]*2)/2
# 전망턱은 평평하게
road=dd<=W_; inn=ST<62   # 굴 속 구간
wide=dd<=W_+1.6
for i,j in np.argwhere(dd<=W_+3.2):
    y=PY[i,j]; yb=int(np.floor(y)); half=y-yb>0; e=dd[i,j]-W_[i,j]; x,z=j+X0,i+Z0; out=not inn[i,j]
    if x>=978: continue      # 대장간굴 바닥은 그대로
    if e<=0 or (e<=1.2 and out):
        # 받침: 허공이면 아래로 바위
        y1=yb-1
        while y1>Y0 and V[y1-Y0,i,j]in(AIR,b('lava')) : V[y1-Y0,i,j]=b(['basalt','blackstone','smooth_basalt'][int(cel[i,j])%3]); y1-=1
        edge=e>-1.1; n='polished_blackstone_bricks' if not edge and R.random()<.72 else ('cracked_polished_blackstone_bricks' if not edge else ['blackstone','polished_blackstone','deepslate_tiles'][R.randrange(3)])
        V[yb-1-Y0,i,j]=b('blackstone'); B.s(x,yb,z,n) if False else None
        V[yb-1-Y0,i,j]=b(n if not half else 'blackstone')
        hh=6.6-max(0,e+1.6)*1.4-(.8 if edge else 0) if inn[i,j] else 7
        for h in range(int(hh)+1):
            if V[yb+h-Y0,i,j]!=AIR and (e<=0): V[yb+h-Y0,i,j]=AIR
        if e<=0 and half: B.s(x,yb,z,'polished_blackstone_brick_slab' if not edge else 'blackstone_slab')
PATH=road&(xg<978)
print('길 그림',round(time.time()-t0,1))
# 굴 벽 재질(길 굴)
op=(V==AIR); sh2=ND.binary_dilation(op&(A!=AIR)&PATH[None],iterations=1)&~op&np.isin(V,[b('stone'),b('tuff')]); V[sh2]=pal[sh2]
def at(sv): k=int(np.searchsorted(S,sv)); return LX[k],LZ[k],LY[k],np.arctan2(LZ[min(k+4,len(S)-1)]-LZ[max(k-4,0)],LX[min(k+4,len(S)-1)]-LX[max(k-4,0)])
# 갈비 아치와 등, 용암 창
for k,sv in enumerate(np.arange(18,60,8.)):
    x,z,y,a=at(sv); nx_,nz_=-np.sin(a),np.cos(a); y=int(np.floor(y))
    for w in np.arange(-5,5.01,.33):
        X,Z=int(round(x+nx_*w)),int(round(z+nz_*w)); 
        for h in range(-1,9):
            if abs(w)>=2.9 or h>=6.1-(abs(w)/3)**3*1.2: 
                if V[y+h-Y0,Z-Z0,X-X0]==AIR or abs(w)<4.2 and h<8: 
                    if abs(w)<=2.6 and h<5: continue
                    B.s(X,y+h,Z,'polished_basalt' if abs(w)>=2.9 and h<5 else ('chiseled_polished_blackstone' if abs(w)<.4 else 'polished_blackstone_bricks'))
    B.s(int(round(x)),y+5,int(round(z)),'lantern',hanging='true')
    for sg in(-1,1):   # 유리 뒤 용암
        x2,z2,y2,a2=at(sv+4); y2=int(np.floor(y2)); 
        for w in(4,5,6):
            X,Z=int(round(x2-np.sin(a2)*w*sg)),int(round(z2+np.cos(a2)*w*sg))
        c0=[(int(round(x2-np.sin(a2)*w*sg)),int(round(z2+np.cos(a2)*w*sg))) for w in(3.4,4.4)]
        for h in(1,2,3):
            X,Z=c0[1]; 
            if (k+(sg>0))%2: B.s(X,y2+h,Z,'shroomlight')
        for h in(1,2,3):
            X,Z=c0[0]
            if (k+(sg>0))%2 and c0[0]!=c0[1]: B.s(X,y2+h,Z,'orange_stained_glass')
# 문: 대장간굴 쪽 돌문
gx=976
for z in range(1108,1122):
    for y in range(61,75):
        v=abs(z-1114.5)
        if v>7.6-(y-61)*.12: continue
        o=v<=3.4 and y<69-(v>2.4)-(v>3)*1
        for x in range(gx-1,gx+3):
            if o: 
                if y>=63: V[y-Y0,z-Z0,x-X0]=AIR
                continue
            if x==gx+2 and not(3.4<v<5.6 or y>=70): continue
            if x==gx+2 and V[y-Y0,z-Z0,x-X0]!=AIR and y<63: continue
            B.s(x,y,z,'chiseled_polished_blackstone' if (y in(69,) and v<1) else 'polished_blackstone' if 3.4<v<4.6 else 'gilded_blackstone' if y==71 and int(v)%3==0 else R.choice(['polished_blackstone_bricks','polished_blackstone_bricks','cracked_polished_blackstone_bricks','deepslate_tiles']))
for z in(1109,1120):
    y=63
    while V[y-1-Y0,z-Z0,gx+4-X0]==AIR: y-=1
    B.s(gx+4,y,z,'polished_blackstone'); B.s(gx+4,y+1,z,'polished_blackstone_wall'); B.s(gx+4,y+2,z,'polished_blackstone'); B.s(gx+4,y+3,z,'campfire')
for z in range(1111,1119):
    if V[62-Y0,z-Z0,gx+1-X0]!=AIR:
        for x in range(gx-1,gx+3): V[62-Y0,z-Z0,x-X0]=b('polished_blackstone_bricks')
# 3) 다리
for x in range(890,929):
    y=24+min(1,max(0,(912-x)/14)); yh=np.floor(y*2)/2; yb=int(np.floor(yh)); nar=903<=x<=909
    for v in range(-4,5):
        z=CZ+v
        if nar and (abs(v+.6*np.sin(x))>2.2+.6*np.sin(x*1.7)): continue
        B.s(x,yb-1,z,'polished_blackstone_bricks' if abs(v)<3 and R.random()<.8 else 'polished_blackstone' if abs(v)>=3 else 'cracked_polished_blackstone_bricks'); 
        for h in range(0,7): V[yb+h-Y0,z-Z0,x-X0]=AIR
        if yh>yb and abs(v)<4: B.s(x,yb,z,'polished_blackstone_brick_slab')
        k=(x-891)%12; th=int(round(6*(1-np.sqrt(max(0,1-((k-6)/5.6)**2)))))+1 if k not in(0,) else 30     # 아치
        for h in range(2,2+min(th,30)):
            yq=yb-h
            if yq<LAVA-9 or V[yq-Y0,z-Z0,x-X0] not in(AIR,b('lava')): break
            if nar and th<30: break
            B.s(x,yq,z,'blackstone' if R.random()<.5 else 'polished_blackstone_bricks')
        if abs(v)==4 and not nar and (x%6==0 or R.random()<.8): B.s(x,yb,z,'polished_blackstone_brick_wall')
        if abs(v)==4 and x%6==0 and not nar: B.s(x,yb,z,'polished_blackstone'); B.s(x,yb+1,z,'polished_blackstone_wall'); B.s(x,yb+2,z,'lantern',hanging='false')
# 전망턱 난간·화로
for i,j in np.argwhere((dd>W_-.1)&(dd<=W_+1.2)&(ST>63)&(ST<86)&(xg<940)):
    y=int(np.floor(PY[i,j])); 
    if V[y-1-Y0,i,j]!=AIR and V[y-Y0,i,j]==AIR and (V[y-1-Y0,i-1:i+2,j-1:j+2]==AIR).any() and R.random()<.85: B.s(j+X0,y,i+Z0,'blackstone_wall')
print('다리',round(time.time()-t0,1)); save('_신전_굴.npz',B); np.savez_compressed('_신전_길.npz',dd=dd,ST=ST,PY=PY,W=W_,A=A.astype(np.int32)[:0])
pickle=__import__('pickle'); pickle.dump(dict(S=S,LX=LX,LZ=LZ,LY=LY),open('_신전_길.pkl','wb'))
