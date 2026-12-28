"""33-0 용암의 신전: 곰 얼굴 정면과 성소의 곰 상을 모두 걷고, 현무암 주상절리 정면(불꽃 창)과 '화산의 심장'으로 바꿈. → 합_신전새얼굴.npz"""
from 도구 import *; import random; R=random.Random(41); rg=np.random.default_rng(41); b_=(796,906,1045,1146,16,86); A=rdw(*b_); O=(b_[0],b_[4],b_[2]); B=Bd(A,O); V=B.V; b=B.id; X0,Y0,Z0=O; CZ=1095; FY=30
BR=lambda: R.choice(['polished_blackstone_bricks']*5+['cracked_polished_blackstone_bricks']*2+['blackstone','deepslate_tiles'])
def S(x,y,v,n,**p): B.s(x,y,CZ+v,n,**p)
def G(x,y,v): return V[y-Y0,CZ+v-Z0,x-X0]
def el(xx,yy,vv,cx,cy,cv,rx,ry,rv): return ((xx-cx)/rx)**2+((yy-cy)/ry)**2+((vv-cv)/rv)**2
# 1) 곰 얼굴 걷기: 32-0에서 얼굴을 만든 같은 식의 범위
yy,vv,xx=np.mgrid[FY+1:66,-19:20,866:890].astype(np.float32); e=lambda *a: el(xx,yy,vv,*a)<1.02
face=e(871,45.5,0,6.6,12.5,13.5)|e(873,40,8,5,7,6)|e(873,40,-8,5,7,6)|e(871.5,57,10,2.6,5,5)|e(871.5,57,-10,2.6,5,5)|e(876.5,41.5,0,6.6,5.2,7.2)|e(876.2,51.2,5.8,2.4,1.9,4.2)|e(876.2,51.2,-5.8,2.4,1.9,4.2)|e(875,31.5,0,7,2.8,8.5)|((np.abs(vv)<=6)&(yy<=40)&(xx>=874)&(xx<=886))
top0=lambda a: 52-max(0,a-11)+(4 if a<9 else 0); cnt=0
def gone(x,y,v):
    n=nx(G(x,y,v)); return n in('tuff','tuff_bricks','polished_tuff','smooth_basalt','deepslate_tiles','red_nether_bricks','bone_block','quartz_slab','polished_blackstone','black_concrete','orange_stained_glass','shroomlight','nether_bricks','chiseled_tuff')
for y_,v_,x_ in np.argwhere(face):
    x,y,v=x_+866,y_+FY+1,v_-19
    if 14<=abs(v)<=16 and x>=872 and y<=51: continue      # 양옆 용암 폭포 홈통은 그대로
    if x>=874 or y>top0(abs(v)):
        if G(x,y,v)!=AIR and (gone(x,y,v) or x>=875): S(x,y,v,'air'); cnt+=1
print('걷은 얼굴 칸',cnt)
roof=lambda v:49+int((17-abs(v))*.55)
bk=0
for x in range(860,874):
    for v in range(-18,19):
        for y in range(FY+1,66):
            if nx(G(x,y,v)) in('tuff','tuff_bricks','polished_tuff','deepslate_tiles','red_nether_bricks','chiseled_tuff') and (y>roof(v)+1 or nx(G(x,y,v)) not in('deepslate_tiles',)) :
                if abs(v)==18 and y<=57: continue
                S(x,y,v,'air' if y>roof(v) and x<870 else BR()); bk+=1
print('뒤통수 칸',bk)
# 2) 벽 되메움과 계단꼴 박공(가운데가 높음)
top=lambda a: 64-int(a*.9) if a<=12 else 51-(a-12)//2
for x in range(869,874):
    for v in range(-13,14):
        a=abs(v)
        for y in range(FY+1,top(a)-(0 if x>870 else 2)):
            if x==869 and y<50: continue
            if G(x,y,v)==AIR or gone(x,y,v): S(x,y,v,BR())
# 3) 주상절리: 폭 1~2칸 기둥이 앞으로 1~4칸, 가운데로 갈수록 높음. 문 위는 매달린 기둥
AW=4.6; arch=lambda v: FY+12-int(max(0,abs(v)-1)**1.55*.62)         # 뾰족한 아치 윗선
j=rg.integers(-2,3,60); dj=rg.random(60)
for v in range(-13,14):
    a=abs(v); 
    if a==13: h=52+int(j[v+20])//2
    else: h=int(66.5-a*1.05+j[v+20]*.9)
    d=1+int(round((1-a/14)*2.1+dj[v+20]*1.2))
    if a==0: h+=3
    for q in range(d):
        x=874+q; hh=h-q*(3+int(dj[(v*7+q)%60]*3)); lo=FY+1 if a>5 else arch(v)+2+(q*1)+int(dj[(v+31)%60]*2)
        for y in range(lo,hh+1): S(x,y,v,'polished_basalt' if (v+q)%3 else 'basalt',axis='y')
        S(x,hh+1,v,'smooth_basalt'); 
        if dj[(v*3+q*5)%60]>.62: S(x,hh+2,v,'polished_blackstone_slab' if q else 'blackstone_slab')
