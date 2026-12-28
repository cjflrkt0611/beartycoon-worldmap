"""32-0 늪 마법 건축물 셋: 달문(물 위)·깨진 유리 온실·기운 마법사 탑  python 늪마법.py 달문|온실|탑"""
from 도구 import *; t0=time.time(); W=sys.argv[1]; r=np.random.default_rng(dict(달문=11,온실=22,탑=33)[W]); pick=lambda l:l[int(r.integers(len(l)))]
CX,CZ,RR,TOP=dict(달문=(1592,4672,34,30),온실=(2030,4534,30,34),탑=(1472,4196,32,52))[W]; WY=-14
X0,Z0,Y0=CX-RR,CZ-RR,-34; A=rdw(X0,X0+2*RR+1,Z0,Z0+2*RR+1,Y0,TOP); O=(X0,Y0,Z0); B=Bd(A,O); V=B.V; H,Zn,Xn=V.shape; zz,xx=np.mgrid[Z0:Z0+Zn,X0:X0+Xn]; rad=np.hypot(xx-CX,zz-CZ); ang=np.arctan2(zz-CZ,xx-CX); G=hmap(V,O)
def noise(s,seed): q=ND.gaussian_filter(np.random.default_rng(seed).standard_normal(V.shape).astype(np.float32),s); return q/q.std()
N1=noise(1.6,5); N2=noise(3.2,6); nz=lambda N,x,y,z: float(N[int(np.clip(y-Y0,0,H-1)),int(np.clip(z-Z0,0,Zn-1)),int(np.clip(x-X0,0,Xn-1))])
STN=lambda x,y,z: ('mossy_cobblestone' if nz(N1,x,y,z)>1 else 'mossy_stone_bricks') if nz(N2,x,y,z)>.35 else pick(['stone_bricks','stone_bricks','cracked_stone_bricks','andesite','stone_bricks'])
N0=Nm(A)
def clear(R,y0=0,top=None):                       # 나무·풀 걷기
    m=rad<=R; q=TT['plant'][V]&m[None]; t=TT['tree'][V]; lg=t&~N0.end('_leaves'); l,n=ND.label(lg,np.ones((3,3,3))); so=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]; base=np.zeros_like(lg); base[1:]=lg[1:]&so[:-1]; own=np.zeros(n+1,bool); near=np.zeros(n+1,bool)
    near[np.unique(l[base&m[None]])]=1; near[0]=0; d,ii=ND.distance_transform_edt(l==0,return_indices=True); o=l[tuple(ii)]; q|=t&near[o]&(d<9); V[q]=AIR
def down(x,z,y,n):                                 # 밑까지 채움
    i,j=z-Z0,x-X0
    if not(0<=i<Zn and 0<=j<Xn): return
    for yy in range(y,Y0,-1):
        if yy<y and not (TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V[yy-Y0,i,j]]: break
        B.s(x,yy,z,n(x,yy,z))
def block(cx,cy,cz,s,n,squ=.8,rot=0):              # 쓰러진 돌덩이
    c,sn=math.cos(rot),math.sin(rot)
    for a in range(-6,7):
        for b in range(-6,7):
            u,v=a*c+b*sn,-a*sn+b*c
            for k in range(-5,6):
                if abs(u)<=s[0] and abs(v)<=s[2] and abs(k)<=s[1]: B.s(cx+a,cy+k,cz+b,n(cx+a,cy+k,cz+b))
