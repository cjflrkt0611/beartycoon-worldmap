"""29-4 바람이 시작하는 곳: 바람결 풀밭·깃발줄·천막 무리·누운 나무·고원 역할(시안, 정본 쓰기 0). 바람.py <고원> → 안_<고원>.npz"""
import sys,time,json; sys.path[:0]=['../29-0','../28-0','../26-0']
from 짓기 import *; from 마무리도구 import Nm,full,support,loose,connect,walk; from 읽기 import BX; t0=time.time(); n=sys.argv[1]
d=np.load(f'지금_{n}.npz'); A=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); B=Bd(A,O); V=B.V; H,Z,X=V.shape; NO=list(BX).index(n); r=np.random.default_rng(294+NO); M=np.load('../29-0/지도_바람.npz'); mo=M['o']; sl=np.s_[O[2]-mo[1]:O[2]-mo[1]+Z,O[0]-mo[0]:O[0]-mo[0]+X]; art=M['art'][sl]>0; hg=M['hg'][sl].astype(int)-64; N=Nm(A); tree=N.end(('_log','_wood','_leaves')).any(0); wat=N.isin(['water']).any(0); BE=[]
hi=ND.binary_opening(hg>125,iterations=6); lb,k=ND.label(hi); c=np.bincount(lb.ravel())[1:]; me=lb==1+int(np.argmax(c)); me&=np.ones_like(me)      # 이 고원만
G=lambda x,z:int(hg[z-O[2],x-O[0]]); road=np.isin(NM[V[np.clip(hg-O[1],0,H-1),np.arange(Z)[:,None],np.arange(X)[None]]],['gravel','cobblestone','andesite','dirt_path']); busy=ND.binary_dilation(art,iterations=3)|ND.binary_dilation(tree,iterations=1)|wat|ND.binary_dilation(road,iterations=1)|~ND.binary_erosion(me,iterations=9)
zz,xx=np.mgrid[0:Z,0:X]; al=np.radians(35); u=(xx+O[0])*np.cos(al)+(zz+O[2])*np.sin(al); v=-(xx+O[0])*np.sin(al)+(zz+O[2])*np.cos(al)
def ns(s): a=ND.gaussian_filter(r.standard_normal((Z,X)).astype(np.float32),s,mode='wrap'); return a/a.std()
COL={'서':'light_blue','북서':'red','북동':'yellow','남동':'light_blue','남':'orange','가운데':'light_blue'}[n]; W5=['blue_wool','white_wool','red_wool','green_wool','yellow_wool']; seat=[]
def free(x,z,R,pt=2):
    i,j=z-O[2],x-O[0]
    if not(R+2<i<Z-R-3 and R+2<j<X-R-3): return False
    s=np.s_[i-R:i+R+1,j-R:j+R+1]; return not busy[s].any() and np.ptp(hg[s])<=pt
def level(x,z,R,mat='coarse_dirt'):
    s=np.s_[z-O[2]-R:z-O[2]+R+1,x-O[0]-R:x-O[0]+R+1]; y=int(np.median(hg[s]))
    for a in range(-R,R+1):
        for b in range(-R,R+1):
            e=np.hypot(a,b)
            if e<=R+.3: g=G(x+a,z+b); [B.s(x+a,k,z+b,'dirt') for k in range(min(g,y),y)]; B.s(x+a,y,z+b,mat if e<=R-.7 or r.random()<.4 else 'grass_block',**({} if 0 else {})) if mat!='grass_block' else None; [B.s(x+a,k,z+b,'air') for k in range(y+1,max(g,y)+7)]
    return y