# 4) 문: 세 겹으로 물러나는 뾰족 아치
for k,(x,w_) in enumerate(((877,1.9),(876,1.2),(875,.6),(874,0))):
    for v in range(-9,10):
        for y in range(FY+1,FY+17):
            in_=lambda g: abs(v)<=AW+g-max(0,(y-(FY+6+g*.6)))**1.45*.24
            if in_(w_): S(x,y,v,'air')
            elif in_(w_+1.15) : S(x,y,v,'gilded_blackstone' if (y+k)%6==0 and k in(0,2) else 'polished_blackstone' if k%2 else 'chiseled_polished_blackstone' if y==FY+1 else 'polished_blackstone_bricks')
for x in range(866,875):
    for v in range(-5,6):
        for y in range(FY+1,FY+14):
            if abs(v)<=AW-max(0,(y-(FY+6)))**1.45*.24: S(x,y,v,'air')
for x in range(868,882):       # 혀 자리였던 붉은 바닥
    for v in range(-4,5):
        if nx(G(x,FY,v)) in('red_nether_bricks','nether_bricks'): S(x,FY,v,'polished_deepslate' if (x+v)%2 else 'polished_blackstone_bricks')
# 문 양옆 받침돌(이빨 자리)
for sg in(-1,1):
    for x in range(878,881): S(x,FY+1,sg*7,'polished_blackstone_brick_slab' if x!=879 else 'polished_blackstone_wall')
    S(879,FY+2,sg*7,'lantern')
# 5) 불꽃 창: 문 위 좁고 긴 불꽃꼴
FLM={}
for y in range(FY+17,FY+29):
    t=(y-(FY+17))/11; w_=2.4*np.sin(np.pi*min(1,(t+.12)**.62)); c=.9*np.sin(t*5.2)*t
    for v in range(-4,5):
        if abs(v-c)<=w_: FLM[(y,v)]='yellow_stained_glass' if abs(v-c)<w_-1.3 and t<.55 else 'orange_stained_glass' if t<.78 else 'red_stained_glass'
for (y,v),g in FLM.items():
    for x in range(874,880): S(x,y,v,'air') if x>875 else None
    S(875,y,v,g); S(874,y,v,'shroomlight' if (y+v)%4==0 else 'orange_stained_glass'); S(873,y,v,'polished_blackstone_bricks')
for (y,v) in list(FLM):
    for a,c in((1,0),(-1,0),(0,1),(0,-1)):
        if (y+a,v+c) not in FLM: S(875,y+a,v+c,'polished_blackstone'); S(876,y+a,v+c,'polished_blackstone' if c or a<0 else 'polished_blackstone_brick_slab') 
# 6) 성소의 곰 상 걷기
cx,cr=824,11; yy,vv,xx=np.mgrid[FY+1:FY+19,-9:10,809:824].astype(np.float32); e=lambda *a: el(xx,yy,vv,*a)<1.02
bear=e(814.5,FY+5,0,3.6,5.8,4.6)|e(815,FY+12,0,3.3,3.2,3.6)|e(814.6,FY+15,2.7,1.3,1.5,1.5)|e(814.6,FY+15,-2.7,1.3,1.5,1.5)|e(818,FY+11.2,0,1.9,1.5,1.7)|e(816.5,FY+5,4.4,3,2,1.5)|e(816.5,FY+5,-4.4,3,2,1.5)|e(817.5,FY+1.6,3.4,3.2,1.8,1.9)|e(817.5,FY+1.6,-3.4,3.2,1.8,1.9); g_=0
for y_,v_,x_ in np.argwhere(bear):
    x,y,v=x_+809,y_+FY+1,v_-9
    if nx(G(x,y,v)) in('tuff','tuff_bricks','polished_tuff','shroomlight','black_concrete'): S(x,y,v,'air' if np.hypot(x-cx,v)<=cr+.4 else BR()); g_+=1
print('걷은 곰 상 칸',g_)
# 7) 화산의 심장: 굽은 현무암 가시 여섯이 갈라진 용암 돌을 붙듦
hx,hv,hy=816,0,FY+8
for x in range(hx-5,hx+6):
    for v in range(-5,6):
        d=np.hypot(x-hx,v)
        if d<=4.6 and np.hypot(x-cx,v)<=cr: S(x,FY,v,BR()); S(x,FY+1,v,'polished_blackstone_bricks' if d<=3.4 else 'polished_blackstone_brick_slab')
        if d<=2.2: S(x,FY+2,v,'polished_blackstone')
