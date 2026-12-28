"""30-2 늪지대: 가라앉은 마을·다리발·잔섬과 죽은 나무와 갈대·초승달 선창과 배집·별 관측터"""
from 짓기도구 import *
s=S((1400,2256,4096,4816,-30,70)); R=random.Random(302); SEA=-14; g,w=s.g,s.w; X0,Z0=1400,4096; NZ,NX=g.shape; zz,xx=np.mgrid[Z0:Z0+NZ,X0:X0+NX]; lake=(w==SEA); used=np.zeros_like(lake); no=ndi.binary_dilation(s.art,iterations=7)
BR=lambda:R.choices(('stone_bricks','mossy_stone_bricks','cracked_stone_bricks','mossy_cobblestone','cobblestone'),(4,4,2,2,1))[0]
def col(x,z,y1,f,y0=None):
    for y in range((s.G(x,z)+1) if y0 is None else y0,y1+1): s.put(x,y,z,f() if callable(f) else f)
def vines(x,y,z,n,moss='pale'):
    for q in range(n):
        if s.get(x,y-q,z)!='air' or y-q<=SEA: break
        s.put(x,y-q,z,f'pale_hanging_moss[tip={"true" if q==n-1 or y-q-1<=SEA or s.get(x,y-q-1,z)!="air" else "false"}]')
# ── 1 가라앉은 마을 ──
VX,VZ=1620,4213
def house(x,z,ax,Lh,B,top,wall,roof,post,tilt,seed):
    r=random.Random(seed); P=(lambda u,v:(x+u,z+v)) if ax==0 else (lambda u,v:(x+v,z+u)); nb=lambda:r.random(); cx=r.uniform(-Lh,Lh); cv=r.uniform(-B,B); rad=r.uniform(2.2,3.8); sf=('north','south') if ax==0 else ('west','east')   # v<0 쪽 지붕은 용마루가 +v
    for u in range(-Lh,Lh+1):
        dy=int(round(u*tilt)); 
        for v in range(-B-1,B+2):
            X,Z=P(u,v); y=top+dy-abs(v); hole=np.hypot(u-cx,v-cv)<rad+r.uniform(-.7,.5) or (abs(u)==Lh and nb()<.3)
            if s.W(X,Z)!=SEA: continue
            used[s.i(X,Z)]=1; bot=s.G(X,Z)
            if abs(u)==Lh-1 or abs(v)==B-1:   # 벽
                if not(abs(v)<=1 and u==Lh-1) :
                    if abs(v)<B:
                        for q in range(bot+1,y): 
                            corner=abs(u)==Lh-1 and abs(v)==B-1; win=(abs(u)==Lh-1 and v==0 and q==top+dy-3) 
                            if win: continue
                            if q>SEA+2 and nb()<.12 and not corner: continue
                            s.put(X,q,Z,LG(post) if corner else (wall[0] if q<=SEA+1 or nb()<.6 else r.choice(wall)))
            if y<bot+1: continue
            if hole:
                if v==0 and nb()<.7: s.put(X,y,Z,LG(post,'x' if ax==0 else 'z'))
                elif u%3==0 and nb()<.8: s.put(X,y-1 if abs(v)==B+1 else y,Z,SL(roof[1]))
                continue
            f=sf[1] if v<0 else sf[0]
            if v==0: s.put(X,y,Z,LG(post,'x' if ax==0 else 'z')); (nb()<.5 and s.put(X,y+1,Z,SL(r.choice(roof))))
            else: s.put(X,y,Z,ST(r.choices(roof,(5,2,1)[:len(roof)])[0],f)); (abs(v)<=B-1) and nb()<.9 and s.put(X,y-1,Z,LG(post,'z' if ax==0 else 'x') if u%4==0 else r.choice(('spruce_planks','dark_oak_planks')))
            if nb()<.10 and y+1>SEA: s.put(X,y+1,Z,'moss_carpet',soft=True) if v==0 else None
        for v in(-B-1,B+1):
            X,Z=P(u,v); y=top+dy-B-2
            if nb()<.3 and y>SEA and s.W(X,Z)==SEA: vines(X,y,Z,r.randint(1,3))
    if r.random()<.6:   # 굴뚝
        u=r.randint(-Lh+2,Lh-3); v=r.choice((-2,2)); X,Z=P(u,v); 
        for q in range(s.G(X,Z)+1,top+int(round(u*tilt))+r.randint(1,3)): s.put(X,q,Z,r.choice(('cobblestone','mossy_cobblestone','stone_bricks')))