import math; BE_=[]
if W=='달문':
    # 동심 원판(물 위 한 칸 아래~위), 이 빠진 가장자리, 초승달 고리, 룬, 짧은 기둥
    MOON=lambda x,y,z: pick(['calcite','calcite','diorite','polished_diorite','calcite','smooth_quartz']) if nz(N2,x,y,z)<.9 else pick(['mossy_cobblestone','diorite','calcite'])
    edge=15.5+1.6*np.sin(ang*3+.6)+1.2*np.sin(ang*7); 
    for i,j in np.argwhere(rad<=edge+3.5):
        x,z=j+X0,i+Z0; a=rad[i,j]; e=edge[i,j]; br=nz(N2,x,0,z)
        if a<=6.5: y=WY+2
        elif a<=10.5: y=WY+1
        elif a<=e: y=WY if br<1.05 else WY-1
        elif br>.2: y=WY-2
        else: continue
        down(x,z,y,lambda x,y,z:STN(x,y,z))
        if y>=WY: 
            t=(math.degrees(ang[i,j])+360)%360; ring=abs(a-8.5)<.55 or abs(a-13)<.55; sp=(t%45<4.2 and 6.5<a<13.2)
            n='dark_prismarine' if ring else 'prismarine_bricks' if sp else STN(x,y,z)
            B.s(x,y,z,n)
            for q in range(1,4): V[y+q-Y0,i,j]=AIR if not TT['fluid'][V[y+q-Y0,i,j]] or y+q>WY else V[y+q-Y0,i,j]
            if y+1<=WY: B.s(x,y+1,z,'water')
    for k in range(8):                             # 룬 등: 자수정 틀 + 빛
        t=math.radians(k*45+22.5); x,z=round(CX+8.5*math.cos(t)),round(CZ+8.5*math.sin(t)); B.s(x,WY+1,z,'pearlescent_froglight')
        x,z=round(CX+13*math.cos(t)),round(CZ+13*math.sin(t)); B.s(x,WY,z,'sea_lantern') if B.g(x,WY,z) not in('water','air') else 0
    # 층계: 앞(남)·뒤 — 한 칸씩이라 걸어 오름. 초승달
    R1,R2=11.6,8.9; ox,oy=3.1,2.6; cy=WY+2+R1-1.2; tilt=.0
    for y in range(WY+2,TOP-1):
        for x in range(CX-14,CX+15):
            for z in range(CZ-2,CZ+3):
                u,h=x-CX,y-cy; d1=math.hypot(u,h); d2=math.hypot(u-ox,h-oy); th=min(R1-d1,d2-R2)
                if th<=0: continue
                w=1.2+min(th,2.6)*.55+.25*nz(N1,x,y,z)
                if abs(z-CZ)>w: continue
                gap=math.degrees(math.atan2(h,u))      # 이 빠진 데
                if 18<gap<37: continue
                n=MOON(x,y,z)
                if abs(d2-R2-.5)<.55 and abs(z-CZ)<=1: n='amethyst_block' if (int(gap*2)%23)<9 else 'purpur_block' if (int(gap*2)%23)<12 else n
                B.s(x,y,z,n)
    for g_ in range(0,360,24):                      # 고리 안쪽 달빛
        a=math.radians(g_); x,y=CX+ox+(R2+1.5)*math.cos(a),cy+oy+(R2+1.5)*math.sin(a)
        for z in(CZ-2,CZ+2,CZ-1,CZ+1):
            if B.g(round(x),round(y),z) in('calcite','diorite','polished_diorite','smooth_quartz'): B.s(round(x),round(y),z,'pearlescent_froglight'); break
    # 부러져 떨어진 고리 조각: 원판 가장자리와 물속
    block(CX+12,WY+1,CZ-7,(2.4,1.2,1.2),MOON,rot=.6); block(CX+17,WY-1,CZ+4,(1.8,1.6,1.1),MOON,rot=1.2); block(CX-13,WY,CZ+9,(1.5,1,1),MOON,rot=2.2)
    # 짧은 기둥 여덟: 키 다르게, 등불 넷
    for k in range(8):
        t=math.radians(k*45+8); x,z=round(CX+11.6*math.cos(t)),round(CZ+11.6*math.sin(t)); h=[5,2,6,1,4,6,3,5][k]
        for a in range(2):
            for b in range(2):
                y0=WY
                for y in range(WY-1,WY+h-(a*b)*(k%2)): B.s(x+a,y,z+b,STN(x+a,y,z+b))
        if h>=4: 
            for a in range(2):
                for b in range(2): B.s(x+a,WY+h,z+b,'dark_prismarine'); 
            B.s(x,WY+h+1,z,'soul_lantern' if k%4 else 'lantern',hanging='false')
    # 제단(앞): 물그릇과 자수정
    for a in range(-1,2):
        for b in range(-1,2): B.s(CX+a,WY+3,CZ+5+b,'polished_diorite' if (a or b) else 'water_cauldron',**({} if (a or b) else dict(level=3)))
    for a in(-1,1): B.s(CX+a,WY+4,CZ+4,'amethyst_cluster',facing='up',waterlogged='false'); B.s(CX+a,WY+4,CZ+6,'candle',candles=3,lit='true',waterlogged='false')
    for k,(dx,dz) in enumerate(((-19,3),(-22,5),(-25,4),(-28,7),(3,20),(1,23),(4,26),(2,29))):   # 뭍 쪽으로 흩어진 디딤돌
        for a in range(-1,2):
            for b in range(-1,2):
                if abs(a)+abs(b)<2 or r.random()<.4: down(CX+dx+a,CZ+dz+b,WY,STN)
    for i,j in np.argwhere((rad>12)&(rad<26)):     # 수련잎
        if r.random()<.06 and nx(V[WY-Y0,i,j])=='water' and V[WY+1-Y0,i,j]==AIR: B.s(j+X0,WY+1,i+Z0,'lily_pad')
    EY=[('멀리',(CX-24,WY+9,CZ+46),(CX,WY+9,CZ),58),('뒤',(CX+16,WY+4,CZ-34),(CX,WY+10,CZ),62),('옆',(CX+22,WY+4,CZ+16),(CX,WY+8,CZ),70),('위',(CX+4,WY+40,CZ+22),(CX,WY+2,CZ),62)]
