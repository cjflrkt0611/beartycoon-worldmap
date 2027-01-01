"""37-13 야영지 차리기(정본 읽기만). 방향 셋 가운데 가장 평평한 쪽으로 돌려 놓고, 사람·탈것·천막·모닥불·짐·남은것(다녀온 사람의 흔적)을 땅 높이에 맞춤 → 방랑자자리.json"""
from 공용 import *; import json,math; from 걷는땅 import walk; from 방랑자 import P,무리; from 방랑자모습 import 탐,높이; from multiprocessing import Pool
중심={1:(3508,89,2881),2:(1632,-12,2881),3:(4539,-10,3083),4:(1150,-13,1908),5:(4219,9,2005),6:(4153,15,1170),7:(2063,2,3922),8:(2807,-6,2118),9:(2984,-12,3748)}
사람칸=[(.5,3.2,0),(-2.5,.9,-35),(2.7,.3,40),(-1.3,-2.5,10),(1.7,-2.6,-20)]   # (오른쪽, 앞, 몸 돌림): 첫째가 길잡이
탈칸=[(5.6,2.6,-12),(-6.0,-1.6,28),(5.4,-3.6,70)]; 막=(0,-6.6); 짐=[(-4.3,-4.1,'barrel[facing=up]',.8),(-3.4,-4.5,'spruce_planks',.55),(3.3,-4.6,'hay_block',.8)]
# 남은 것: 다녀온 사람이 어떻게 됐는지 짐작하게 하는 물건. 난이도를 개수로 세게 하지 않음. (오른쪽, 앞, 'b'|'i', 무엇, 크기, 땅에서 띄움, 돌림, 눕힘)
def 자리나무(u,v): return [(u,v,'b','stripped_oak_log[axis=x]',(1.1,.42,.42),0,0,0)]   # 빈 앉을 자리
남은것={
1:[(-3.6,3.4,'b','yellow_wool',(1.6,.05,1.2),0,0,0),(-3.3,3.4,'i','minecraft:bread',.5,.09,20,1),(-3.9,3.6,'i','minecraft:apple',.4,.09,-30,1),(-3.7,3.0,'i','minecraft:cookie',.4,.09,60,1)],   # 소풍
2:[(-3.6,3.6,'b','white_wool',(.9,.18,1.9),0,0,0),(-3.6,3.0,'b','green_wool',(.96,.12,1.3),.14,0,0),(-2.4,4.1,'b','oak_log[axis=y]',(.6,.8,.6),0,0,0),(-2.4,4.5,'i','minecraft:arrow',.7,.5,0,0)],   # 낮잠 자리, 화살 맞은 그루터기
3:[(-3.6,3.6,'i','minecraft:leather_boots',.7,.3,25,0),(-4.3,3.2,'b','stripped_spruce_log[axis=x]',(1.5,.12,.12),0,0,0),(-4.3,3.6,'b','sand',(.7,.22,.7),0,0,0),(-2.9,4.2,'i','minecraft:glass_bottle',.5,.06,70,1)],   # 신발 한 짝, 부러진 지팡이
4:[(-3.7,3.6,'b','water_cauldron[level=3]',(.8,.7,.8),0,0,0),(-2.8,3.9,'b','coal_block',(.9,.16,.3),0,0,0),(-2.9,3.4,'b','coal_block',(.3,.12,.9),0,0,0),(-4.5,3.2,'b','white_wool',(.5,.1,.3),0,0,0),(-4.4,3.9,'i','minecraft:leather_chestplate',.7,.07,40,1)],   # 물통, 그을린 널, 붕대
5:[(-3.4,3.7,'b','brown_wool',(.6,.6,.5),0,0,0),(-4.1,3.5,'b','orange_wool',(.55,.5,.5),0,0,0),(-3.7,3.0,'b','light_gray_wool',(.6,.45,.5),0,0,0),(-2.7,4.2,'i','minecraft:lead',.7,.06,30,1),(-4.6,4.1,'i','minecraft:feather',.6,.06,-50,1)],   # 맡겨 둔 짐 셋(문 앞에서 돌아서면 찾아감), 밧줄
6:[*자리나무(-3.6,3.7),(-3.6,3.7,'b','snow_block',(1.1,.12,.42),.42,0,0),(-4.6,3.4,'b','note_block',(.5,.4,.3),0,0,0),(-4.6,3.4,'b','snow_block',(.5,.08,.3),.4,0,0),(-2.6,4.2,'i','minecraft:goat_horn',.6,.06,40,1)],   # 눈 쌓인 빈자리, 울리지 않는 악기
7:[*자리나무(-3.6,2.9),*[(-4.4+.75*i,4.0,'i','minecraft:leather_boots',.6,.27,0,0) for i in range(3)],(-3.6,2.9,'i','minecraft:bowl',.45,.45,0,1),(-4.9,3.0,'i','minecraft:book',.5,.06,25,1)],   # 가지런한 신발, 빈자리에 식은 그릇
8:[*자리나무(-3.7,2.9),*자리나무(-2.5,4.2),(-4.6,3.9,'b','lantern[hanging=false]',(1,1,1),0,0,0),(-3.7,2.9,'i','minecraft:leather_helmet',.5,.62,15,0)],   # 빈자리 둘, 밤새 켜 둔 등
9:[*자리나무(-3.7,2.9),*자리나무(-2.6,4.2),(-4.6,3.6,'b','barrel[facing=up]',(.6,.6,.6),0,0,0),(-4.6,3.6,'i','minecraft:leather_helmet',.5,.78,15,0),(-3.4,4.2,'i','minecraft:nautilus_shell',.5,.06,30,1),(-3.7,2.9,'i','minecraft:rabbit_stew',.45,.6,0,0)]}   # 선장 모자, 빈자리
def 길쪽(x,z):   # 예상 동선(38-0/동선.npz)에서 40칸 안 가장 붐비는 길의 가장 가까운 칸 쪽 방위(yaw)
    f=np.load('../38-0/동선.npz')['flow']; i,j=z//8,x//8; q=f[i-5:i+6,j-5:j+6]; c=np.argwhere(q>=q.max()*.4)-5; c=c[(c**2).sum(1)>0]; v=c[(c**2).sum(1).argmin()]; return math.degrees(math.atan2(-v[1],v[0]))