RF=[('deepslate_tile','cobbled_deepslate','dark_oak'),('dark_oak','spruce','mangrove'),('mossy_cobblestone','cobblestone','spruce')]; WLs=[('mossy_cobblestone','cobblestone','mossy_stone_bricks'),('mud_bricks','packed_mud','mossy_cobblestone'),('spruce_planks','dark_oak_planks','mossy_cobblestone')]
di=ndi.distance_transform_edt(lake); HS=[]
ring=[(-24,-3,1),(-13,20,0),(8,24,0),(27,14,1),(25,-10,1),(6,-24,0),(-16,-24,0),(-45,8,1),(-28,33,1),(-6,47,0),(17,39,0),(50,30,1),(52,-2,1),(43,-19,0),(14,-50,0),(-20,-52,1),(-45,-28,1),(64,58,1)]
for k,(a,b,ax) in enumerate(ring):
    x,z=VX+a+R.randint(-2,2),VZ+b+R.randint(-2,2); far=np.hypot(a,b)>36; Lh=R.randint(5,8); B=R.randint(4,5)+(k%5==0)
    if not s.inn(x,z) or di[s.i(x,z)]<max(Lh,B)+2: print('집 자리 얕음',x,z); continue
    top=SEA+R.randint(4,7) if not far else SEA+R.randint(1,5); ar=(x,z,ax,Lh,B,top,WLs[k%3],RF[(k*2+1)%3],R.choice(('dark_oak_log','spruce_log')),R.choice((-.2,-.12,0,.12,.2,.28)),k)
    if k in(16,17): continue   # 검토: 고른 간격 풀기
    house(*ar); HS.append((x,z))