def yurt(x,z,R,f):
    """흰 천막: 벽 2칸, 색 띠, 둥근 지붕, 굴뚝 구멍"""
    y=level(x,z,R+1,'spruce_planks'); dx,dz=DI[f]
    for a in range(-R-1,R+2):
        for b in range(-R-1,R+2):
            e=np.hypot(a,b); X_,Z_=x+a,z+b
            if e>R+.5: 
                if e<R+1.5: B.s(X_,y,Z_,'coarse_dirt')
                continue
            ed=e>R-.6; 
            if ed: B.s(X_,y+1,Z_,'light_gray_wool'); B.s(X_,y+2,Z_,'white_wool'); B.s(X_,y+3,Z_,COL+'_wool'); B.s(X_,y+4,Z_,'white_wool') if e<R+.05 else None
            else:
                h=4 if e>R-1.7 else 5; 
                if e<=1.05 and R>=4: h=5
                B.s(X_,y+h,Z_,'white_wool'); 
                if h==5 and e>R-2.7: B.s(X_,y+4,Z_,'white_wool')
                if h==4: B.s(X_,y+3,Z_,'air')
                if e<R-1.2 and (a+b)%2==0: B.s(X_,y+1,Z_,COL+'_carpet' if (a*b)%3 else 'white_carpet')
    B.s(x,y+5,z,'stripped_spruce_log',axis='y'); B.s(x,y+4,z,'lantern',hanging='true'); 
    for h in(1,2): B.s(x+dx*R,y+h,z+dz*R,'air')
    B.s(x+dx*R,y+3,z+dz*R,'stripped_spruce_log',axis='x' if dz else 'z'); B.s(x+dx*(R-1),y+1,z+dz*(R-1),'air')
    px,pz=-dz,dx; B.s(x-dx*(R-1),y+1,z-dz*(R-1),'barrel',facing='up',open='false'); BE.append((x-dx*(R-1),y+1,z-dz*(R-1),'barrel')); 
    if R>=4: B.s(x+px*(R-1),y+1,z+pz*(R-1),'hay_block'); B.s(x-px*(R-1),y+1,z-pz*(R-1),'crafting_table')
    seat.append((x,y+1,z)); busy[z-O[2]-R-2:z-O[2]+R+3,x-O[0]-R-2:x-O[0]+R+3]=1; art[z-O[2]-R-1:z-O[2]+R+2,x-O[0]-R-1:x-O[0]+R+2]=1
def face(x,z,cx,cz): a,b=cx-x,cz-z; return ('east' if a>0 else 'west') if abs(a)>abs(b) else ('south' if b>0 else 'north')
def hearth(x,z):
    y=level(x,z,2); B.s(x,y,z,'cobblestone'); B.s(x,y+1,z,'campfire'); [B.s(x+a,y+1,z+b,'stripped_spruce_log',axis=ax) for a,b,ax in((-2,-1,'z'),(-2,0,'z'),(0,2,'x'),(1,2,'x'),(2,-1,'z'))]; art[z-O[2]-2:z-O[2]+3,x-O[0]-2:x-O[0]+3]=1; busy[z-O[2]-3:z-O[2]+4,x-O[0]-3:x-O[0]+4]=1