def lay(a):
    g,(X,Y,Z)=a; R=16; V=rdw(X-R,X+R,Z-R,Z+R,Y-10,Y+20); nm=np.array(io.REG.names).astype(str); air,sol,st,ok,L=walk(V,nm); air=air>0; st=(st>0)&(ok>0)
    bad=np.array([q.endswith(('_leaves','_log','ice')) or q in('campfire','fire','lava','magma_block','cactus','sweet_berry_bush') for q in nm]+[False])[V]
    def gr(x,z):   # 서는 높이
        i,j=int(math.floor(z))-Z+R,int(math.floor(x))-X+R; c=[k for k in range(1,28) if st[k,i,j] and not bad[k-1,i,j] and abs(k-10)<=3]
        return min(c,key=lambda k:abs(k-10))+Y-10 if c else None
    def gm(x,z,e=.38):   # 발이 턱에 걸치면 높은 쪽
        q=[v for v in (gr(x+a,z+b) for a in(-e,e) for b in(-e,e)) if v is not None]; return (max(q),max(q)-min(q)) if len(q)==4 else (Y,9)
    sz=무리[g-1][5]; n=sum(p[0]==g for p in P); who=[p[2] for p in P if p[0]==g]; ride={탐[f'탈것{g}_{j}']:j for j in range(len(sz)) if f'탈것{g}_{j}' in 탐}; best=None; 길=길쪽(X,Z)
    for t in range(0,360,15):
        r=math.radians(t); f=(-math.sin(r),math.cos(r)); rt=(-math.cos(r),-math.sin(r)); at=lambda u,v,rt=rt,f=f:(X+.5+rt[0]*u+f[0]*v,Z+.5+rt[1]*u+f[1]*v)   # yaw t 앞 f, 오른쪽 rt
        pts=[at(*c[:2]) for c in 사람칸[:n]]+[at(c[0]+du,c[1]+dv) for c in 탈칸[:len(sz)] for du in(-.8,0,.8) for dv in(-1,0,1)]+[at(막[0]+a,막[1]+b) for a in(-1.6,0,1.6) for b in(-1.2,1.2)]+[at(*q[:2]) for q in 남은것[g]]+[at(0,0)]+[at(*b[:2]) for b in 짐]+[at(u,v) for u in(-3,0,3) for v in(5,7,9,11)]
        h=[gr(*q) for q in pts]; miss=sum(q is None for q in h); hh=[abs(q-Y) for q in h if q is not None]; s=miss*3+sum(hh)+max(hh)*2+sum(gm(*at(*c[:2]))[1]*4+abs(gm(*at(*c[:2]))[0]-Y)*2 for c in 사람칸[:n])+sum(gm(*at(*c[:2]),.8)[1]*4 for c in 탈칸[:len(sz)])
        s+=5*(1-math.cos(math.radians(t-길)))
        if best is None or s<best[0]: best=(s,t,at,miss,max(hh))
    s,t,at,miss,mx=best; W=lambda a:(a+180)%360-180; g_=lambda x,z:(lambda q:Y if q is None else q)(gr(x,z)); 사,탈,소={},{},[]; vx,vz=at(1.2,9.4); view=[math.floor(vx)+.5,0,math.floor(vz)+.5]; view[1]=g_(view[0],view[2])
    for j,(kd,kw,w) in enumerate(sz): x,z=at(*탈칸[j][:2]); 탈[f'탈것{g}_{j}']=[x,gm(x,z,.6)[0],z,W(t+탈칸[j][2])]
    slot=0
    for k in who:
        if k in ride: q=f'탈것{g}_{ride[k]}'; x,y,z,yw=탈[q]; r=math.radians(yw); b=.12; 사[k]=[x+math.sin(r)*b,round(y+높이(q),3),z-math.cos(r)*b,yw]
        else: u,v,d=사람칸[slot]; slot+=1; x,z=at(u,v); 사[k]=[x,gm(x,z)[0],z,W(t+d)]
        사[k].append(view)
    B=lambda b,x,z,s,dy=0.: 소.append(['b',b,x-s[0]/2,g_(x,z)+dy,z-s[2]/2,list(s),0])
    B('campfire[lit=true]',*at(0,0),(1,1,1))
    tx,tz=at(*막); y0=max(g_(*at(막[0]+a,막[1]+b)) for a in(-1.5,1.5) for b in(-1.2,1.2)); ax=round(t/90)%2==0   # 천막: 계단꼴 천 다섯 겹(무리 색 청록에 노란 띠), 앞이 모닥불 쪽
    bx=lambda b,u,v,y,wu,h,wv: 소.append(['b',b,tx+(rt_[0]*u+f_[0]*v)-(wu if ax else wv)/2,y,tz+(rt_[1]*u+f_[1]*v)-(wv if ax else wu)/2,[wu if ax else wv,h,wv if ax else wu],0])
    q=math.radians(round(t/90)*90); f_=(-math.sin(q),math.cos(q)); rt_=(-math.cos(q),-math.sin(q))
    for n_,(wd,h) in enumerate(((3.4,.5),(2.8,.5),(2.1,.5),(1.4,.5),(.6,.35))): bx('yellow_wool' if n_==3 else 'cyan_wool',0,0,y0+.5*n_,wd,h,2.8+.02*n_)
    bx('brown_wool',0,1.42,y0,1.1,1.45,.08); bx('stripped_spruce_log',0,1.46,y0,.12,2.7,.12)
    for u,v,k_,b,s_,dy,yw,lie in 남은것[g]:
        x,z=at(u,v)
        if k_=='b': B(b,x,z,s_,dy)
        else: 소.append(['i',b,x,g_(x,z)+dy,z,s_,W(t+yw),lie])
    for u,v,b,s_ in 짐: B(b,*at(u,v),(s_,s_,s_))
    return g,사,탈,소,(t,miss,mx,round(s,1),(X,Y,Z))
if __name__=='__main__':
    O=dict(사람={},탈것={},소품={})
    후보={}
    with Pool(5) as p:
        best_={}
        for r_ in p.imap(lay,[(g,(x+a,y,z+b)) for g,c in 중심.items() for x,y,z in 후보.get(g,[c]) for a in(-3,0,3) for b in(-3,0,3)]):
            if r_[0] not in best_ or r_[4][3]<best_[r_[0]][4][3]: best_[r_[0]]=r_
        for g,a,b,c,i in best_.values(): O['사람'].update(a); O['탈것'].update(b); O['소품'][str(g)]=c; print(g,무리[g-1][0],'방향·빈 칸·높이 차',i,'소품',len(c))
    json.dump(O,open('방랑자자리.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