# 종탑: 네모 벽이 위로 갈수록 서쪽으로 기움
TX,TZ=VX+2,VZ-2; bot=min(s.G(TX+a,TZ+b) for a in(-4,4) for b in(-4,4)); lean=lambda y:-max(0,(y-SEA-2)//8)
for y in range(bot+1,SEA+31):
    l=lean(y); q=y-SEA
    if q<=21:
        for a in range(-4,5):
            for b in range(-4,5):
                e=max(abs(a),abs(b)); 
                if e<3: 
                    if y==SEA+13 and not(a==0 and b==-2): s.put(TX+a+l,y,TZ+b,'spruce_planks')
                    elif s.get(TX+a+l,y,TZ+b)!='air' and y>SEA: pass
                    continue
                if e==3 and q>12: continue
                if e==4 and q<=12 and (abs(a)==4)&(abs(b)==4) and q>9: pass
                arch=(14<=q<=19) and min(abs(a),abs(b))<=(2 if q<19 else 1); door=b>0 and abs(a)<=(1 if q<4 else 0) and -2<=q<=4 and e>=3; slit=(e>=3 and (a==0 or b==0) and q in(7,8) and not b<0)
                if arch or door or slit: continue
                if q>15 and a>1 and b>1 and R.random()<.8: continue
                if e==3 and b!=-3 and q>1 and q not in(12,): continue   # 두 겹 벽은 물 밑과 북쪽(사다리 등받이)
                s.put(TX+a+l,y,TZ+b,BR()); used[s.i(TX+a+l,TZ+b)]=1
        if q in(12,21):
            for a in range(-5,6):
                for b in range(-5,6):
                    if max(abs(a),abs(b))==5 and R.random()<.86 and not(a>0 and b>0 and q==21): s.put(TX+a+l,y,TZ+b,ST(R.choice(('stone_brick','mossy_stone_brick')),('west' if a==5 else 'east') if abs(a)==5 else ('north' if b==5 else 'south'),'top'))
    else:   # 무너진 지붕
        h=q-22; r_=5-h*.62
        for a in range(-5,6):
            for b in range(-5,6):
                e=max(abs(a),abs(b))
                if e>r_ or e<r_-1.7 and h<7: continue
                if a+b>1-h*.35 and a>-1 and b>-2: continue
                s.put(TX+a+l,y,TZ+b,R.choice(('deepslate_tiles','cracked_deepslate_tiles','deepslate_tiles','cobbled_deepslate')))
for y in range(bot+1,SEA+14):   # 사다리(북쪽 벽 남쪽 면), 기우는 단에서 두 칸 겹침
    for yy in(y,y+2):
        s.put(TX+lean(yy),y,TZ-2,'ladder[facing=south,waterlogged=false]')
        if s.get(TX+lean(yy),y,TZ-3) in('air','water'): s.put(TX+lean(yy),y,TZ-3,BR())
l=lean(SEA+20)
for a in range(-4,5): s.put(TX+a+l,SEA+20,TZ,LG('dark_oak_log','x'))
s.put(TX+l,SEA+19,TZ,'bell[attachment=ceiling,facing=north,powered=false]'); s.BE.append(['bell',TX+l,SEA+19,TZ]); s.put(TX+l-2,SEA+19,TZ,LN(True)); s.put(TX+l+2,SEA+19,TZ,LN(True)); used[TZ-7-Z0:TZ+8-Z0,TX-9-X0:TX+8-X0]=1
for a in range(-2,3): s.put(TX+a,SEA+5,TZ-2 if a else TZ+2,LN(False)) if 0 else None
s.put(TX+3,SEA+1,TZ-1,BR()); s.put(TX+3,SEA+2,TZ-1,LN())
# 기운 가로등·울타리·우물·배
for k in range(16):
    a=R.uniform(0,6.28); r=R.uniform(12,58); x,z=int(VX+np.cos(a)*r),int(VZ+np.sin(a)*r)
    if used[s.i(x,z)] or s.W(x,z)!=SEA or used[s.i(x,z)[0]-1:s.i(x,z)[0]+2,s.i(x,z)[1]-1:s.i(x,z)[1]+2].any(): continue
    t=R.randint(2,4)
    if k%2==0:
        col(x,z,SEA+t,FN('dark_oak')); f=R.choice(((1,0),(-1,0),(0,1),(0,-1))); s.put(x+f[0],SEA+t,z+f[1],FN('dark_oak')); s.put(x+f[0],SEA+t-1,z+f[1],LN(True)); used[s.i(x,z)]=1
    else:
        for q in range(R.randint(3,6)):
            if s.inn(x+q,z) and s.W(x+q,z)==SEA and not used[s.i(x+q,z)]: col(x+q,z,SEA+R.choice((0,1)),FN('spruce')); used[s.i(x+q,z)]=1
# ── 2 무너진 돌다리(마을 → 학원 쪽) ──
BP=np.array([(1634,4268),(1640,4330),(1668,4400),(1676,4470),(1682,4540),(1670,4610),(1655,4680)],float)
from scipy.interpolate import CubicSpline; L_=CubicSpline(np.arange(len(BP)),BP)(np.linspace(0,len(BP)-1,900)); sd=np.r_[0,np.cumsum(np.hypot(*np.diff(L_,axis=0).T))]; PIE=[]
for k,d in enumerate(np.arange(6,sd[-1],17)):
    j=np.searchsorted(sd,d); x,z=[int(round(v)) for v in L_[j]]; t=L_[min(j+5,899)]-L_[max(j-5,0)]; t/=np.hypot(*t); al=abs(t[1])>abs(t[0])
    pt=[(a,b) for a in range(-3,4) for b in range(-3,4) if (abs(a)<=3 and abs(b)<=1 if al else abs(b)<=3 and abs(a)<=1)]
    if not s.inn(x,z) or any(s.W(x+a,z+b)!=SEA or no[s.i(x+a,z+b)] or used[s.i(x+a,z+b)] for a,b in pt) or k%6==4: PIE.append(None); continue
    H_=R.choice((3,5,6,7,7)); 
    for a,b in pt:
        u=abs(a) if al else abs(b); y1=SEA+H_-(R.randint(0,3) if H_<7 else 0)-(u==3)*R.randint(0,1); col(x+a,z+b,y1,BR); used[s.i(x+a,z+b)]=1
    for a,b in pt:   # 물가름돌
        pass
    PIE.append((x,z,al,H_))
for p,q in zip(PIE,PIE[1:]):   # 아치 끝: 다리발마다 양쪽으로 두세 칸 남은 아치, 세 곳은 다 이어짐
    if not p or not q: continue
    whole=p[3]>=7 and q[3]>=7; dx,dz=q[0]-p[0],q[1]-p[1]; n=max(abs(dx),abs(dz))
    for i in range(1,n):
        x,z=p[0]+dx*i/n,p[1]+dz*i/n; e=min(i,n-i); near=p if i<n/2 else q
        if not whole and (e>R.randint(3,5) or near[3]<6): continue
        th=max(1,5-e) if e<5 else 1; y=SEA+7
        for u in range(-2,3):
            X,Z=(int(round(x))+u,int(round(z))) if p[2] else (int(round(x)),int(round(z))+u)
            if s.W(X,Z)!=SEA: continue
            for t_ in range(th): s.put(X,y-t_,Z,BR())
            if abs(u)==2 and R.random()<.6: s.put(X,y+1,Z,WL(R.choice(('stone_brick','mossy_stone_brick'))))
            if R.random()<.12: vines(X,y-th,Z,R.randint(1,3))
            used[s.i(X,Z)]=1
print('다리발',sum(1 for p in PIE if p),'자리',[p[:2] for p in PIE if p])
# ── 3 초승달 선창·배집(그믐달마을) ──
CX,CZ=2119,4205; DK=-13
def deck(x,z,k=None):
    if s.W(x,z)==SEA: s.put(x,DK,z,k or R.choice(('spruce_planks','spruce_planks','stripped_spruce_wood[axis=z]','dark_oak_planks'))); used[s.i(x,z)]=1
moon=lambda x,z:np.hypot(x-CX,z-CZ)<=36.5 and np.hypot(x-(CX+7.5),z-CZ)>=36.2
for x in range(2075,2160):
    for z in range(4160,4250):
        if moon(x,z): deck(x,z)
for x in range(2060,2086):
    for z in range(4206,4210):
        if s.old(x,DK,z) in('air','lily_pad'): deck(x,z)
for x in range(2075,2160):   # 가장자리 말뚝과 등불
    for z in range(4160,4250):
        if not moon(x,z): continue
        edge=any(not moon(x+a,z+b) for a,b in FC.values())
        if edge and (x*3+z*5)%7==0: 
            for q in range(s.G(x,z)+1,DK): s.put(x,q,z,LG('spruce_log'))
for k in range(13):
    a=np.pi+(k-6)*.235; x,z=int(round(CX+np.cos(a)*35.6)),int(round(CZ+np.sin(a)*35.6))
    if not s.inn(x,z) or s.W(x,z)!=SEA or (4203<=z<=4212): continue
    col(x,z,DK+4,FN('dark_oak'),DK+1) if s.get(x,DK,z)!='air' else col(x,z,DK+4,LG('dark_oak_log')); d_=(1 if np.cos(a)<0 else -1); s.put(x+d_,DK+4,z,FN('dark_oak')); s.put(x+d_,DK+3,z,LN(True))
def boathouse(x,z,ax,sd):
    r=random.Random(sd); P=(lambda u,v:(x+u,z+v)) if ax==0 else (lambda u,v:(x+v,z+u)); f=('west','east','north','south') if ax==0 else ('north','south','west','east'); y=SEA
    cellsok=all(s.inn(*P(u,v)) and s.W(*P(u,v))==SEA and not used[s.i(*P(u,v))] for u in range(-8,9) for v in range(-4,5))
    if not cellsok: print('배집 자리 겹침',x,z); return
    for u in range(-8,9):
        hw=3 if abs(u)<=5 else (2 if abs(u)<=7 else 0)
        for v in range(-hw,hw+1):
            X,Z=P(u,v); used[s.i(X,Z)]=1; s.put(X,y,Z,'dark_oak_planks'); rim_=abs(v)==hw or abs(u)==8
            if rim_: s.put(X,y+1,Z,SL('dark_oak') if (u in(-2,-1,0) and v==hw) else 'dark_oak_planks' if abs(u)>5 else ST('dark_oak',f[2] if v>0 else f[3],'top') if hw==3 else 'dark_oak_planks')
            else: s.put(X,y+1,Z,SL('spruce'))
    # 방: u -4..3, v -2..2
    th=r.choice((('bamboo_mosaic','hay'),('spruce','spruce'),('mangrove','mangrove')))
    for u in range(-4,4):
        for v in range(-2,3):
            X,Z=P(u,v); wl=abs(v)==2 or u in(-4,3)
            for q in(2,3): 
                if not wl: s.put(X,y+q,Z,'air'); continue
                cor=abs(v)==2 and u in(-4,3); dr=u==3 and v==0; wn=(abs(v)==2 and u in(-2,1) and q==3)
                if dr: s.put(X,y+q,Z,'air')
                elif wn: s.put(X,y+q,Z,f'spruce_trapdoor[facing={f[3] if v>0 else f[2]},half=bottom,open=true,powered=false,waterlogged=false]')
                else: s.put(X,y+q,Z,LG('stripped_spruce_log') if cor else 'spruce_planks')
    for u in range(-5,5):
        for v in range(-3,4):
            X,Z=P(u,v); yy=y+7-abs(v) if abs(v) else y+7
            if v==0: s.put(X,yy,Z,SL(th[0])); s.put(X,yy-1,Z,LG('stripped_spruce_log','x' if ax==0 else 'z'))
            else: s.put(X,yy-1+(0),Z,ST(th[0],f[3] if v<0 else f[2])); 
            if u in(-4,3) and abs(v)<=1: s.put(X,y+4,Z,'spruce_planks'); (abs(v)==0) and s.put(X,y+5,Z,'spruce_planks')
            elif abs(v)<=2 and u not in(-4,3,-5,4): s.put(X,y+4,Z,'air' if abs(v)<2 else 'spruce_planks')
            if abs(v)==2 and -4<=u<=3: s.put(X,y+4,Z,'spruce_planks')
    a_,b_=P(-3,-1); s.put(a_,y+2,b_,'barrel[facing=up,open=false]'); s.BE.append(['barrel',a_,y+2,b_]); a_,b_=P(-3,1); s.put(a_,y+2,b_,'crafting_table'); a_,b_=P(0,0); s.put(a_,y+5,b_,LN(True)); a_,b_=P(1,-1); s.put(a_,y+2,b_,r.choice(('red','cyan','brown','green'))+'_carpet'); a_,b_=P(0,-1); s.put(a_,y+2,b_,'moss_carpet')
    a_,b_=P(6,0); s.put(a_,y+2,b_,FN('dark_oak')); s.put(a_,y+3,b_,FN('dark_oak')); s.put(a_,y+4,b_,LN())
for k,(x,z,ax) in enumerate(((2108,4192,1),(2114,4222,0),(2146,4196,0),(2168,4224,1),(2142,4256,0))): boathouse(x,z,ax,k)
# ── 4 별 관측터(가운데 언덕) ──
OX,OZ=1746,4436; oy=int(np.median(g[OZ-18-Z0:OZ+19-Z0,OX-18-X0:OX+19-X0])); r=np.hypot(xx-OX,zz-OZ); print('관측터 바닥 y',oy)
for z,x in np.argwhere(r<24):
    X,Z=x+X0,z+Z0; d=r[z,x]; G_=int(g[z,x]); ty=oy if d<18.5 else int(round(oy+(G_-oy)*(d-18.5)/5.5)); 
    if s.tree[:,z,x].any() and d>=18.5: continue
    for q in range(ty+1,G_+1): s.put(X,q,Z,'air')
    for q in range(G_,ty+1):
        if ty!=G_ or d<18.5: s.put(X,q,Z,'dirt')
    if d>=18.5 and (ty!=G_ or s.old(X,G_,Z)=='grass_block'): s.put(X,ty,Z,'grass_block[snowy=false]')
    for q in range(max(G_,ty)+1,max(G_,ty)+3):
        if ty!=G_ or d<18.5: s.put(X,q,Z,'air')
    if d<16.5:
        a=np.arctan2(Z-OZ,X-OX); star=abs(d-9)<.6 or abs(d-14)<.5 or (d<14 and min(abs((a-k*np.pi/4+np.pi)%(2*np.pi)-np.pi) for k in range(8))*d<.62); rr=R.random()
        s.put(X,ty,Z,R.choice(('polished_deepslate','deepslate_tiles')) if star and rr<.86 else ('moss_block' if rr<.16 else 'grass_block[snowy=false]' if rr<.26 else R.choice(('stone_bricks','smooth_stone','andesite','polished_andesite','mossy_stone_bricks','cracked_stone_bricks'))))
        if .16<=rr<.26 and not star: s.put(X,ty+1,Z,'short_grass')
    if 16.5<=d<18.5: s.put(X,ty,Z,'grass_block[snowy=false]' if R.random()<.8 else 'moss_block')
    if 16.2<=d<=18.4:   # 깨진 원형 벽: 북서가 높고 남동은 터짐
        a=np.arctan2(Z-OZ,X-OX); h=9+6.5*np.cos(a+2.4)+1.6*np.sin(a*3+1)+1.0*np.sin(a*11); h=int(max(h,0)); win=int((a+np.pi)/(np.pi/8)*1)%2==0 and abs(((a+np.pi)/(np.pi/8))%1-.5)<.17
        for q in range(1,h+1):
            if win and 4<=q<=7 and h>8: continue
            if abs(a)<.16 or abs(a-np.pi/2)<.14: continue
            s.put(X,ty+q,Z,BR())
        if h>1 and not(abs(a)<.16 or abs(a-np.pi/2)<.14): R.random()<.35 and s.put(X,ty+h+1,Z,SL(R.choice(('stone_brick','mossy_stone_brick','cobblestone'))))
# 부러진 별 기구: 돌 받침, 녹슨 구리 고리 둘(하나는 이 빠짐), 가운데 금빛 구
for a in range(-2,3):
    for b in range(-2,3):
        if abs(a)+abs(b)<4: s.put(OX+a,oy+1,OZ+b,BR())
        if abs(a)+abs(b)<2: s.put(OX+a,oy+2,OZ+b,'chiseled_stone_bricks' if a==b==0 else ST('stone_brick',('west' if a>0 else 'east') if a else ('north' if b>0 else 'south')))
cu=lambda:R.choice(('oxidized_copper','oxidized_copper','weathered_copper','oxidized_cut_copper')); cy=oy+8
for q in range(3,8): s.put(OX,oy+q,OZ,'oxidized_cut_copper')
s.put(OX,cy,OZ,'ochre_froglight[axis=y]')
for t in np.linspace(0,2*np.pi,160):
    x,y,z=np.cos(t)*5.4,np.sin(t)*5.4,np.cos(t)*0; s.put(OX+round(x),cy+round(y),OZ,cu())
    x,z=np.cos(t)*4.2,np.sin(t)*4.2; y=x*.45
    if not(.5<t<1.7): s.put(OX+round(x),cy+round(y),OZ+round(z),cu())
for a in(1,2,3,4): s.put(OX-a,cy,OZ,'oxidized_cut_copper'); s.put(OX+a,cy,OZ,'oxidized_cut_copper')
# 선돌
for k in range(13):
    a=k*2*np.pi/13+R.uniform(-.13,.13); d=R.uniform(29,43); x,z=int(OX+np.cos(a)*d),int(OZ+np.sin(a)*d*.85)
    if not s.inn(x,z) or s.tree[(slice(None),)+s.i(x,z)].any() or no[s.i(x,z)] or s.W(x,z)==SEA: continue
    y=s.G(x,z); h=R.randint(3,7); 
    if k%5==3:   # 쓰러진 돌
        for q in range(h):
            if s.G(x+q,z)<=y+1: [s.put(x+q,v,z+b,R.choice(('andesite','stone','mossy_cobblestone'))) for b in(0,1) for v in range(s.G(x+q,z+b)+1,y+2)]
        continue
    for q in range(h): 
        for b in((0,0),(1,0)) if q<h-1 else((0,0),): col(x+b[0],z,y+q+1,lambda:R.choice(('andesite','stone','andesite','mossy_cobblestone','tuff')),s.G(x+b[0],z)+1 if q==0 else y+q+1)
    R.random()<.6 and s.put(x+(1 if h>1 else 0),y+h,z,'moss_carpet',soft=True)
# 언덕 풀밭 결: 마른 풀·큰 고사리·들꽃 띠
n1,n2=ndnoise(g.shape,24,40),ndnoise(g.shape,7,41); hl=(np.hypot((xx-1765)/125,(zz-4435)/85)<1)&~no&~used&(r>24)&(g>-13)
for z,x in np.argwhere(hl):
    X,Z=x+X0,z+Z0; y=int(g[z,x]); 
    if s.tree[:,z,x].any() or s.old(X,y,Z)!='grass_block' or (X,y+1,Z) in s.O: continue
    o=s.old(X,y+1,Z); 
    if o not in('air','short_grass','fern'): continue
    if n1[z,x]>.75 and R.random()<.55: s.put(X,y+1,Z,R.choice(('bush','tall_grass','short_grass','firefly_bush','short_grass')) if R.random()<.9 else 'azure_bluet')
    elif n1[z,x]<-1.05 and n2[z,x]>.1 and R.random()<.5: s.put(X,y+1,Z,R.choice(('cornflower','azure_bluet','oxeye_daisy','cornflower','allium')))
for (x,y,z),k in list(s.O.items()):
    if k=='tall_grass': s.O[(x,y,z)]='tall_grass[half=lower]'; s.put(x,y+1,z,'tall_grass[half=upper]')
# ── 5 잔섬·죽은 나무·갈대·연잎 ──
bz=no|ndi.binary_dilation(used,iterations=4); acad=((xx>1690)&(xx<1890)&(zz>4540))|((xx>1600)&(xx<1890)&(zz>4695)); cl=ndnoise(g.shape,46,60)+ndnoise(g.shape,20,61)*.35; fr=lake&~bz&(xx<2250)&(zz<4810)&~acad; d2=ndi.distance_transform_edt(lake); rb=np.abs(ndnoise(g.shape,9,51)); n3=ndnoise(g.shape,15,52); n4=ndnoise(g.shape,5,53); n5=ndnoise(g.shape,30,54)
lane=np.zeros_like(lake); ISL=[]; clr=(np.hypot((xx-VX)/80,(zz-VZ)/68)<1)|(np.hypot(xx-CX-14,zz-CZ-4)<58); J=np.argwhere(fr&(d2>13)&~clr&(cl>.25)); isl=np.zeros_like(lake); top=np.full(g.shape,-99.)
for j in np.random.default_rng(6).permutation(len(J)):
    z,x=J[j]; big=R.random()<.3; ra=R.uniform(7,12) if big else R.uniform(2.5,5.5)
    if any((z-a)**2+(x-b)**2<(R.uniform(3,20)+ra+c)**2 for a,b,c in ISL): continue
    if not fr[max(z-int(ra),0):z+int(ra)+1,max(x-int(ra),0):x+int(ra)+1].all(): continue
    ISL.append((z,x,ra)); an=R.uniform(0,3.14); e=R.uniform(1,2.1); du=(xx-X0-x)*np.cos(an)+(zz-Z0-z)*np.sin(an); dv=-(xx-X0-x)*np.sin(an)+(zz-Z0-z)*np.cos(an); q=np.hypot(du/e**.5,dv*e**.5)/ra+n4*.13+n3*.08; m=(q<1)&fr; isl|=m; top=np.where(m,np.maximum(top,SEA+np.clip((1-q)*(3.4 if big else 2.2),0,3)),top)
print('잔섬',len(ISL))
for z,x in np.argwhere(isl):
    X,Z=x+X0,z+Z0; t=int(top[z,x]+.4); 
    for q in range(int(g[z,x])+1,t+1): s.put(X,q,Z,'mud')
    if t<SEA: continue
    s.put(X,t,Z,'mud' if t==SEA and n4[z,x]>-.6 else R.choices(('grass_block[snowy=false]','moss_block','podzol[snowy=false]','mud'),(7,2,1,1.5))[0]); u=R.random(); b=s.get(X,t,Z)
    if b=='mud': u<.18 and s.put(X,t+1,Z,'moss_carpet') 
    elif u<.5: s.put(X,t+1,Z,R.choice(('fern','short_grass','short_grass','bush','firefly_bush','blue_orchid')))
def dead(X,Z,y,t):
    k=R.choice(('dark_oak_wood','mangrove_wood','stripped_dark_oak_wood')); lx=lz=0.; dx,dz=R.uniform(-.13,.13),R.uniform(-.13,.13)
    for a,b in FC.values():
        if R.random()<.75: 
            for q in range(s.G(X+a,Z+b)+1,y+R.randint(1,2)+1): s.put(X+a,q,Z+b,LG(k),soft=True)
    px,pz=X,Z
    for q in range(1,t+1):
        lx+=dx; lz+=dz; x,z=X+round(lx),Z+round(lz); s.put(x,y+q,z,LG(k)); (x,z)!=(px,pz) and s.put(px,y+q,pz,LG(k)); px,pz=x,z
        if q>t*.45 and R.random()<.5:
            a,b=R.choice(((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1))); n=R.randint(2,5) if q<t-2 else R.randint(1,3); yy=y+q; u,v=x,z
            for i in range(n):
                u+=a; s.put(u,yy,v,LG(k,'x')) if a else 0; v+=b; b and s.put(u,yy,v,LG(k,'z'))
                if R.random()<.5: vines(u,yy-1,v,R.randint(1,4))
                if R.random()<.55: yy+=1; s.put(u,yy,v,LG(k))
def willow(X,Z,y,t):
    lf=R.choice(('mangrove','oak','mangrove')); tk='dark_oak_wood'
    for q in range(1,t+1): s.put(X,y+q,Z,LG(tk))
    for a,b in FC.values():
        for q in range(s.G(X+a,Z+b)+1,y+R.randint(0,2)+1): s.put(X+a,q,Z+b,LG(tk),soft=True)
    BB=[(0,t,0,R.uniform(2.6,3.4))]+[(R.uniform(-2.8,2.8),t+R.uniform(-2.2,.6),R.uniform(-2.8,2.8),R.uniform(1.9,2.8)) for _ in range(R.randint(3,4))]; cs=set()
    for u,h,v,r_ in BB:
        for a in range(-7,8):
            for b in range(-7,8):
                for c in range(-4,5):
                    e=((a-u)/r_)**2+((b-v)/r_)**2+((c+t-h)/(r_*.78))**2
                    if e<1 and not(e>.7 and R.random()<.3): cs.add((a,c+t,b))
    for a,c,b in cs: s.put(X+a,y+c,Z+b,LV(lf),soft=True)
    for a,c,b in list(cs):
        if (a,c-1,b) in cs or R.random()>.34 or np.hypot(a,b)<1.6: continue
        for q in range(1,R.randint(2,4)):
            if y+c-q<=y+1: break
            s.put(X+a,y+c-q,Z+b,LV(lf),soft=True)
nd=nw=0
for i,(z,x,ra) in enumerate(ISL):
    X,Z=x+X0,z+Z0; k=(R.randint(2,3) if ra>7 else 1 if R.random()<.72 else 0)
    for _ in range(k):
        a,b=X+R.randint(-int(ra*.5),int(ra*.5)),Z+R.randint(-int(ra*.4),int(ra*.4))
        if not s.inn(a,b) or not isl[s.i(a,b)]: continue
        y=int(top[s.i(a,b)]+.4)
        if y<SEA: continue
        if R.random()<.55: dead(a,b,y,R.randint(8,16)); nd+=1
        else: willow(a,b,y,R.randint(6,9)); nw+=1
for z,x in np.random.default_rng(8).permutation(np.argwhere(fr&~isl&(d2>8)&(cl>-.2)&~(np.hypot(xx-CX-14,zz-CZ-4)<58)))[:26]: dead(x+X0,z+Z0,int(g[z,x]),R.randint(6,12)); nd+=1   # 물속에서 솟은 고사목
print('죽은 나무',nd,'버들',nw)
# 갈대: 물과 같은 높이로 올라온 진흙 둑, 옆 칸이 물인 곳에만 사탕수수
reed=fr&~isl&(d2<11)&(n3>.55)&(rb<.95)&(cl>-.25); reed|=fr&~isl&ndi.binary_dilation(isl,iterations=4)&(n3>.1)&(n4>-.2); chk=np.random.default_rng(9).random(g.shape)<.52; reed&=chk; rc=0; _w=fr&~isl; _nr=_w&~ndi.binary_opening(_w,ndi.iterate_structure(ndi.generate_binary_structure(2,1),4)); reed&=~((ndi.binary_dilation(_nr,iterations=2)|(ndi.distance_transform_edt(ndi.binary_opening(_w,iterations=4))<4)&ndi.binary_dilation(_nr,iterations=6))&(xx>1750)&(xx<1860)&(zz>4155)&(zz<4275))
for z,x in np.argwhere(reed):
    X,Z=x+X0,z+Z0
    if (X,SEA,Z) in s.O or (X,SEA+1,Z) in s.O or s.tree[:,z,x].any(): continue
    for q in range(int(g[z,x])+1,SEA+1): s.put(X,q,Z,'mud')
for z,x in np.argwhere(reed):
    X,Z=x+X0,z+Z0
    if s.get(X,SEA,Z)!='mud' or s.get(X,SEA+1,Z) not in('air','lily_pad'): continue
    if any(s.inn(X+a,Z+b) and s.get(X+a,SEA,Z+b)=='water' for a,b in FC.values()):
        h=R.choices((1,2,3),(2,4,3))[0]; rc+=1
        for q in range(h): s.put(X,SEA+1+q,Z,'sugar_cane[age=0]')
    elif R.random()<.5: s.put(X,SEA+1,Z,R.choice(('firefly_bush','moss_carpet')))
lp=0
for z,x in np.argwhere(fr&~isl&~reed&(((n4>1.0)&(n3>0)&(cl>-.4))|(n4>2.1))):
    X,Z=x+X0,z+Z0
    if s.get(X,SEA,Z)=='water' and s.get(X,SEA+1,Z)=='air' and R.random()<.42: s.put(X,SEA+1,Z,'lily_pad'); lp+=1
print('갈대',rc,'연잎',lp)
s.finish('늪')
if __name__=='__main__' and '--그림' in sys.argv:
    V_={'마을':((1668,4,4262),(1622,-6,4212)),'종탑':((1600,-6,4245),(1620,3,4212)),'다리':((1660,2,4482),(1681,-9,4540)),'선창':((2150,2,4245),(2100,-8,4200)),'배집':((2132,-8,4212),(2110,-9,4194)),'관측터':((1782,14,4462),(1746,5,4436)),'관측터안':((1757,4,4444),(1744,8,4432)),'잔섬':((2170,-6,4330),(2120,-11,4310))}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda k:s.eye(k,*V_[k]),V_))
    N=io.REG.names; ct=np.array([C.color_of(n) for n in N]+[(0,0,0)],np.uint8); ct[[i for i,n in enumerate(N) if n=='water']]=(50,80,150); T=C.tables(); na=~T['air'][s.V2]; h=s.V2.shape[0]-1-np.argmax(na[::-1],0); Image.fromarray(ct[np.take_along_axis(s.V2,h[None],0)[0]]).save('../../Preview/30-0/_늪위.png')
    ims=[Image.open(f'../../Preview/30-0/_늪_{k}.png') for k in V_]; grid_im(ims).save('../../Preview/30-0/_늪모음.png')