for y in range(FY+3,hy+5):
    for x in range(hx-4,hx+5):
        for v in range(-4,5):
            d=np.sqrt((x-hx)**2+(v)**2+((y-hy)/1.25)**2); 
            if d<=3.05+rg.random()*.35:
                cr_=np.sin(x*1.7+y*.9)+np.sin(v*1.9-y*1.1)+np.sin(x*.8+v*1.3); S(x,y,v,'shroomlight' if cr_>1.55 else 'magma_block' if cr_>.35 else 'blackstone' if cr_>-.8 else 'smooth_basalt')
for k,dg in enumerate((58,112,163,204,251,302)):
    th=np.radians(dg); H_=(11,14,17,15,12,10)[k]; p0=None
    for t in np.linspace(0,1,60):
        r_=3.2+2.3*np.sin(np.pi*min(1,t*1.05))**.8-3.4*max(0,t-.62)*1.6; x,v,y=hx+r_*np.cos(th),r_*np.sin(th),FY+2+t*H_
        for a in((0,0),) if t>.3 else ((0,0),(1,0),(0,1)):
            X_,V_,Y_=int(round(x+a[0]*.7)),int(round(v+a[1]*.7)),int(round(y))
            if np.hypot(X_-cx,V_)<=cr+.4 and nx(G(X_,Y_,V_)) not in('shroomlight','magma_block'): S(X_,Y_,V_,'polished_basalt' if t<.75 else 'basalt',axis='y')
# 심장 아래 받침 기둥
for y in range(FY+3,hy-2): [S(hx+a,y,c,'polished_basalt') for a,c in((0,0),(1,0),(-1,0),(0,1),(0,-1))]
for (x,y,v) in((882,FY+1,-3),(882,FY+1,3)): pass
for sg in(-1,1):
    for x in(870,): S(x,FY+11,sg*3,'lantern',hanging='true') if G(x,FY+12,sg*3)!=AIR and G(x,FY+11,sg*3)==AIR else None
for sg in(-1,1): S(hx+4,FY+1,sg*5,'polished_blackstone'); S(hx+4,FY+2,sg*5,'lantern')
# 검사
C_=V.copy(); C_[names(V)=='cave_air']=AIR; ch=V!=A; print('이음',connect(V,ch),'받침',support(V,ch))
lb,k=ND.label((~TT['air'][V]),np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sm=[(int(i),int(sz[i])) for i in range(1,k+1) if sz[i]<400 and (ch&(lb==i)).any()]; print('뜬 덩이',sm[:8])
for i,_ in sm: V[lb==i]=AIR
nm=names(V); P=[(int(c+X0),int(y+Y0),int(z+Z0)) for y,z,c in np.argwhere(np.isin(nm,['bone_block','tuff','tuff_bricks','polished_tuff','black_concrete'])&(np.arange(b_[0],b_[1])[None,None]>809)&(np.arange(b_[0],b_[1])[None,None]<886)&(np.abs(np.arange(b_[2],b_[3])-CZ)<18)[None,:,None]&(np.arange(b_[4],b_[5])>30)[:,None,None])]; print('남은 응회암·뼈 칸(정면·성소)',len(P),P[:6])
D,_=walk(C_,(26-Y0,1095-Z0,890-X0)); f=lambda x,y,v: int(D[y-Y0-1:y-Y0+2,CZ+v-Z0,x-X0].max()); print('걷기: 문',f(872,31,0),'홀',f(862,31,0),'성소',f(830,31,0),'심장 옆',f(822,31,6)); L=light(C_); w=(D>=0); print('어두운 칸',int((w&(L==0)).sum()),[(int(c+X0),int(y+Y0),int(z+Z0)) for y,z,c in np.argwhere(w&(L==0))[::7]][:12]); CA=A.copy(); CA[names(A)=='cave_air']=AIR; print('전 어두운 칸',int(((walk(CA,(26-Y0,1095-Z0,890-X0))[0]>=0)&(light(CA)==0)).sum()))
lst('합_신전새얼굴',A,V,O)
import 그림도구; 그림도구.CAVE=True
eyes(V,O,[('정면',(904,32,1099),(875,45,1095),82),('계단 앞',(889,31,1090),(873,44,1096),88),('홀에서',(868,33,1095),(818,39,1095),75),('성소',(829,34.5,1092),(816,38,1095),88),('지붕 뒤',(845,66,1112),(872,56,1095),75),('성소 옆',(822,32.6,1086),(816,39,1095),90)],'_신전새.png'); eyes(A,O,[('전 · 정면',(904,32,1099),(875,45,1095),82),('전 · 성소',(832,33,1100),(816,38,1095),85)],'_신전옛.png')