def camp(cx,cz,num,R0):
    best=[(cx+a,cz+b) for a in range(-26,27,3) for b in range(-26,27,3)]; best.sort(key=lambda p:np.hypot(p[0]-cx,p[1]-cz)); h=next((p for p in best if free(*p,3)),None)
    if h is None: return 0
    hearth(*h); k=0
    for i in range(num*9):
        if k>=num: break
        a=6.283*i/num*1.0+r.random()*.7; q=R0*(.75+.5*r.random()+.35*(i//(num*3))); x,z=int(h[0]+q*np.cos(a)),int(h[1]+q*np.sin(a)); R=4 if r.random()<.45 else 3
        if free(x,z,R+1,4): yurt(x,z,R,face(x,z,*h)); k+=1
    # 살림: 말리는 대, 수레, 장작
    for i in range(12):
        a=r.random()*6.28; x,z=int(h[0]+(R0*.62)*np.cos(a)),int(h[1]+(R0*.62)*np.sin(a))
        if not free(x,z,1,1): continue
        y=G(x,z); t=i%3
        if t==0: [B.s(x+s,y+q,z,'spruce_fence') for s in(-1,1) for q in(1,2)]; [B.s(x+s,y+3,z,'spruce_slab') for s in(-1,0,1)]; B.s(x,y+2,z,COL+'_wool')
        elif t==1: B.s(x,y+1,z,'hay_block'); B.s(x+1,G(x+1,z)+1,z,'barrel',facing='up',open='false'); BE.append((x+1,G(x+1,z)+1,z,'barrel'))
        else: [B.s(x+s,G(x+s,z)+1,z,'spruce_log',axis='z') for s in(-1,0,1)]; B.s(x,G(x,z)+2,z,'spruce_log',axis='z')
        busy[z-O[2]-2:z-O[2]+3,x-O[0]-2:x-O[0]+3]=1; art[z-O[2]-1:z-O[2]+2,x-O[0]-1:x-O[0]+2]=1
    return k
def flags(x0,z0,ax,num,step=8):
    """깃발줄: 기둥 사이 늘어진 줄에 다섯 빛 천"""
    P=[]; x,z=x0,z0
    for i in range(num+1):
        i_,j_=z-O[2],x-O[0]
        if not(2<i_<Z-3 and 2<j_<X-3) or art[i_,j_] or tree[i_-1:i_+2,j_-1:j_+2].any() or not me[i_,j_]: break
        P.append((x,z)); x,z=(x+step,z) if ax=='x' else (x,z+step)
    if len(P)<3: return 0
    ys=[G(*p)+7 for p in P]; Yl=int(np.median(ys))
    for (x,z) in P:
        g=G(x,z); top=max(Yl,g+5); [B.s(x,q,z,'stripped_spruce_log',axis='y') for q in range(g+1,top+1)]; B.s(x,top+1,z,'spruce_fence'); art[z-O[2],x-O[0]]=1
    c=0
    for (xa,za),(xb,zb) in zip(P,P[1:]):
        for t in range(1,step):
            x,z=(xa+t,za) if ax=='x' else (xa,za+t); g=G(x,z); 
            if Yl-1<g+3: continue
            B.s(x,Yl,z,'iron_chain',axis=ax,waterlogged='false'); 
            if t%2: B.s(x,Yl-1,z,W5[c%5]); c+=1
    return len(P)
def cairn(x,z):
    """돌탑(깃대 꽂힌 돌무지)"""
    if not free(x,z,4,3): return 0
    y=int(np.median(hg[z-O[2]-3:z-O[2]+4,x-O[0]-3:x-O[0]+4]))
    for h,R in enumerate((3.6,3.2,2.4,1.6,.8)):
        for a in range(-4,5):
            for b in range(-4,5):
                if np.hypot(a,b)<R+r.random()*.35: [B.s(x+a,q,z+b,['cobblestone','andesite','stone','mossy_cobblestone','tuff'][r.integers(5)]) for q in range(min(G(x+a,z+b),y+h),y+h+1)]
    for h in range(5,10): B.s(x,y+h,z,'stripped_spruce_log',axis='y')
    for h,c in((9,'blue_wool'),(8,'white_wool'),(7,'red_wool')): B.s(x+1,y+h,z,c); B.s(x+2,y+h,z,c) if h!=8 else None
    art[z-O[2]-4:z-O[2]+5,x-O[0]-4:x-O[0]+5]=1; busy[z-O[2]-5:z-O[2]+6,x-O[0]-5:x-O[0]+6]=1; return 1
def near(cx,cz,R,pt=2,rad=45):
    for q in range(0,rad,3):
        for a in np.arange(0,6.28,.5):
            p=(int(cx+q*np.cos(a)),int(cz+q*np.sin(a)))
            if free(*p,R,pt): return p
def pen(cx,cz,w,l):
    p=near(cx,cz,max(w,l)//2+1,4)
    if not p: return 0
    x0,z0=p[0]-w//2,p[1]-l//2
    for a in range(w+1):
        for b in range(l+1):
            x,z=x0+a,z0+b; y=G(x,z)
            if a in(0,w) or b in(0,l): B.s(x,y+1,z,'spruce_fence' if not(b==l and a==w//2) else 'spruce_fence_gate',**({} if not(b==l and a==w//2) else dict(facing='south',in_wall='false',open='false',powered='false'))); B.s(x,y+2,z,'spruce_fence') if a in(0,w) and b in(0,l) else None
            elif r.random()<.05: B.s(x,y+1,z,'hay_block')
    y=G(x0+2,z0+2); B.s(x0+2,y+1,z0+2,'water_cauldron',level='3'); art[z0-O[2]:z0-O[2]+l+1,x0-O[0]:x0-O[0]+w+1]=1; busy[z0-O[2]-2:z0-O[2]+l+3,x0-O[0]-2:x0-O[0]+w+3]=1; return 1
def granary(cx,cz,f='south'):
    """기둥 위 곳간"""
    p=near(cx,cz,4,3)
    if not p: return 0
    x,z=p; y=max(G(x+a,z+b) for a in range(-3,4) for b in range(-3,4)); q=Fr(B,x,y,z+3 if f=='south' else z,f)
    for u in range(-3,4):
        for v in range(0,6):
            a,b=q.w(u,v); [B.s(a,k,b,'air') for k in range(y+1,y+10)]
            if u in(-3,3) and v in(0,5): [B.s(a,k,b,'stripped_spruce_log',axis='y') for k in range(G(a,b)+1,y+3)]
            q.p(u,v,3,'spruce_planks')
            if u in(-3,3) or v in(0,5):
                for h in(4,5,6): q.p(u,v,h,'stripped_spruce_log' if u in(-3,3) and v in(0,5) else 'spruce_planks' if h!=5 else 'mud_bricks',**(dict(axis='y') if u in(-3,3) and v in(0,5) else {}))
            elif r.random()<.45 and (u,v) not in((0,1),(0,2),(0,3)): q.p(u,v,4,'hay_block')
    for h in(4,5): q.p(0,0,h,'air')
    for k in range(5):
        for v in range(-1,7): 
            for s_ in((-1,1) if k<4 else (0,)): 
                uu=s_*(4-k); q.p(uu,v,6+k if k else 6,'spruce_stairs',facing='left' if s_>0 else 'right') if k<4 else q.p(0,v,10,'spruce_slab')
        if k<3: [q.p(s_*(3-k-1),vv,7+k,'spruce_planks') for s_ in(-1,1) for vv in(0,5)]; [q.p(uu,vv,7+k,'spruce_planks') for uu in range(-(2-k),3-k) for vv in(0,5)]
    for uu in(-2,-1,0,1,2): q.p(uu,2,6,'stripped_spruce_log',axis='x')
    st=3
    for t in range(1,5): 
        a,b=q.w(0,-t); g=G(a,b); h=3-t+1; 
        if y+h>g and h>0: q.p(0,-t,h,'spruce_stairs',facing='back'); [B.s(a,k,b,'spruce_planks') for k in range(g+1,y+h)]
    q.p(0,2,5,'lantern',hanging='true'); seat.append((*q.w(0,1)[:1],y+4,q.w(0,1)[1])); art[z-O[2]-5:z-O[2]+9,x-O[0]-5:x-O[0]+6]=1; busy[z-O[2]-6:z-O[2]+10,x-O[0]-6:x-O[0]+7]=1; return 1
def stall3(x,z,f,c):
    if not free(x,z,3,2): return 0
    y=level(x,z,3); q=Fr(B,x,y,z,f)
    for a in(-2,2): [q.p(a,b,h,'spruce_fence') for b in(-1,2) for h in(1,2,3)]
    for a in range(-2,3): [q.p(a,b,4,c if a%2 else 'white_wool') for b in range(-1,3)]
    for a in(-1,0,1): q.p(a,-1,1,'spruce_slab',type='top')
    q.p(-1,2,1,'barrel',facing='up',open='false'); BE.append((*q.w(-1,2),)+()) if 0 else BE.append((q.w(-1,2)[0],y+1,q.w(-1,2)[1],'barrel')); q.p(1,2,1,['hay_block','white_wool','melon','pumpkin','orange_wool'][r.integers(5)]); q.p(0,0,3,'lantern',hanging='true'); art[z-O[2]-3:z-O[2]+4,x-O[0]-3:x-O[0]+4]=1; busy[z-O[2]-4:z-O[2]+5,x-O[0]-4:x-O[0]+5]=1; return 1
def windtree(x,z,sz):
    """바람에 누운 나무: 줄기가 동남동으로 휘고 잎은 뒤로 날림"""
    dx,dz=np.cos(al),np.sin(al); px,pz,py=float(x),float(z),G(x,z)+1; q=[]; L_=8+sz*3
    for t in range(L_*2):
        f=t/(L_*2); q.append((round(px),round(py),round(pz))); s=.5; py+=s*(1.0-.72*f); px+=dx*s*(.25+1.75*f); pz+=dz*s*(.25+1.75*f)
    q=list(dict.fromkeys(q)); prev=None
    for a,y,b in q:
        B.s(a,y,b,'oak_wood'); 
        if prev:
            pa,py_,pb=prev
            if pa!=a and (pb!=b or py_!=y): B.s(pa,y,b,'oak_wood') if py_==y else (B.s(a,py_,pb,'oak_wood'), B.s(a,py_,b,'oak_wood'))
            elif pb!=b and py_!=y: B.s(a,py_,b,'oak_wood')
        prev=(a,y,b)
    for a in(-1,1): 
        g=G(x+a,z); B.s(x+a,g+1,z,'oak_wood')
    lv=B.id('oak_leaves',distance='2')
    for f,R in((.62,2.3),(.8,2.9),(1.,2.7)):
        a,y,b=q[min(len(q)-1,int(f*(len(q)-1)))]
        for i in range(-4,11):
            for w in range(-4,5):
                for h in range(-1,3):
                    e=np.hypot(i/(2.7 if i>0 else .8),w)/R+abs(h-.3)*.55; X_,Z_=round(a+dx*i-dz*w),round(b+dz*i+dx*w)
                    if e<1+.22*r.standard_normal() and 0<=X_-O[0]<X and 0<=Z_-O[2]<Z and 0<y+h-O[1]<H and V[y+h-O[1],Z_-O[2],X_-O[0]]==AIR: V[y+h-O[1],Z_-O[2],X_-O[0]]=lv
    art[z-O[2],x-O[0]]=1
PL=dict(서=dict(camp=[(4500,1985,5,17),(4440,2050,4,15)],flag=[(4395,1846,'x',7),(4470,1850,'x',5)],cairn=[(4405,1870),(4560,1830)]),
 북서=dict(camp=[(4695,1412,4,15),(4740,1528,4,15)],flag=[(4655,1385,'x',4),(4745,1600,'x',5),(4700,1560,'z',4)],cairn=[(4640,1500)]),
 북동=dict(camp=[(5450,1470,5,17),(5385,1450,4,15)],flag=[(5430,1612,'x',5),(5305,1420,'z',4)],cairn=[],pen=[(5430,1590,15,11),(5360,1530,13,13)],gran=[(5450,1530),(5415,1555),(5470,1505)]),
 남동=dict(camp=[(5440,2085,4,16),(5400,2175,4,15)],flag=[(5478,2135,'x',5),(5495,1995,'z',4)],cairn=[(5530,2060)],pen=[(5505,2090,17,13),(5450,2215,15,15),(5330,2090,15,11)]),
 남=dict(camp=[(5075,2255,4,17),(5150,2200,4,15)],flag=[(4950,2145,'x',6),(5170,2290,'z',3)],cairn=[(4960,2190)],stall=[(5050,2160),(5064,2160),(5050,2176),(5064,2176),(5078,2164),(5036,2166)]),
 가운데=dict(camp=[],flag=[(4785,1955,'x',8),(5230,1885,'x',7),(4895,1640,'x',7)],cairn=[(4810,1870),(5210,1620)]))[n]
cp=[camp(*c) for c in PL['camp']]; cr=0
for c in PL['cairn']: p=near(*c,4,3); cr+=cairn(*p) if p else 0
pn=[pen(*q) for q in PL.get('pen',[])]; gr=[granary(*q) for q in PL.get('gran',[])]; st=0
for i,(x,z) in enumerate(PL.get('stall',[])):
    p=near(x,z,3,2,24); st+=stall3(*p,'south' if i%2 else 'north',W5[(i*2)%5]) if p else 0
if n=='북서':     # 회의 자리: 큰 천막 앞 돌 둘레와 깃대
    p=near(4735,1470,7,4)
    if p:
        x,z=p; y=level(x,z,6,'grass_block')
        for k in range(16):
            a=6.283*k/16; X_,Z_=round(x+5.4*np.cos(a)),round(z+5.4*np.sin(a)); B.s(X_,y+1,Z_,'spruce_stairs',facing=face(X_,Z_,2*X_-x,2*Z_-z)) if k%4 else [B.s(X_,y+h,Z_,'stripped_spruce_log',axis='y') if h<7 else B.s(X_,y+h,Z_,'red_wool') for h in range(1,9)]
        B.s(x,y,z,'cobblestone'); B.s(x,y+1,z,'campfire'); art[z-O[2]-7:z-O[2]+8,x-O[0]-7:x-O[0]+8]=1; busy[z-O[2]-8:z-O[2]+9,x-O[0]-8:x-O[0]+9]=1; print('회의 자리',p)
def flagsnear(x,z,ax,num):
    for q in range(0,60,4):
        for a in np.arange(0,6.28,.7):
            X0,Z0=int(x+q*np.cos(a)),int(z+q*np.sin(a)); P=[(X0+(8*i if ax=='x' else 0),Z0+(8*i if ax=='z' else 0)) for i in range(num+1)]
            if all(2<b-O[2]<Z-3 and 2<c-O[0]<X-3 and me[b-O[2],c-O[0]] and not art[b-O[2]-1:b-O[2]+2,c-O[0]-1:c-O[0]+2].any() and not tree[b-O[2]-1:b-O[2]+2,c-O[0]-1:c-O[0]+2].any() for c,b in P) and np.ptp([G(*p) for p in P])<=5: return flags(X0,Z0,ax,num)
    return 0
fl=sum(flagsnear(*f)>0 for f in PL['flag'])
# 누운 나무: 벼랑 끝에서 6~14칸 안, 바람 받는 쪽
dist=ND.distance_transform_edt(me); cand=np.argwhere((dist>5)&(dist<15)&~ND.binary_dilation(art|tree|road,iterations=5)); r.shuffle(cand); T=[]; want=9 if n=='가운데' else 5
for i,j in cand:
    if len(T)>=want: break
    if not(16<i<Z-22 and 16<j<X-24) or np.ptp(hg[i-1:i+2,j-1:j+2])>1 or any(np.hypot(i-a,j-b)<38 for a,b in T): continue
    windtree(j+O[0],i+O[2],int(r.integers(0,3))); T.append((i,j))
# 바람결 풀밭
b_=ND.gaussian_filter(r.standard_normal((300,500)),(2.4,3.5),mode='wrap'); b_/=b_.std(); wob=20*ns(40)+5*ns(12); q=b_[((v+wob)/2.0).astype(int)%300,(u/10).astype(int)%500]; q=ND.gaussian_filter(q,1.0); q/=q.std(); fw=ns(11); g=np.clip(hg-O[1],0,H-2); tp=NM[V[g,zz,xx]]; up=V[g+1,zz,xx]; ok=me&(tp=='grass_block')&(up==AIR)&~art; c0=(me&(tp=='grass_block')&~art); before=float((up!=AIR)[c0].mean()); R_=r.random((Z,X)); id_=B.id; TG=(B.id('tall_grass',half='lower'),B.id('tall_grass',half='upper'))
den=np.where(q>1.0,.86,np.where(q>.35,.55,np.where(q>-.5,.16,.03))); pk=ok&(R_<den); tall=pk&(q>.95)&(V[np.clip(g+2,0,H-1),zz,xx]==AIR)&(r.random((Z,X))<.6); FL=['azure_bluet','oxeye_daisy','cornflower','dandelion','allium']; kd=np.digitize(ns(30),[-.9,-.2,.4,1.0]); flw=ok&(fw>1.1)&(r.random((Z,X))<.3)
V[(g+1)[pk],zz[pk],xx[pk]]=id_('short_grass'); V[(g+1)[tall],zz[tall],xx[tall]]=TG[0]; V[(g+2)[tall],zz[tall],xx[tall]]=TG[1]
for k,f in enumerate(FL): m=flw&(kd==k)&~tall; V[(g+1)[m],zz[m],xx[m]]=id_(f)
# 큰 흙 자국 풀기: 남은 거친 흙 판을 잔디로 조금씩 메움
cd=me&(tp=='coarse_dirt')&~art; er=cd&(ns(5)>-.1); V[g[er],zz[er],xx[er]]=B.id('grass_block',snowy='false')
PD=ND.binary_dilation((V!=A).any(0)&art,iterations=4)&~(M['art'][sl]>0); nc=0
for _ in range(3):      # 터 사이에 남은 흙 턱을 깎음
    nn=Nm(V); so=nn.isin(['grass_block','dirt','coarse_dirt','stone','spruce_planks']); gh=np.where(so.any(0),H-1-np.argmax(so[::-1],0),0); lo=ND.median_filter(gh,5); m=PD&(gh>lo+1)&so[gh,zz,xx]&(V[np.clip(gh,0,H-1),zz,xx]!=B.id('spruce_planks'))
    for i,j in np.argwhere(m): V[lo[i,j]+1:gh[i,j]+4,i,j]=AIR; V[lo[i,j],i,j]=B.id('grass_block',snowy='false'); nc+=1
print('흙 턱 깎음',nc); V[:,(M['art'][sl]>0)&~road]=A[:,(M['art'][sl]>0)&~road]; ch=V!=A; a_=(connect(V,ch),support(V,ch),loose(V,V!=A,most=60)); D=V!=A; at0=M['art'][sl]>0; up=V[g+1,zz,xx]
print(n,'천막',cp,'돌탑',cr,'우리',pn,'곳간',gr,'노점',st,'깃발줄',fl,'나무',len(T),'덮개',round(before,2),'→',round(float((up!=AIR)[c0].mean()),2),'이음·받침·조각',a_,'바뀐 칸',int(D.sum()),'있던 것 건드림',int((D.any(0)&at0&~road).sum()))
if seat:
    s=seat[0]; W_,_=walk(V,(s[1]-O[1],s[2]-O[2],s[0]-O[0])); print('  천막·곳간 안',len(seat),'닿음',sum(bool((W_[y-O[1]:y-O[1]+2,z-O[2]-1:z-O[2]+2,x-O[0]-1:x-O[0]+2]>=0).any()) for x,y,z in seat))
json.dump(dict(be=[[int(q) if not isinstance(q,str) else q for q in b] for b in BE],seat=[[int(q) for q in s] for s in seat],tree=[[int(b)+O[0],int(a)+O[2]] for a,b in T]),open(f'_{n}.json','w')); save(f'안_{n}.npz',B); print('  ',round(time.time()-t0,1),'초')