if W=='온실':
    gy=int(np.median(G[rad<14])); clear(20); R=13.; HH=13.5; print('바닥',gy)
    for i,j in np.argwhere(rad<=21):              # 터 고르기
        a=rad[i,j]; g=int(G[i,j]); t=gy if a<=15 else round(gy+(g-gy)*(a-15)/6); x,z=j+X0,i+Z0
        for y in range(min(g,t),max(g,t)+1): B.s(x,y,z,'air' if y>t else 'dirt')
        B.s(x,t,z,'grass_block',snowy='false'); [B.s(x,y,z,'air') for y in range(t+1,t+4)]
    dome=lambda a: HH*math.sqrt(max(0,1-(a/R)**2)); WALL=4
    GL=['white_stained_glass','light_gray_stained_glass','lime_stained_glass','light_blue_stained_glass']
    for i,j in np.argwhere(rad<=R+1.2):
        x,z=j+X0,i+Z0; a=rad[i,j]; t=math.degrees(ang[i,j]); dr=abs((t-90+180)%360-180)     # 문은 남쪽
        # 바닥: 고리와 살 무늬
        n='dark_prismarine' if abs(a-4.6)<.55 or abs(a-10.2)<.5 else 'mossy_stone_bricks' if (t%60<9 and a>4) else pick(['polished_andesite','andesite','moss_block','stone_bricks','polished_andesite'])
        B.s(x,gy,z,n)
        for y in range(gy-1,gy-5,-1): (TT['air']|TT['plant'])[V[y-Y0,i,j]] and B.s(x,y,z,'stone_bricks')
    for y in range(gy+1,gy+WALL+int(HH)+3):
        for i,j in np.argwhere(rad<=R+1.2):
            x,z=j+X0,i+Z0; a=rad[i,j]; t=(math.degrees(ang[i,j])+360)%360; dr=abs((t-90+180)%360-180); h=y-gy
            if h<=WALL: s=abs(a-R)<=.75
            else: q=math.hypot(a,(h-WALL)*R/HH); s=abs(q-R)<=.62
            if not s: continue
            rib=min(t%30,30-t%30)*math.pi/180*a<.75 or (h>WALL and a<1.6); belt=h in(WALL,WALL+5,WALL+10); broke=nz(N2,x,y,z)>(.4 if h>WALL+4 else .8) 
            if h<=2 and not(dr<11): B.s(x,y,z,STN(x,y,z)); continue
            if dr<11 and h<=4: continue
            if rib or belt: 
                if nz(N2,x,y,z)>1.9 and h>WALL+5: continue
                B.s(x,y,z,'oxidized_cut_copper' if nz(N1,x,y,z)>-.3 else 'weathered_cut_copper')
            elif not broke: B.s(x,y,z,GL[int(np.clip(round(nz(N2,x,y,z)+1.2),0,3))] if r.random()<.22 else 'glass')
    # 꼭대기 장식
    for h,n in((1,'oxidized_cut_copper'),(2,'oxidized_copper_grate'),(3,'lightning_rod')): 
        B.s(CX,gy+WALL+int(HH)+h,CZ,n,**(dict(facing='up',powered='false',waterlogged='false') if n=='lightning_rod' else dict(waterlogged='false') if 'grate' in n else {}))
    # 문간
    for u in(-3,3):
        for k in range(1,6): B.s(CX+u,gy+k,CZ+14,'oxidized_cut_copper'); B.s(CX+u,gy+k,CZ+15,STN(CX+u,gy+k,CZ+15)) if k<3 else 0
    for u in range(-3,4):
        k=6 if abs(u)<2 else 5; B.s(CX+u,gy+k,CZ+14,'oxidized_cut_copper'); B.s(CX+u,gy+k,CZ+13,'oxidized_cut_copper')
        for v in(15,16,17): abs(u)<3 and B.s(CX+u,gy,CZ+v,pick(['mossy_stone_bricks','andesite','gravel']))
    B.s(CX,gy+5,CZ+14,'lantern',hanging='true')
    # 가운데 뒤틀린 나무: 두 줄기가 감아 오름, 유리 밖으로
    for ph in(0,math.pi):
        for q in np.arange(0,17,.25):
            a=ph+q*.42; rr=2.0*(1-q/22)+.4*math.sin(q); x,z=CX+rr*math.cos(a),CZ+rr*math.sin(a); s=1.25*(1-q/24)
            for u in range(-2,3):
                for v in range(-2,3):
                    if math.hypot(round(x)+u-x,round(z)+v-z)<=s: B.s(round(x)+u,gy+round(q),round(z)+v,'mangrove_wood',axis='y') if nz(N1,round(x)+u,gy+round(q),round(z)+v)<1.3 else B.s(round(x)+u,gy+round(q),round(z)+v,'moss_block')
    for k in range(6):                             # 뿌리
        a=k*math.pi/3+.3
        for q in np.arange(1.5,4.6,.5): B.s(round(CX+q*math.cos(a+q*.1)),gy+(1 if q<3.4 else 0),round(CZ+q*math.sin(a+q*.1)),'mangrove_wood',axis='y')
    tips=[]
    for k in range(5):                             # 가지
        a=k*1.257+.5; h0=9+k*1.4; L_=5.5+k%2*2
        for q in np.arange(0,L_,.4): x,y,z=CX+q*math.cos(a),gy+h0+q*.45,CZ+q*math.sin(a); B.s(round(x),round(y),round(z),'mangrove_wood',axis='y')
        tips.append((x,y,z,2.9))
    tips.append((CX,gy+18.5,CZ,4.2)); tips.append((CX+3,gy+17,CZ-2,3.2)); tips.append((CX-3,gy+17.4,CZ+2,3.2))
    for x,y,z,s in tips:
        for a in range(-5,6):
            for b in range(-5,6):
                for c in range(-4,5):
                    X_,Y_,Z_=round(x)+a,round(y)+c,round(z)+b; q=math.sqrt((X_-x)**2+(Z_-z)**2+((Y_-y)*1.45)**2)
                    if q<s+.55*nz(N1,X_,Y_,Z_) and B.g(X_,Y_,Z_) in('air','glass')+tuple(GL): B.s(X_,Y_,Z_,'flowering_azalea_leaves' if nz(N2,X_,Y_,Z_)>.4 else 'azalea_leaves')
    lv=np.isin(names(V),['azalea_leaves','flowering_azalea_leaves']); un=np.zeros_like(lv); un[1:]=lv[1:]&(V[:-1]==AIR)
    for y,i,j in np.argwhere(un):
        if r.random()<.1 and rad[i,j]<R-1.5:
            n=int(r.integers(1,5)); 
            for k in range(n): 
                if V[y-1-k,i,j]!=AIR or y-2-k+Y0<gy+3: break
                B.s(j+X0,y-1-k+Y0,i+Z0,'cave_vines' if k==n-1 or V[y-2-k,i,j]!=AIR or y-3-k+Y0<gy+3 else 'cave_vines_plant',berries='true',**(dict(age=25) if k==n-1 or V[y-2-k,i,j]!=AIR or y-3-k+Y0<gy+3 else {}))
    # 화단 여섯 (살 사이), 솥과 약 책상
    PL=['red_mushroom','brown_mushroom','blue_orchid','crimson_fungus','warped_fungus','lily_of_the_valley','allium','pink_tulip','azure_bluet','fern','torchflower','closed_eyeblossom']
    for k in range(6):
        t1=math.radians(k*60+30); 
        if k in(1,): continue                    # 남쪽 길
        for i,j in np.argwhere((rad>6.2)&(rad<9.6)&(np.abs((ang-t1+math.pi)%(2*math.pi)-math.pi)<.36)):
            x,z=j+X0,i+Z0; ed=rad[i,j]<6.9 or rad[i,j]>8.9 or abs((ang[i,j]-t1+math.pi)%(2*math.pi)-math.pi)>.27
            B.s(x,gy+1,z,'mossy_stone_bricks' if ed else 'moss_block')
            if not ed: n=PL[(k*2+int(r.integers(3)))%len(PL)]; r.random()<.75 and B.s(x,gy+2,z,n)
        x,z=round(CX+7.8*math.cos(t1)),round(CZ+7.8*math.sin(t1)); B.s(x,gy+1,z,['ochre_froglight','verdant_froglight','pearlescent_froglight'][k%3]); B.s(x,gy+2,z,'air')
    for x,z,lv_ in((CX-3,CZ-11,3),(CX-1,CZ-11,2),(CX+3,CZ-11,3)): B.s(x,gy+1,z,'campfire') if lv_==2 and 0 else B.s(x,gy+1,z,'water_cauldron',level=lv_)
    B.s(CX+1,gy+1,CZ-11,'lectern',facing='south',has_book='false',powered='false'); B.s(CX+5,gy+1,CZ-10,'barrel',facing='up',open='false'); B.s(CX+5,gy+2,CZ-10,'potted_blue_orchid'); B.s(CX-5,gy+1,CZ-10,'bookshelf'); B.s(CX-5,gy+2,CZ-10,'potted_red_mushroom')
    # 깨져 떨어진 살과 덩굴, 바깥 룬 돌 다섯
    for k in range(5):
        t=math.radians(k*72+36); x,z=round(CX+17.5*math.cos(t)),round(CZ+17.5*math.sin(t)); h=[4,2,5,3,4][k]; g=int(hmap(V,O)[z-Z0,x-X0])
        for y in range(g-1,g+h+1):
            B.s(x,y,z,STN(x,y,z)); y<g+h-1 and B.s(x+1,y,z,STN(x+1,y,z))
        B.s(x,g+h-1,z,'ochre_froglight' if k%2 else 'chiseled_stone_bricks'); B.s(x,g+h+1,z,'moss_carpet')
    EY=[('멀리',(CX-34,gy+12,CZ+38),(CX,gy+9,CZ),58),('문 앞',(CX+2,gy+3,CZ+24),(CX,gy+8,CZ),75),('안',(CX+3,gy+3,CZ+11),(CX-1,gy+7,CZ-2),95),('안 뒤쪽',(CX-9,gy+3,CZ+4),(CX+3,gy+3,CZ-9),90)]
if W=='탑':
    clear(21); base=int(np.median(G[rad<8])); print('바닥',base); LEAN=math.tan(math.radians(14)); dx,dz=math.cos(.6),math.sin(.6); HT=38
    cen=lambda y:(CX+LEAN*(y-base)*dx-1.5*dx,CZ+LEAN*(y-base)*dz-1.5*dz); Ro=lambda h:8.6-.035*h+(1.1 if h<2 else 0)+(1.0 if 27<=h<30 else 0); BR=lambda x,y,z: STN(x,y,z)
    crown=lambda t: 32+5*math.sin(t+2.4)+2*math.sin(3*t)    # 부러진 높이(각도마다)
    for y in range(base-7,base+HT+8):
        h=y-base; cx,cz=cen(y); ro=Ro(max(h,0)); ri=6.9-.035*max(h,0)
        for z in range(int(cz-11),int(cz+12)):
            for x in range(int(cx-11),int(cx+12)):
                a=math.hypot(x-cx,z-cz); t=math.atan2(z-cz,x-cx)
                if a>ro or not(0<=x-X0<Xn and 0<=z-Z0<Zn): continue
                if h>crown(t)+.9*nz(N1,x,y,z): continue
                if h<=0: B.s(x,y,z,BR(x,y,z) if a>ri or h<0 else pick(['polished_andesite','stone_bricks','andesite'])); continue
                if a>ri:
                    band=h%9==0; B.s(x,y,z,'dark_prismarine' if band else 'chiseled_stone_bricks' if h in(27,28) and int(math.degrees(t)+360)%30<7 else BR(x,y,z))
                else: B.s(x,y,z,'air')
    G=np.where(rad<30,hmap(V,O),0)
    FL=[13,26]                                      # 방 바닥(안쪽 원), 벽 따라 도는 층계
    for F_ in FL:
        y=base+F_; cx,cz=cen(y)
        for z in range(int(cz-8),int(cz+9)):
            for x in range(int(cx-8),int(cx+9)):
                if math.hypot(x-cx,z-cz)<=4.6: B.s(x,y,z,'dark_oak_planks' if (x+z)%5 else 'polished_andesite')
    a0=3.05; nst=27; t=a0; LAST=None
    for k in range(1,nst+1):                        # 층계: 한 칸 오를 때 0.42rad
        y=base+k; cx,cz=cen(y); t=a0+k*.40
        for z in range(int(cz-8),int(cz+9)):
            for x in range(int(cx-8),int(cx+9)):
                a=math.hypot(x-cx,z-cz); d=(math.atan2(z-cz,x-cx)-t+math.pi)%(2*math.pi)-math.pi
                if 3.9<a<=6.95-.035*k+.3 and -.42<=d<=.32 and B.g(x,y,z) in('air','dark_oak_planks','polished_andesite'): B.s(x,y,z,'spruce_planks' if k%3 else 'stripped_dark_oak_wood',**({} if k%3 else dict(axis='y')))
                if 3.9<a<=6.45-.035*k and -.5<=d<=.4:
                    for q in(1,2,3,4): B.g(x,y+q,z)!='air' and B.s(x,y+q,z,'air')
        for lv in FL+[27]:                            # 방으로 들어서는 턱
            if k==lv or (lv==27 and k==nst):
                for q in np.arange(3.6,6.6,.4):
                    for d in(-.12,0,.12,.25): B.s(round(cx+q*math.cos(t+d)),y,round(cz+q*math.sin(t+d)),'dark_oak_planks')
        if k%3==1:                                     # 벽에 박은 빛
            for d in(-.2,.2,0):
                q=6.2
                while q<9 and B.g(round(cx+q*math.cos(t+d)),y+2,round(cz+q*math.sin(t+d)))=='air': q+=.25
                x,z=round(cx+q*math.cos(t+d)),round(cz+q*math.sin(t+d))
                if q<8 and B.g(x,y+2,z) in('stone_bricks','mossy_stone_bricks','andesite','cracked_stone_bricks','mossy_cobblestone'): B.s(x,y+2,z,'pearlescent_froglight'); break
        if k%6==2:                                     # 벽 등
            x,z=round(cx+(6.4-.035*k)*math.cos(t+.1)),round(cz+(6.4-.035*k)*math.sin(t+.1)); 
            for q in(4,5): 
                if B.g(x,y+q,z)=='air' and B.g(x,y+q+1,z)!='air': B.s(x,y+q,z,'lantern',hanging='true')
    for k in range(6):                              # 아래 방 벽 빛
        t=k*1.047+.2; cx,cz=cen(base+2); q=6.
        while q<9 and B.g(round(cx+q*math.cos(t)),base+2,round(cz+q*math.sin(t)))=='air': q+=.25
        x,z=round(cx+q*math.cos(t)),round(cz+q*math.sin(t))
        if q<8 and B.g(x,base+2,z) in('stone_bricks','mossy_stone_bricks','andesite','cracked_stone_bricks','mossy_cobblestone'): B.s(x,base+2,z,'pearlescent_froglight')
    # 창: 층마다 다른 방위의 긴 틈 창
    for h,tt in((6,3.6),(6,5.4),(16,.4),(17,2.6),(17,4.7),(22,1.6)):
        y=base+h; 
        for q in range(4):
            cx,cz=cen(y+q)
            for a in np.arange(6.2,9.4,.4):
                for w_ in(-.5,.5)if q<3 else(0,): x,z=round(cx+a*math.cos(tt)-w_*math.sin(tt)),round(cz+a*math.sin(tt)+w_*math.cos(tt)); B.s(x,y+q,z,'purple_stained_glass' if 6.9<a<7.5 and q<4 and nz(N1,x,y,z)<.6 else 'air')
    # 문(땅 높이)
    td=2.3; cx,cz=cen(base)
    for q in np.arange(5.8,11.5,.35):
        for w_ in np.arange(-1.6,1.7,.4):
            for h in range(1,6):
                if h<4 or abs(w_)<1.1-(h-4)*.5: x,z=round(cx+q*math.cos(td)-w_*math.sin(td)),round(cz+q*math.sin(td)+w_*math.cos(td)); B.s(x,base+h,z,'air')
            x,z=round(cx+q*math.cos(td)-w_*math.sin(td)),round(cz+q*math.sin(td)+w_*math.cos(td)); down(x,z,base,lambda x,y,z:pick(['stone_bricks','mossy_stone_bricks','andesite']))
    g2=hmap(V,O)
    for s in range(1,14):                             # 문 앞 디딤길이 땅과 만날 때까지 층계
        for w_ in np.arange(-1.6,1.7,.4):
            q=11.2+s; x,z=round(cx+q*math.cos(td)-w_*math.sin(td)),round(cz+q*math.sin(td)+w_*math.cos(td)); i,j=z-Z0,x-X0
            if not(0<=i<Zn and 0<=j<Xn): continue
            g=int(G[i,j]); y=max(base-s,g) if g<base else min(base+s,g)
            for yy in range(y+1,y+4): B.s(x,yy,z,'air')
            down(x,z,y,lambda x,y,z:pick(['stone_bricks','mossy_stone_bricks','andesite','gravel'] if y==g else ['stone_bricks','mossy_stone_bricks']))
    # 맨 아래 방: 자수정 웅덩이와 책더미 / 가운데 방: 서재 / 위: 별 구슬
    cx,cz=map(round,cen(base+1))
    for a in range(-2,3):
        for b in range(-2,3):
            if a*a+b*b<=5: B.s(cx+a,base+1,cz+b,'chiseled_stone_bricks' if a*a+b*b>=4 else 'amethyst_block'); 
    B.s(cx,base+1,cz,'pearlescent_froglight')
    for a,b in((1,0),(-1,1),(0,-1)): B.s(cx+a,base+2,cz+b,'amethyst_cluster',facing='up',waterlogged='false')
    y=base+13; cx,cz=map(round,cen(y))
    for a in range(-3,4):
        B.g(cx+a,y+1,cz-3)=='air' and B.g(cx+a,y,cz-3)!='air' and [B.s(cx+a,y+k,cz-3,'bookshelf') for k in range(1,3+(a%2))]
    B.s(cx+1,y+1,cz+1,'enchanting_table') if 0 else B.s(cx+1,y+1,cz+1,'cartography_table'); B.s(cx-1,y+1,cz+2,'lectern',facing='north',has_book='false',powered='false'); B.s(cx-2,y+1,cz,'spruce_stairs',facing='west'); B.s(cx,y+1,cz-2,'lantern',hanging='false'); B.s(cx+2,y+1,cz-1,'water_cauldron',level=2)
    y=base+26; cx,cz=map(round,cen(y))
    for k in range(1,3): B.s(cx,y+k,cz,'chiseled_stone_bricks' if k==1 else 'polished_andesite')
    for a in range(-1,2):
        for b in range(-1,2):
            for c in range(-1,2):
                if abs(a)+abs(b)+abs(c)<3: B.s(cx+a,y+4+c,cz+b,'amethyst_block' if (a,b,c)!=(0,0,0) and (a+b+c)%2 else 'pearlescent_froglight')
    for k in range(4): a=k*math.pi/2+.7; B.s(round(cx+3*math.cos(a)),y+1,round(cz+3*math.sin(a)),'candle',candles=2+k%3,lit='true',waterlogged='false') if B.g(round(cx+3*math.cos(a)),y,round(cz+3*math.sin(a))) in('dark_oak_planks','polished_andesite') else 0
    # 반쪽 남은 고깔 지붕: 높은 벽 쪽에서만
    for h in range(33,46):
        y=base+h; cx,cz=cen(y); R_=(46-h)*.72+.6
        for z in range(int(cz-11),int(cz+12)):
            for x in range(int(cx-11),int(cx+12)):
                a=math.hypot(x-cx,z-cz); t=math.atan2(z-cz,x-cx); d=(t-(math.pi/2-2.4)+math.pi)%(2*math.pi)-math.pi
                if abs(a-R_)<=.85 and abs(d)<1.35+.25*nz(N2,x,y,z) : B.s(x,y,z,'dark_prismarine' if nz(N1,x,y,z)>.2 else 'oxidized_cut_copper' if nz(N1,x,y,z)>-1 else 'warped_planks')
    # 버팀 뿌리벽과 떨어진 돌
    for k,(tt,l) in enumerate(((.6,5),(-.5,4),(1.6,4),(3.9,3))):
        cx,cz=cen(base)
        for q in np.arange(8.4,8.4+l,.4):
            for w_ in(-.5,.5): 
                x,z=round(cx+q*math.cos(tt)-w_*math.sin(tt)),round(cz+q*math.sin(tt)+w_*math.cos(tt)); down(x,z,base+int((8.4+l-q)*2.2),BR)
    for a,q,s in((.55,16,(2.4,1.4,1.4)),(.2,20,(1.4,1.2,1.4)),(.95,19,(1.8,1,1.2)),(1.3,23,(1.1,.9,1.1)),(-.3,18,(1.2,1.4,1))):
        x,z=round(CX+q*math.cos(a)),round(CZ+q*math.sin(a)); g=int(G[np.clip(z-Z0,0,Zn-1),np.clip(x-X0,0,Xn-1)]); block(x,g+int(s[1]),z,s,BR,rot=a*3)
    # 벽 덩굴과 자수정 결
    EY=[('멀리',(CX-38,base+14,CZ+46),(CX+4,base+18,CZ),62),('문 앞',(CX-16,base+3,CZ+17),(CX,base+13,CZ),85),('가운데 방',(cen(base+13)[0]+3,base+15.6,cen(base+13)[1]+3),(cen(base+13)[0]-2,base+15,cen(base+13)[1]-3),95),('위 바깥',(CX-14,base+50,CZ+34),(CX+6,base+30,CZ),62)]
# 이끼·덩굴: 돌벽 바깥
st=np.isin(names(V),['stone_bricks','mossy_stone_bricks','cracked_stone_bricks','mossy_cobblestone','andesite']); ch=V!=A
for y,i,j in np.argwhere(st&ch):
    if not(0<i<Zn-1 and 0<j<Xn-1) or y+Y0<WY: continue
    if nz(N2,j+X0,y+Y0,i+Z0)>.75 and r.random()<.35:
        for f,(a,b) in dict(south=(0,-1),north=(0,1),east=(-1,0),west=(1,0)).items():
            if V[y,i+b,j+a]==AIR: V[y,i+b,j+a]=B.id('vine',**{**dict(north='false',south='false',east='false',west='false',up='false'),f:'true'}); break
print('이음',connect(V,V!=A),'받침',support(V,V!=A),'뜬',loose(V,V!=A)); connect(V,V!=A); ed=np.zeros(V.shape,bool); ed[:,:2]=ed[:,-2:]=1; ed[:,:,:2]=ed[:,:,-2:]=1; print('가장자리',int((ed&(V!=A)).sum()))
def big(V):
    so=~(TT['air']|TT['plant']|TT['fluid'])[V]; l,n=ND.label(so,np.ones((3,3,3))); an=np.zeros(n+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    return ~an[l]
f=big(V)&~big(A); print('떠 있는 것',int(f.sum()),collections.Counter(names(V)[f].tolist()).most_common(4)); V[f]=AIR; print('다시 받침',support(V,V!=A)); connect(V,V!=A)
WT=V.copy(); fl=TT['fluid'][WT]; WT[fl]=AIR; WT[np.roll(fl,-1,0)&fl]=io.REG.get('stone') if W=='달문' else AIR      # 물 위는 헤엄(윗칸만 빈칸)
def start(x,z): 
    j,i=x-X0,z-Z0; G2=hmap(WT,O)
    for q in range(12):
        for a in range(-q,q+1):
            for b in range(-q,q+1):
                y=int(G2[i+b,j+a])+1-Y0
                if (WT[y:y+2,i+b,j+a]==AIR).all() and abs(y+Y0)<40: return (y,i+b,j+a)
    ys=[y for y in range(H-3,1,-1) if WT[y,i,j]==AIR and WT[y+1,i,j]==AIR and not(TT['air']|TT['plant'])[WT[y-1,i,j]]]; return (ys[0],i,j)
S0=dict(달문=(CX-20,CZ+20),온실=(CX,CZ+22),탑=(CX-17,CZ+19))[W]; D,st=walk(WT,start(*S0))
TG=dict(달문=[('원판',CX,WY+1,CZ+12),('제단 앞',CX,WY+3,CZ+7),('달 뒤',CX,WY+3,CZ-4)],온실=[('문 안',CX,-6,CZ+11),('뒤 책상',CX,-6,CZ-10),('나무 옆',CX+5,-6,CZ)] if W=='온실' else [],탑=[('아래 방',int(cen(base+1)[0])+3,base+1,int(cen(base+1)[1])),('가운데 방',int(cen(base+13)[0])+1,base+14,int(cen(base+13)[1])),('꼭대기 방',int(cen(base+26)[0])+2,base+27,int(cen(base+26)[1])+2)] if W=='탑' else [])[W]
for t,x,y,z in TG: q=D[max(0,y-Y0-1):y-Y0+3,z-Z0-1:z-Z0+2,x-X0-1:x-X0+2]; print('  걸음',t,int(q[q>=0].min()) if (q>=0).any() else -1)
m_=(D>=0)&(rad<16)[None]; ym=np.nonzero(m_.any((1,2)))[0].max(); print('  가장 높이',int(ym+Y0),[(int(c+X0),int(z+Z0)) for z,c in np.argwhere(m_[ym])[:3]])
L=light(V); sq=~(TT['air']|TT['plant']|TT['tree'])[V]; rf=(np.cumsum(sq[::-1],0)[::-1]-sq)>0; inn=(D>=0)&(rad<14)[None]&rf&(L<=0)
nq=0
for _ in range(8):
    q=np.argwhere(inn)
    if not len(q): break
    y,z,c=q[len(q)//2]; V[y-1,z,c]=io.REG.get('shroomlight'); V[y,z,c]=AIR; nq+=1; L=light(V); inn=(D>=0)&(rad<14)[None]&rf&(L<=0)
print('  더한 등',nq); print('  걷는 칸',int(((D>=0)&(rad<14)[None]).sum()),'어두운 칸',int(inn.sum()),[(int(c+X0),int(y+Y0),int(z+Z0)) for y,z,c in np.argwhere(inn)[::max(1,int(inn.sum())//4)][:4]])
np.savez_compressed(f'_늪_{W}.npz',v=np.unique(V,return_inverse=True)[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in np.unique(V)]),o=np.array(O)); listing(f'합_늪{W}',V,O); eyes(V,O,EY,f'_늪_{W}.png'); print(W,round(time.time()-t0,1))
