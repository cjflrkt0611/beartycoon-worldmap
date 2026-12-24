"""사당 3~20호: 방(room<N>)과 장치(cmd<N>). 판은 판/<N>.json(퍼즐판.py). 방 좌표는 도착 자리 기준, 단계마다 (a,e)=방의 첫 z, 끝 z, 푸른 문은 e+2"""
import json,math; from pathlib import Path; from 사당방 import *
HERE=Path(__file__).resolve().parent; J=lambda k: json.load(open(HERE/f'판/{k}.json',encoding='utf8')); D4=[(0,1),(1,0),(0,-1),(-1,0)]; ROT=lambda m,k=1:((m<<k)|(m>>(4-k)))&15
NAME={3:'다섯 불꽃',4:'식은 용암 길',5:'거울 방',6:'모래시계',7:'저울',8:'숨은 바람길',9:'번개 잇기',10:'별자리 세기',11:'얼음 미끄럼',12:'얼음덩이 밀기',13:'물 높이',14:'구슬 길',15:'돌아가는 미로',16:'노래하는 나무',17:'버섯 등불',18:'쌍둥이 방',19:'흩어진 그림',20:'한 번만 밟는 다리'}
HOW={3:'벽의 글귀로 차례를 알아내 화로 다섯을 켜세요',4:'굳었다 녹는 발판의 박자를 보고 건너세요',5:'거울을 돌려 빛줄기가 보석을 모두 지나게 하세요',6:'늦게 닫히는 문들을 알맞은 차례로 눌러 통과하세요',7:'추를 모두 나눠 올려 양쪽 무게를 맞추세요',8:'지도를 외워 보이지 않는 바람을 타고 건너세요',9:'바닥판을 돌려 모든 판에 번개를 흘리세요',10:'천장의 별자리를 세어 다이얼을 맞추세요',11:'멈출 곳을 골라 미끄러지며 출구로 가세요',12:'얼음덩이를 밀어 표시된 자리를 모두 채우세요',13:'물을 옮겨 담아 표시된 높이를 맞추세요',14:'길판을 돌려 구슬을 구멍까지 보내세요',15:'색 발판으로 벽을 돌리며 미로를 빠져나가세요',16:'나무가 들려준 가락을 그대로 따라 치세요',17:'등을 모두 켜세요. 누르면 옆 등까지 바뀝니다',18:'왼쪽 무늬를 기억해 오른쪽에 똑같이 만드세요',19:'흩어진 조각이 하나의 그림으로 보이는 자리를 찾으세요',20:'모든 판을 한 번씩만 밟고 건너세요'}
THEME={3:('orange','smooth_red_sandstone','chiseled_red_sandstone','polished_blackstone_bricks'),4:('orange','smooth_red_sandstone','chiseled_red_sandstone','polished_blackstone_bricks'),5:('yellow','smooth_sandstone','chiseled_sandstone','cut_sandstone'),6:('yellow','smooth_sandstone','chiseled_sandstone','cut_sandstone'),7:('yellow','smooth_red_sandstone','chiseled_red_sandstone','cut_red_sandstone'),8:('white','smooth_quartz','chiseled_quartz_block','polished_diorite'),9:('cyan','cut_copper','chiseled_copper','deepslate_bricks'),10:('purple','amethyst_block','chiseled_deepslate','smooth_basalt'),11:('light_blue','snow_block','chiseled_quartz_block','polished_diorite'),12:('light_blue','snow_block','chiseled_quartz_block','polished_andesite'),13:('light_blue','prismarine_bricks','dark_prismarine','polished_tuff'),14:('pink','smooth_quartz','chiseled_quartz_block','polished_diorite'),15:('lime','moss_block','chiseled_stone_bricks','mossy_stone_bricks'),16:('lime','stripped_oak_wood','chiseled_stone_bricks','mossy_stone_bricks'),17:('magenta','mushroom_stem','chiseled_stone_bricks','mossy_cobblestone'),18:('light_blue','smooth_sandstone','chiseled_sandstone','stone_bricks'),19:('green','mud_bricks','chiseled_tuff_bricks','tuff_bricks'),20:('green','mud_bricks','chiseled_tuff_bricks','tuff_bricks')}
if 'chiseled_copper': THEME[9]=('cyan','waxed_cut_copper','waxed_chiseled_copper','deepslate_bricks')
def chain(sz,pre=3,post=3):          # sz: (반폭,깊이,높이,바닥y). 바닥y<0 이면 pre..post 사이를 파냄
    z=18; st=[]
    for w,d,h,y0 in sz: st.append((z,z+d-1)); z+=d+4
    za=z; m=Room(za+18,y0=min(-3,min(q[3] for q in sz)-3)); m.carve(11,-10,10,14); m.carve(3,11,17,7)
    for k,((w,d,h,y0),(a,e)) in enumerate(zip(sz,st)):
        m.carve(w,a,e,h); m.carve(2,e+1,e+4,5)
        if y0<0: m.carve(w,a+pre,e-post,h,y0)
    m.carve(12,za,za+17,16); m.dress(); arrive(m); x,y,z,ax=m.x,m.y,m.z,m.ax
    for w_,(a,e) in zip(sz,st): m.f((ax<2)&(z==e+2)&(y>=0)&(y<5),blue); m.f((ax<3)&(z==e)&(y==5)&~m.A,trim); lights(m,[(0,3,e+1),(0,3,e+4)],12)
    altar(m,za+1); lights(m,[(0,5,13),(0,3,za+6)]+[(s,2,za+k) for s in(-10,9) for k in(1,6,11,16)]+[(s,8,za+9) for s in(-4,3)]+[(s,5,k) for s in(-9,8) for k in(-6,4)])
    for s in(-1,1): stars(m,s,[(4,3),(7,6),(5,9),(9,11)],11); stars(m,s,[(-9,4),(-5,7),(-8,10)],11)
    m.st,m.za,m.sz,m.fall,m.back=st,za,sz,-6,None; return m
def 밝기(V):
    import re; K=io.REG.keys; lv=np.zeros(V.shape,int); tr=np.zeros(V.shape,bool)
    for i in np.unique(V):
        k=K[i]; n=k.split('[')[0].split(':')[-1]; q=V==i
        if n=='light': lv[q]=int(re.search('level[^0-9]*([0-9]+)',k)[1])
        elif any(t in n for t in('froglight','sea_lantern','shroomlight','lava','lantern')): lv[q]=15
        if n in('air','light','water','lantern') or 'glass' in n: tr|=q
    for _ in range(14):
        b=lv.copy()
        for ax in range(3):
            for d in(1,-1): b=np.maximum(b,np.roll(lv,d,ax)-1)
        lv=np.where(tr,np.maximum(lv,b),lv)
    return lv
def 밝히기(m):          # 설 수 있는 바닥이 8 아래면 그 위 네 칸에 보이지 않는 빛
    K=np.array([k.split('[')[0].split(':')[-1] for k in io.REG.keys]); LT=B('light',level='14',waterlogged='false')
    for _ in range(14):
        N=K[m.V]; op=np.isin(N,('air','light')); Y=m.Y0; dark=[]; lv=밝기(m.V)
        for y in(Y,Y+1,Y+2): dark+=[(y,z,x) for z,x in np.argwhere(op[y]&op[y+1]&~op[y-1]&(lv[y]<8))]
        if not dark: return
        put=[]
        for c in sorted(dark,key=lambda c:lv[c]):
            if all(abs(c[1]-q[1])+abs(c[2]-q[2])>6 for q in put):
                for h in(4,3,5):
                    if c[0]+h<len(m.V) and N[c[0]+h,c[1],c[2]]=='air' and m.A[c[0]+h,c[1],c[2]]: m.V[c[0]+h,c[1],c[2]]=LT; m.on[c[0]+h,c[1],c[2]]=True; put.append(c); break
        if not put: return
def fin(m,s,ly=4,extra=()):          # 빛을 고루 놓고 지역 색을 입힘
    for (w,d,h,y0),(a,e) in zip(m.sz,m.st):
        for yy in {ly,min(h-2,8)}|({y0+4} if y0<-6 else set()):
            for zz in range(a+1,e+1,4):
                for xx in range(0,int(w),4):
                    for X in(xx,-xx-1):
                        if m.V[yy+m.Y0,zz+12,X+15]==AIR and m.A[yy+m.Y0,zz+12,X+15]: m.p(X,yy,zz,B('light',level='13',waterlogged='false'))
    g,p1,p2,wl=THEME[s]; V=m.V; keep=getattr(m,'keep',np.zeros(V.shape,bool)); sw=[(blue,R(g+'_stained_glass')),(sand,R(p1)),(R('chiseled_sandstone'),R(p2)),(R('smooth_basalt'),R(wl)),(R('cyan_stained_glass'),R(g+'_stained_glass'))]; V0=V.copy()
    for a,b in sw: V[(V0==a)&~keep]=b
    밝히기(m)
    return m
def resetpad(m,k):
    (w,d,h,y0),(a,e)=m.sz[k],m.st[k]; X=int(w)-3; m.f((m.x>=X)&(m.x<=X+1)&(m.z>=a)&(m.z<=a+1)&(m.y==-1),R('yellow_concrete')); m.rs=getattr(m,'rs',{}); m.rs[k+1]=(X+1,a+1)
n_=lambda v:'~' if v==0 else '~'+(f'{v:.4f}'.rstrip('0').rstrip('.'))
def pos(x,y,z): return f'{n_(x)} {n_(y)} {n_(z)}'
def fillc(x0,y0,z0,x1,y1,z1,b,rep=''): return f'fill {pos(x0,y0,z0)} {pos(x1,y1,z1)} minecraft:{b}'+(f' replace minecraft:{rep}' if rep else '')
class C:
    """명령 짓는 도우미. 모든 함수는 알맹이 표식(bt_core)이 도착 자리에서 실행"""
    def __init__(c,s,m,w,fn,tx,tell,label,A,CORE): c.s,c.m,c.w,c.fn,c.tx,c.tell,c.label,c.A,c.CORE=s,m,w,fn,tx,tell,label,A,CORE; c.near=A('distance=..110'); c.T=[]; c.nt=0
    S=staticmethod(lambda o,v:f'scoreboard players set @s {o} {v}'); IF=staticmethod(lambda o,v,r:f'execute if score @s {o} matches {v} run {r}')
    def f(c,n): return c.fn(f's{c.s}/{n}')
    def W(c,n,*L): c.w(f's{c.s}/{n}',*L)
    def q(c,st,i,x,y,z,wd,h,tags='',**sc):          # 누르는 자리
        return [f'summon minecraft:interaction {pos(x,y,z)} {{width:{wd}f,height:{h}f,response:1b,Tags:["bt_q","q{c.s}","g{st}","i{i}","new"{"".join(chr(44)+chr(34)+t+chr(34) for t in tags.split())}]}}']+c.sc(dict(bt_i=i,bt_sg=st,**sc))
    def k(c,st,i,x,y,z,tags='',**sc): return [f'summon minecraft:marker {pos(x,y,z)} {{Tags:["k{c.s}","g{st}","i{i}","new"{"".join(chr(44)+chr(34)+t+chr(34) for t in tags.split())}]}}']+c.sc(dict(bt_i=i,**sc))
    def sc(c,d): return [f'scoreboard players set @e[tag=new,distance=..115,limit=1] {o} {v}' for o,v in d.items()]+['tag @e[tag=new,distance=..115] remove new']
    def E(c,st,e='',t='q'): return f'@e[type=minecraft:{"interaction" if t=="q" else "marker"},tag={t}{c.s},tag=g{st}{","+e if e else ""},distance=..115]'
    def snd(c,s,p=1,v=.8): return f'execute as {c.near} at @s run playsound minecraft:{s} block @s ~ ~ ~ {v} {p}'
    def say(c,n,t,col='red',snd=None): c.w(f'say/{n}','title @s actionbar '+c.tx(t,col),*([f'playsound minecraft:{snd} block @s ~ ~ ~ .8 1'] if snd else [])); return f'execute as {c.near} at @s run '+c.fn(f'say/{n}')
    def done(c,st,*ex):          # 단계 끝: 푸른 문 열기
        e=c.m.st[st-1][1]; last=st==len(c.m.st); c.W(f'done{st}',f'execute as {c.CORE} at @s run '+c.f(f'dn{st}')); c.W(f'dn{st}',c.S('bt_st',st+1),*ex,f'kill @e[type=minecraft:interaction,tag=q{c.s},tag=g{st},distance=..115]',fillc(-2,0,e+2,1,4,e+2,'air'),c.tell(f'd{c.s}_{st}','풀렸습니다','제단으로 가 빛판에 서세요' if last else '문이 열렸습니다. 다음 방으로','gold','minecraft:block.end_portal_frame.fill')); return c.f(f'done{st}')
    def reach(c,st,z,*ex): return f'execute if score @s bt_st matches {st} positioned {pos(-15,0,z)} if entity {c.A("dx=29,dy=3,dz=2")} run '+c.done(st,*ex)
    def rule(c,st,t,y=6.4,sc=1.2): return c.label(t,0,y,c.m.st[st-1][1]+.4,'white',sc)
# ───────── 3 다섯 불꽃
XB=[8,4,0,-4,-8]; WOOL=['red_wool','blue_wool','white_wool','lime_wool','purple_wool']
def room3():
    m=chain([(12,14,10,0)]*3)
    for a,e in m.st:
        for c,b in zip(XB,WOOL):
            q=(m.x>=c-1)&(m.x<=c)&(m.z>=a+6)&(m.z<=a+7); m.f(q&(m.y==0),R(b)); m.f(q&(m.y==1),B('campfire',facing='north',lit='false',signal_fire='false',waterlogged='false'))
    return fin(m,3)
def cmd3(c,m):
    D=J(3); st=[]; cf=lambda v:f'fill ~-1 ~1 ~-1 ~ ~1 ~ minecraft:campfire[facing=north,lit={v}]'
    for k,d in enumerate(D,1):
        a,e=m.st[k-1]
        for i,x in enumerate(XB): st+=c.q(k,i,x,0,a+7,2.1,1.6,bt_a=d['차례'][i],bt_v=-1); st.append(c.label(('붉은 불','푸른 불','흰 불','초록 불','보라 불')[i],x,2.5,a+7,('red','blue','white','green','light_purple')[i],.8))
        n=len(d['글']); xs=[(n-1)*2.6-5.2*i for i in range(n)]
        for i,(x,t) in enumerate(zip(xs,d['글'])): st.append(c.label(t,x,3.6+(i%2)*1.1,e-.6,'yellow',.95))
        st.append(c.rule(k,('글귀가 모두 맞는 차례로 화로를 켜세요\n다섯을 다 켜야 맞았는지 알 수 있습니다','글귀가 모두 맞는 차례는 하나뿐입니다','이 방의 글귀 다섯 가운데 하나는 거짓입니다')[k-1],6.6,1.3))
        c.W(f'chk{k}',f'scoreboard players set #bad bt_s 0',f'execute as {c.E(k)} unless score @s bt_v = @s bt_a run scoreboard players set #bad bt_s 1','execute if score #bad bt_s matches 0 run return run '+c.done(k,c.S('bt_n',0)),c.S('bt_n',0),f'execute as {c.E(k)} at @s run '+c.f('off'),c.say('f_bad','차례가 다릅니다. 불이 모두 꺼졌습니다','red','block.fire.extinguish'))
    c.W('off',c.S('bt_v',-1),cf('false')); c.W('click','execute if score @s bt_v matches 0.. run return 0',f'scoreboard players operation @s bt_v = {c.CORE} bt_n',f'scoreboard players add {c.CORE} bt_n 1',cf('true'),'playsound minecraft:item.flintandsteel.use block @a[distance=..24] ~ ~ ~ 1 1',*[f'execute if entity @s[tag=g{k}] as {c.CORE} at @s if score @s bt_n matches 5 run return run '+c.f(f'chk{k}') for k in(1,2,3)])
    return st+[f'scoreboard players set {c.CORE} bt_n 0']
# ───────── 4 식은 용암 길
LX=[-6,-2,2,6]
def room4():
    D=J(4); m=chain([(9,4*len(d['무리'])+8,10,-7) for d in D]); 
    for a,e in m.st: m.f(m.A&(m.z>=a+3)&(m.z<=e-3)&(m.y<=-5),B('lava',level='0'))
    m.fall=-3; return fin(m,4)
def cmd4(c,m):
    D=J(4); st=[c.S('bt_t',0).replace('@s',c.CORE)]; core=['scoreboard players add @s bt_t 1',c.IF('bt_t','80..',c.S('bt_t',0))]
    for k,d in enumerate(D,1):
        a,e=m.st[k-1]
        for g in range(4):
            T=[(LX[i],a+5+4*r) for r,row in enumerate(d['무리']) for i,v in enumerate(row) if v==g]
            for n,b in(('on','polished_blackstone'),('wa','magma_block'),('no','air')): c.W(f'{n}{k}_{g}',*[fillc(x-1,-1,z,x,-1,z+1,b) for x,z in T])
            for n,t in(('on',g*20),('wa',g*20+30),('no',(g*20+40)%80)): core.append(f'execute if score @s bt_st matches {k} if score @s bt_t matches {t} run '+c.f(f'{n}{k}_{g}'))
        core.append(c.reach(k,e-2,*[fillc(LX[i]-1,-1,a+5+4*r,LX[i],-1,a+6+4*r,'polished_blackstone') for r in range(len(d['무리'])) for i in range(4)]))
        st.append(c.rule(k,('발판은 2초 굳고 2초 녹습니다\n붉게 달아오르면 곧 녹습니다','앞으로만 갈 수는 없습니다. 옆과 뒤도 보세요')[k-1]))
    c.W('core2',*core); c.W('feet2','effect give @s minecraft:fire_resistance 3 0 true'); return st
# ───────── 5 거울 방
def room5():
    D=J(5); m=chain([(8 if d['W']==5 else 12,3*d['H']+4,9,0) for d in D]); m.pt=[]
    for d,(a,e) in zip(D,m.st):
        P=lambda c,a=a,W=d['W']:(3*c[0]-3*(W-1)//2,a+3+3*c[1]); m.pt.append(P); p,t,cu,ex=R('polished_tuff'),R('chiseled_tuff_bricks'),R('waxed_cut_copper'),R('waxed_oxidized_cut_copper')
        for c,o in zip(d['거울'],d['처음']): X,Z=P(c); m.p(X,0,Z,p); m.p(X,1,Z,(cu,ex)[o])
        for c in d['보석']: X,Z=P(c); m.p(X,0,Z,p); m.p(X,1,Z,t); m.p(X,2,Z,R('amethyst_block'))
        for c in d['벽']: X,Z=P(c); [m.p(X,y,Z,R('deepslate_bricks')) for y in range(4)]
        X=3*(d['W']//2)-3*(d['W']-1)//2; m.p(X,0,a,p); m.p(X,1,a,p); m.p(X,2,a,R('verdant_froglight',axis='y')); d['샘x']=X
    m.D=D; return fin(m,5,4)
def mir(o):          # 거울 판의 변환(대각선으로 선 얇은 판)
    t=math.radians(-45 if o==0 else 45); hx,hz=.68,.05; X=math.cos(t)*hx+math.sin(t)*hz; Z=-math.sin(t)*hx+math.cos(t)*hz; f=lambda v:f'{v:.4f}f'
    return f'transformation:{{left_rotation:[0f,{f(math.sin(t/2))},0f,{f(math.cos(t/2))}],right_rotation:[0f,0f,0f,1f],translation:[{f(-X)},0f,{f(-Z)}],scale:[1.36f,.95f,.1f]}}'
def cmd5(c,m):
    st=[]; TA,TB=[1,0,3,2],[3,2,1,0]; F=['south','east','north','west']
    for d in range(4):
        dx,dz=D4[d]; nx=lambda q:f'positioned ~{D4[q][0]} ~ ~{D4[q][1]} run return run '+c.f(f'b{q}')
        c.W(f'b{d}','execute if block ~ ~-1 ~ minecraft:waxed_cut_copper '+nx(TA[d]),'execute if block ~ ~-1 ~ minecraft:waxed_oxidized_cut_copper '+nx(TB[d]),'execute if block ~ ~ ~ minecraft:amethyst_block run setblock ~ ~ ~ minecraft:sea_lantern','execute if block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:end_rod[facing=%s]'%F[d],'execute unless block ~ ~ ~ minecraft:end_rod unless block ~ ~ ~ minecraft:sea_lantern run return 0',f'execute positioned ~{dx} ~ ~{dz} run '+c.f(f'b{d}'))
    c.W('click','execute store success score #o bt_s if block ~ ~1 ~ minecraft:waxed_cut_copper','execute if score #o bt_s matches 1 run setblock ~ ~1 ~ minecraft:waxed_oxidized_cut_copper','execute if score #o bt_s matches 0 run setblock ~ ~1 ~ minecraft:waxed_cut_copper',*[f'execute if score #o bt_s matches {1-o} positioned ~ ~2 ~ as @e[type=minecraft:block_display,tag=mr,distance=..0.6] run data merge entity @s {{start_interpolation:0,interpolation_duration:4,{mir(o)}}}' for o in(0,1)],'playsound minecraft:block.copper_grate.place block @a[distance=..20] ~ ~ ~ 1 1.3',*[f'execute if entity @s[tag=g{k}] as {c.CORE} at @s run return run '+c.f(f'tr{k}') for k in(1,2)])
    for k,(d,(a,e),P) in enumerate(zip(m.D,m.st,m.pt),1):
        w=int(m.sz[k-1][0])
        for i,(q,o) in enumerate(zip(d['거울'],d['처음'])): X,Z=P(q); st+=c.q(k,i,X+.5,0,Z+.5,1.06,3); st.append(f'summon minecraft:block_display {pos(X+.5,2.02,Z+.5)} {{Tags:["mr"],block_state:{{Name:"minecraft:light_blue_stained_glass"}},brightness:{{sky:15,block:15}},{mir(o)}}}')
        gem=' '.join(f'if block {pos(P(q)[0],2,P(q)[1])} minecraft:sea_lantern' for q in d['보석']); X=d['샘x']
        c.W(f'tr{k}',fillc(-w,2,a,w-1,2,e,'air','end_rod'),fillc(-w,2,a,w-1,2,e,'amethyst_block','sea_lantern'),f'execute positioned {pos(X+.5,2.5,a+1.5)} run '+c.f('b0'),f'execute {gem} run '+c.done(k)); st+=[f'execute as {c.CORE} at @s run '+c.f(f'tr{k}'),c.rule(k,('거울을 누르면 돌아갑니다\n빛줄기 하나가 보석을 모두 지나야 합니다','기둥은 빛을 막습니다. 끝에서부터 거꾸로 따라가 보세요')[k-1])]
    return st
# ───────── 6 모래시계
GC=['orange','lime','light_blue','magenta','white']
def room6():
    D=J(6); m=chain([(11,14+2*len(d['발판']),9,0) for d in D]); 
    for k,(d,(a,e)) in enumerate(zip(D,m.st)):
        out=(m.z>=a+12)&(m.z<=e)&(m.ax>=2)&(m.ax<11.6)&(m.y>=0)&(m.y<9.5); m.f(out&m.A,R('smooth_basalt')); m.f((m.z>=a+12)&(m.z<=e)&(m.ax<2)&(m.y>=5)&m.A,R('smooth_basalt')); m.A&=~((m.z>=a+12)&(m.z<=e)&((m.ax>=2)|(m.y>=5)))
        lights(m,[(0,4,zz) for zz in range(a+12,e+1,2)],12)
        for i,((px,pz),g) in enumerate(zip(d['발판'],d['문'])):
            m.f((np.abs(m.x-px)<=1)&(np.abs(m.z-a-pz)<=1)&(m.y==-1),R(GC[i]+'_wool')); m.p(px,-1,a+pz,R('gold_block')); m.f((m.ax<2)&(m.y>=0)&(m.y<4)&(m.z==a+13+2*g),R(GC[i]+'_stained_glass'))
        m.keep=getattr(m,'keep',np.zeros(m.V.shape,bool))|((m.z>=a+12)&(m.z<=e)&(m.ax<2)&(m.y>=0)&(m.y<5))
    m.D=D; return fin(m,6,5)
def cmd6(c,m):
    st=[]; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        for i,((px,pz),g,t) in enumerate(zip(d['발판'],d['문'],d['틱'])):
            st+=c.k(k,i,px+.5,0,a+pz+.5,'pad',bt_a=t,bt_v=0); Z=a+13+2*g; st.append(c.label(f'{t/20:.0f}초',px+.5,1.9,a+pz+.5,{'orange':'gold','lime':'green','light_blue':'aqua','magenta':'light_purple','white':'white'}[GC[i]],1.1))
            c.W(f'o{k}_{i}',fillc(-2,0,Z,1,3,Z,'air')); c.W(f'c{k}_{i}',fillc(-2,0,Z,1,3,Z,GC[i]+'_stained_glass'),c.snd('block.iron_door.close',1.2,.6))
            c.W(f'p{k}_{i}',f'execute if score @s bt_v matches 0 as {c.CORE} at @s run '+c.f(f'o{k}_{i}'),'execute if score @s bt_v matches 0 run playsound minecraft:block.iron_door.open block @a[distance=..30] ~ ~ ~ 1 1.4','scoreboard players operation @s bt_v = @s bt_a',f'fill ~ ~3 ~ ~ ~{3+min((t-1)//40,4)} ~ minecraft:{GC[i]}_wool')
        core.append(f'execute if score @s bt_st matches {k} as {c.E(k,"scores={bt_v=1..}","k")} at @s run '+c.f(f'tk{k}')); c.W(f'tk{k}','scoreboard players remove @s bt_v 1',*[f'execute if score @s bt_v matches {40*L} run setblock ~ ~{3+L} ~ minecraft:air' for L in range(5)],'execute if score @s bt_v matches 1..60 if score #clock bt_s matches 0 run playsound minecraft:block.note_block.hat block @a[distance=..40] ~ ~ ~ 1 1.8',*[f'execute if score @s bt_v matches 0 if entity @s[tag=i{i}] as {c.CORE} at @s run '+c.f(f'c{k}_{i}') for i in range(len(d['발판']))])
        Zs=sorted(a+13+2*g for g in d['문']); GL=dict((a+13+2*g,GC[i]) for i,g in enumerate(d['문'])); core+=[f'execute if score @s bt_st matches {k} if block {pos(0,0,p)} minecraft:{GL[p]}_stained_glass if block {pos(0,0,q)} minecraft:{GL[q]}_stained_glass positioned {pos(-3,0,p+.4)} as {c.A(f"dx=5,dy=3,dz={n_(q-p-.8)[1:]}")} at @s run '+c.f(f'cut{k}') for u,p in enumerate(Zs) for q in Zs[u+1:]]; c.W(f'cut{k}',f'execute at {c.CORE} run tp @s {pos(0,0,a+1.5)} 0 0','title @s actionbar '+c.tx('문 사이에 갇혀 방 앞으로 돌아왔습니다','yellow'),'playsound minecraft:block.beacon.deactivate block @s ~ ~ ~ .5 1.4')
        core.append(c.reach(k,e-.2,*[c.f(f'o{k}_{i}') for i in range(len(d['발판']))])); st.append(c.label(('색 발판에서 내려오면 같은 색 문이 닫히기까지\n적힌 시간이 흐릅니다. 모두 열린 채로 지나가세요','어느 발판을 마지막에 밟아야 할까요?','달리는 길까지 미리 정해 두세요')[k-1],0,6.4,a+11.5,'white',1.2))
    c.W('feet2',*[f'execute if score {c.CORE} bt_st matches {k} if block ~ ~-1 ~ #minecraft:wool as @e[type=minecraft:marker,tag=k6,tag=pad,tag=g{k},distance=..2.3,limit=1,sort=nearest] at @s run '+c.f(f'pr{k}') for k in(1,2,3)],*[f'execute if score {c.CORE} bt_st matches {k} if block ~ ~-1 ~ minecraft:gold_block as @e[type=minecraft:marker,tag=k6,tag=pad,tag=g{k},distance=..2.3,limit=1,sort=nearest] at @s run '+c.f(f'pr{k}') for k in(1,2,3)])
    for k,d in enumerate(m.D,1): c.W(f'pr{k}',*[f'execute if entity @s[tag=i{i}] run return run '+c.f(f'p{k}_{i}') for i in range(len(d['발판']))])
    c.W('core2',*core); return st
# ───────── 7 저울
WB=['iron_block','gold_block','copper_block','emerald_block','lapis_block','redstone_block','diamond_block','coal_block']
def room7():
    D=J(7); m=chain([(12,15,10,0)]*3); m.D=D
    for d,(a,e) in zip(D,m.st):
        n=len(d['무게'])
        for i in range(n): m.p(wx(n,i),0,a+4,R('chiseled_tuff'))
        q=(m.ax<1)&(m.z>=a+9)&(m.z<=a+10); m.f(q&(m.y>=0)&(m.y<=5),R('polished_deepslate')); m.f((m.ax<8)&(m.z>=a+9)&(m.z<=a+10)&(m.y==6),R('polished_tuff'))
        m.f((m.ax>5)&(m.ax<6)&(m.z==a+9)&(m.y==5),B('iron_chain' if False else 'lantern',hanging='true',waterlogged='false'))
    return fin(m,7,7)
wx=lambda n,i:(3*(n-1))//2-3*i-(0 if n%2 else 0)
def disp(block,x,y,z,sx,sy,sz,tags,br=15): f=lambda v:f'{v:.4f}f'; return f'summon minecraft:block_display {pos(x,y,z)} {{Tags:[{",".join(chr(34)+t+chr(34) for t in tags.split())}],teleport_duration:8,block_state:{{Name:"minecraft:{block}"}},brightness:{{sky:{br},block:{br}}},transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[{f(-sx/2)},0f,{f(-sz/2)}],scale:[{f(sx)},{f(sy)},{f(sz)}]}}}}'
def cmd7(c,m):
    st=[]; PX=5.5
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        n=len(d['무게']); mv=[]
        for i,v in enumerate(d['무게']):
            X=wx(n,i)+.5; st+=c.q(k,i,X,0,a+4.5,1.1,2.1,bt_a=v,bt_v=0); st.append(disp(WB[i],X,1.05,a+4.5,.8,.8,.8,f'wt w{k}_{i}')); st.append(c.label(str(v) if k<3 else '?',X,2.4,a+4.5,'yellow',1.3)); E=f'@e[type=minecraft:block_display,tag=w{k}_{i},distance=..115]'; ox,oz=(i%4-1.5)*1.05,(i//4-.5)*1.1
            I=f'@e[type=minecraft:interaction,tag=q7,tag=g{k},tag=i{i},distance=..115,limit=1]'; mv.append(f'execute if score {I} bt_v matches 0 run tp {E} {pos(X,1.05,a+4.5)}')
            for s_,sg in((1,1),(2,-1)):
                for t,b in((-1,'..-1'),(0,'0'),(1,'1..')): mv.append(f'execute if score {I} bt_v matches {s_} if score @s bt_g matches {b} run tp {E} {pos(sg*PX+ox,2.25-.8*t*sg,a+9.9+oz)}')
        for sg,t in((1,'pl'),(-1,'pr')):
            st.append(disp('polished_tuff',sg*PX,2,a+9.9,5,.25,3,f'pan {t}{k}'))
            for q,b in((-1,'..-1'),(0,'0'),(1,'1..')): mv.append(f'execute if score @s bt_g matches {b} run tp @e[type=minecraft:block_display,tag={t}{k},distance=..115] {pos(sg*PX,2-.8*q*sg,a+9.9)}')
        js=json.dumps([{'text':'왼쪽 ','color':'aqua'},{'score':{'name':c.CORE,'objective':'bt_l'},'color':'white'},{'text':'   오른쪽 ','color':'gold'},{'score':{'name':c.CORE,'objective':'bt_r'},'color':'white'}],ensure_ascii=False); c.w(f'say/s7_{k}',*(['title @s actionbar '+js] if k<3 else [f'execute if score {c.CORE} bt_g matches {b} run title @s actionbar '+c.tx(t,'aqua') for b,t in(('1..','왼쪽이 무겁습니다'),('0','양쪽이 같습니다'),('..-1','오른쪽이 무겁습니다'))]))
        c.W(f'up{k}',c.S('bt_l',0),c.S('bt_r',0),*[f'execute if entity {c.E(k,f"scores={{bt_v={s_}}}")} run scoreboard players operation @s {o} += {c.E(k,f"scores={{bt_v={s_}}}")} bt_a' for s_,o in((1,'bt_l'),(2,'bt_r'))],'scoreboard players operation @s bt_g = @s bt_l','scoreboard players operation @s bt_g -= @s bt_r',*mv,f'execute as {c.near} run '+c.fn(f'say/s7_{k}'),f'execute if score @s bt_g matches 0 unless entity {c.E(k,"scores={bt_v=0}")} run '+c.done(k))
        st.append(c.rule(k,('추를 누를 때마다 왼쪽 → 오른쪽 → 제자리로 옮겨집니다\n남는 추 없이 양쪽을 맞추세요','추가 여덟입니다. 나누는 방법은 하나뿐입니다','추의 무게가 적혀 있지 않습니다. 저울로 견주어 알아내세요')[k-1],7.6)); st.append(c.label('왼쪽',PX,5.4,a+10,'aqua',1.2)); st.append(c.label('오른쪽',-PX,5.4,a+10,'gold',1.2))
    c.W('click','scoreboard players add @s bt_v 1',c.IF('bt_v','3..',c.S('bt_v',0)),'playsound minecraft:block.chain.place block @a[distance=..24] ~ ~ ~ 1 .8',*[f'execute if entity @s[tag=g{k}] as {c.CORE} at @s run return run '+c.f(f'up{k}') for k in(1,2,3)]); return st
# ───────── 8 숨은 바람길
WX=[-9,-3,3,9]
def room8():
    D=J(8); m=chain([(13,28,16,-11)]*2,pre=4,post=3); m.D=D; 
    for k,(d,(a,e)) in enumerate(zip(D,m.st)):
        for r in range(4):
            for X in WX:
                q=np.maximum(np.abs(m.x+.5-X),np.abs(m.z+.5-(a+6.5+5*r)+.5)); 
                for zz in(-1,0): pass
                Z=a+6+5*r; ring=(np.maximum(np.abs(m.x+.5-X),np.abs(m.z+.5-Z))<2)&(np.maximum(np.abs(m.x+.5-X),np.abs(m.z+.5-Z))>1); m.f(ring&(m.y==-4),R('white_wool')); m.f(ring&(m.y==16),R('white_wool')); m.f((np.maximum(np.abs(m.x+.5-X),np.abs(m.z+.5-Z))<1)&(m.y==-12),R('iron_block'))
        for r in range(4):
            for i in range(4):
                xx=8-i if k==0 else 5+i          # 등지고 볼 때 그대로 / 뒤집힌 지도
                m.p(xx,1+r,a-1,R('sea_lantern' if i==d['길'][r] else 'gray_concrete')); 
    m.keep=np.zeros(m.V.shape,bool); return fin(m,8,4)
def cmd8(c,m):
    st=[]; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        for r,i in enumerate(d['길']): st+=c.k(k,r,WX[i],0,a+6+5*r,'wd')
        core.append(c.reach(k,e-2)); st.append(c.label(('바람길 지도 (아래가 첫 줄)\n이 그림을 등지고 서면 왼쪽·오른쪽이 맞습니다','바람길 지도 (아래가 첫 줄)\n이 지도는 거울에 비친 모습입니다')[k-1],7,5.9,a-.2,'white',.9)); st.append(c.rule(k,('네 고리 가운데 하나에만 바람이 솟습니다\n지도를 외우고 뛰어드세요','지도의 왼쪽과 오른쪽이 뒤집혀 있습니다')[k-1],7.4))
    c.W('feet2','execute store success score #in bt_s positioned ~ 64 ~ if entity @e[type=minecraft:marker,tag=wd,distance=..1.9]','execute if score #in bt_s matches 1 if entity @s[y=0,dy=71] run return run '+c.f('lift'),'execute if entity @s[tag=bt_air] run '+c.f('unlift'),'# 고리를 밟고 건너지 못하게: 발판 삼아 서면 떨어진 것으로 봄','execute if entity @s[y=0,dy=62] if predicate {condition:"minecraft:entity_properties",entity:"this",predicate:{"minecraft:flags":{is_on_ground:true}}} positioned ~ 64 ~ unless entity @e[type=minecraft:marker,tag=wd,distance=..2.9] run tag @s add bt_fall'); c.W('lift','tag @s add bt_air','effect give @s minecraft:levitation 2 6 true','particle minecraft:cloud ~ ~-1 ~ .5 .2 .5 .05 3','execute if score #clock bt_s matches 0 run playsound minecraft:entity.breeze.idle_air block @s ~ ~ ~ .7 1'); c.W('unlift','tag @s remove bt_air','effect clear @s minecraft:levitation'); c.W('core2',*core); return st
# ───────── 9 번개 잇기 / 14 구슬 길: 3×3 바닥판
def tcx(n): return lambda i:3*i-(3*n)//2+1
def tiles(m,D,wh,cor):
    m.tc=[]
    for k,(d,(a,e)) in enumerate(zip(D,m.st)):
        W,H=wh(d); X=tcx(W); m.tc.append((X,a)); g=(m.x>=X(0)-1)&(m.x<=X(W-1)+1)&(m.z>=a+2)&(m.z<a+2+3*H)&(m.y==-1); m.f(g,R('deepslate_tiles'))
        for i in range(W):
            for r in range(H): m.f((np.abs(m.x-X(i))<=1)&(np.abs(m.z-a-3-3*r)<=1)&(m.y==-1),R('polished_deepslate')); [m.p(X(i)+u,-1,a+3+3*r+v,cor(d,i,r)) for u in(-1,1) for v in(-1,1)]
def tilefn(c,path,base='polished_deepslate'):
    for q in range(16): c.W(f't{q}',c.S('bt_v',q),f'setblock ~ ~-1 ~ minecraft:{path}',*[f'setblock ~{D4[b][0]} ~-1 ~{D4[b][1]} minecraft:{path if q>>b&1 else base}' for b in range(4)])
    c.W('rot',*[f'execute if score @s bt_v matches {q} run return run '+c.f(f't{ROT(q)}') for q in range(1,16)])
def room9():
    D=J(9); m=chain([({4:9,5:10,6:12}[d['n']],3*d['n']+4,9,0) for d in D]); m.D=D; tiles(m,D,lambda d:(d['n'],d['n']),lambda d,i,r:R('deepslate_tiles')); return fin(m,9,4)
def cmd9(c,m):
    st=[]; core=['scoreboard players add @s bt_t 1','execute unless score @s bt_t matches 2.. run return 0',c.S('bt_t',0)]; LT='ochre_froglight'; CU='waxed_copper_block'; tilefn(c,CU)
    for k,(d,(X,a)) in enumerate(zip(m.D,m.tc),1):
        n=d['n']
        for i in range(n):
            for r in range(n): st+=c.q(k,i*n+r,X(i)+.5,0,a+3.5+3*r,2.85,.06,'src' if [i,r]==d['샘'] else ''); st.append(f'execute as {c.E(k,f"tag=i{i*n+r}")} at @s run '+c.f(f't{d["처음"][i][r]}'))
        c.W(f'off{k}',fillc(X(0)-1,-1,a+2,X(n-1)+1,-1,a+1+3*n,CU,LT),f'tag {c.E(k)} remove lit',f'execute as {c.E(k,"tag=src")} at @s run '+c.f('on')); st.append(f'execute as {c.CORE} at @s run '+c.f(f'off{k}'))
        core+=[f'execute if score @s bt_st matches {k} as {c.E(k,"tag=!lit")} at @s run '+c.f('try'),f'execute if score @s bt_st matches {k} unless entity {c.E(k,"tag=!lit")} run '+c.done(k)]
        i,r=d['샘']; st.append(c.label('번개 샘',X(i)+.5,1.2,a+1.6,'yellow',1.)); st.append(c.rule(k,('판을 누르면 왼쪽으로 돌아갑니다\n샘에서 모든 판까지 번개가 흘러야 합니다','남는 판이 없어야 합니다','가장자리 판부터 살펴보세요')[k-1]))
    c.W('on','tag @s add lit',f'fill ~-1 ~-1 ~-1 ~1 ~-1 ~1 minecraft:{LT} replace minecraft:{CU}'); c.W('try',*[f'execute if block ~{x} ~-1 ~{z} minecraft:{CU} if block ~{2*x} ~-1 ~{2*z} minecraft:{LT} run return run '+c.f('on') for x,z in D4]); c.W('core2',*core)
    c.W('click',c.f('rot'),'playsound minecraft:block.copper.place block @a[distance=..24] ~ ~ ~ 1 1.4',*[f'execute if entity @s[tag=g{k}] as {c.CORE} at @s run return run '+c.f(f'off{k}') for k in(1,2,3)]); return st
# ───────── 10 별자리 세기
def room10():
    D=J(10); m=chain([(12,18,9,0)]*2); m.D=D; m.dial=[]
    for d,(a,e) in zip(D,m.st):
        m.f((m.ax<12)&(m.z>=a)&(m.z<=e)&(m.y==9),R('black_concrete')); [m.p(x-11,9,a+1+r,B('pearlescent_froglight',axis='y')) for x,r in d['별']]; q=[]
        for k,s in enumerate(d['모양']):
            sd=1 if k%2==0 else -1; Z=a+4+(k//2)*5; w=11 if sd>0 else -12; m.f((m.x==(12 if sd>0 else -13))&(m.z>=Z-2)&(m.z<=Z+2)&(m.y>=1)&(m.y<=5),R('black_concrete'))
            for u,v in s: m.p(12 if sd>0 else -13,4-v,Z+(1-u if sd>0 else u-1),B('ochre_froglight',axis='y'))
            X=9 if sd>0 else -10; m.p(X,0,Z,R('chiseled_deepslate')); q.append((X,Z))
        m.dial.append(q)
    return fin(m,10,5)
def cmd10(c,m):
    st=[]
    for v in range(10): c.W(f'n{v}','data merge entity @s {text:'+c.tx(str(v),'yellow')+'}')
    for k,(d,(a,e),q) in enumerate(zip(m.D,m.st,m.dial),1):
        for i,((X,Z),n) in enumerate(zip(q,d['수'])): st+=c.q(k,i,X+.5,0,Z+.5,1.1,2.2,bt_a=n,bt_v=0); st.append(c.label('0',X+.5,1.25,Z+.5,'yellow',2.6).replace('"bt_txt"','"bt_txt","dl"'))
        c.W(f'chk{k}','scoreboard players set #bad bt_s 0',f'execute as {c.E(k)} unless score @s bt_v = @s bt_a run scoreboard players set #bad bt_s 1','execute if score #bad bt_s matches 0 run '+c.done(k)); st.append(c.rule(k,('벽에 그려진 별자리가 천장에 몇 개인지 세어\n다이얼을 맞추세요. 별자리는 돌아가 있을 수 있습니다','서로 거울에 비친 모양은 다른 별자리입니다')[k-1],6.4))
    c.W('click','scoreboard players add @s bt_v 1',c.IF('bt_v','10..',c.S('bt_v',0)),'playsound minecraft:block.note_block.hat block @a[distance=..20] ~ ~ ~ 1 1.5',*[f'execute if score @s bt_v matches {v} as @e[type=minecraft:text_display,tag=dl,distance=..1.8] run '+c.f(f'n{v}') for v in range(10)],*[f'execute if entity @s[tag=g{k}] as {c.CORE} at @s run return run '+c.f(f'chk{k}') for k in(1,2)]); return st
# ───────── 11 얼음 미끄럼
ICE='cyan_stained_glass'
def room11():
    D=J(11); m=chain([(9,d['n']+6,8,0) for d in D]); m.D=D; keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        n=d['n']; h=n//2; g=(m.x>=-h)&(m.x<n-h)&(m.z>=a+3)&(m.z<a+3+n); q=(m.z>=a+2)&(m.z<=a+3+n)&m.A&(m.y<3)&~g; m.f(q,R('snow_block')); m.f(g&(m.y==-1),R(ICE)); m.f(g&(m.y==-2),R('packed_ice')); keep|=g&(m.y==-1)
        for i,r in d['벽']: m.p(i-h,0,a+3+r,R('snow_block')); m.p(i-h,1,a+3+r,R('snow_block'))
        for i,z in((d['들'],a+2),(d['날'],a+3+n)): [m.p(i-h,y,z,AIR) for y in range(3)]; m.p(i-h,-1,z,R('gold_block'))
    m.keep=keep; return fin(m,11,4)
def cmd11(c,m):
    st=[]; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1): core.append(c.reach(k,e-1)); st.append(c.rule(k,('얼음 위에서는 막힐 때까지 미끄러집니다\n금빛 칸으로 들어가 반대쪽 금빛 칸으로 나오세요','멈춘 자리에서 네 쪽을 모두 보세요','출구에서 거꾸로 생각해 보세요')[k-1],5.6))
    o=[f'execute store result score #x bt_s run data get entity @s Pos[0]','execute store result score #z bt_s run data get entity @s Pos[2]']; ix=['scoreboard players operation @s bt_ix = #x bt_s','scoreboard players operation @s bt_iz = #z bt_s']
    # 뛰어서 칸을 건너뛰지 못하게 이 사당에서는 점프를 막음(gm_back 에서 되돌림)
    c.W('feet2','attribute @s minecraft:jump_strength modifier add bt_shrine:j -1 add_multiplied_total','execute if entity @s[tag=bt_sl] run return 0',*o,f'execute unless block ~ ~-1 ~ minecraft:{ICE} run return run '+c.f('land'),c.f('dir'),*ix,'execute if score @s bt_dr matches 1.. run '+c.f('ride'))
    c.W('land',c.S('bt_dr',0),*ix)
    c.W('dir',c.S('bt_dr',0),f'execute if score #z bt_s > @s bt_iz run return run {c.S("bt_dr",1)}',f'execute if score #x bt_s > @s bt_ix run return run {c.S("bt_dr",2)}',f'execute if score #z bt_s < @s bt_iz run return run {c.S("bt_dr",3)}',f'execute if score #x bt_s < @s bt_ix run {c.S("bt_dr",4)}')
    # 보이지 않는 썰매(블록 표시 개체)에 태워 한 틱에 반 칸씩 움직임. 표시 개체는 화면에서 사이를 이어 그려 끊기지 않음. 앉은 만큼(.6) 높여 눈높이는 그대로
    c.W('ride','tag @s add bt_sl','execute store result score @s bt_p run scoreboard players add #sled bt_s 1','summon minecraft:block_display ~ ~.6 ~ {Tags:["sl11","nw"],teleport_duration:2,block_state:{Name:"minecraft:air"}}',*[f'scoreboard players operation @e[type=minecraft:block_display,tag=nw,distance=..2] {v} = @s {v}' for v in('bt_dr','bt_p')],'scoreboard players set @e[type=minecraft:block_display,tag=nw,distance=..2] bt_v -2','ride @s mount @e[type=minecraft:block_display,tag=nw,distance=..2,limit=1]','tag @e[type=minecraft:block_display,tag=nw,distance=..2] remove nw','playsound minecraft:item.trident.riptide_1 block @s ~ ~ ~ .25 1.6')
    core.append('execute as @e[type=minecraft:block_display,tag=sl11,distance=..115] at @s run '+c.f('sled'))
    c.W('sled','scoreboard players set #ok bt_s 0','execute on passengers run scoreboard players set #ok bt_s 1','# 웅크려 내리면 다시 태움','execute if score #ok bt_s matches 0 run '+c.f('again'),'execute if score #ok bt_s matches 0 run return run kill @s','execute if score @s bt_dr matches 0 run return run '+c.f('rest'),'execute if score @s bt_v matches -2 run return run '+c.S('bt_v',-1),'execute if score @s bt_v matches -1 on passengers run title @s actionbar ""','execute if score @s bt_v matches -1 align xz run tp @s ~.5 ~ ~.5','execute if score @s bt_v matches -1 run return run '+c.S('bt_v',0),
        *[f'execute if score @s bt_v matches 1 if score @s bt_dr matches {d+1} run tp @s {n_(x/2)} ~ {n_(z/2)}' for d,(x,z) in enumerate(D4)],'execute if score @s bt_v matches 1 run return run '+c.S('bt_v',0),f'execute unless block ~ ~-1 ~ minecraft:{ICE} run return run '+c.f('stop'),*[f'execute if score @s bt_dr matches {d+1} if block ~{x} ~ ~{z} minecraft:air run return run '+c.f(f'go{d}') for d,(x,z) in enumerate(D4)],c.f('stop'))
    for d,(x,z) in enumerate(D4): c.W(f'go{d}',f'tp @s {n_(x/2)} ~ {n_(z/2)}',c.S('bt_v',1))
    c.W('again','scoreboard players operation #p bt_s = @s bt_p','tag @s add me','execute as '+c.A('distance=..12,tag=bt_sl')+' if score @s bt_p = #p bt_s run ride @s mount @e[type=minecraft:block_display,tag=me,distance=..1,limit=1]','tag @s remove me','execute on passengers run scoreboard players set #ok bt_s 1')
    c.W('stop',c.S('bt_dr',0),c.S('bt_v',0),'playsound minecraft:block.snow.place block @a[distance=..16] ~ ~ ~ .7 1')
    # 화면이 다 따라온 뒤(세 틱) 내려 줌
    c.W('rest','scoreboard players add @s bt_v 1','execute unless score @s bt_v matches 3.. run return 0','execute on passengers align xyz positioned ~.5 ~ ~.5 run '+c.f('off'),'kill @s')
    c.W('off','ride @s dismount','tp @s ~ ~ ~','tag @s remove bt_sl',*o,c.f('land')); c.W('core2',*core); return st
# ───────── 12 얼음덩이 밀기
def room12():
    D=J(12); m=chain([(9,d['n']+6,8,0) for d in D]); m.D=D; sl=R('light_blue_carpet')          # 드나드는 곳 네 칸: 턱 없이 걷고, 깔개가 얼음덩이만 막음
    for k,(d,(a,e)) in enumerate(zip(D,m.st)):
        n=d['n']; h=n//2; g=(m.x>=-h)&(m.x<n-h)&(m.z>=a+3)&(m.z<a+3+n); rg=(m.x>=-h-1)&(m.x<=n-h)&(m.z>=a+2)&(m.z<=a+3+n)&~g; m.f(rg&(m.y>=0)&(m.y<2),R('polished_deepslate')); m.f(rg&((m.z==a+2)|(m.z==a+3+n))&(m.ax<2)&(m.y==0),sl); m.f(rg&((m.z==a+2)|(m.z==a+3+n))&(m.ax<2)&(m.y==1),AIR); m.f(g&(m.y==-1),R('snow_block')); m.f(g&(m.y==-1)&((m.x+m.z)%2==0),R('calcite'))
        for i,r in d['벽']: m.p(i-h,0,a+3+r,R('stone_bricks')); m.p(i-h,1,a+3+r,R('stone_bricks'))
        for i,r in d['목표']: m.p(i-h,-1,a+3+r,R('orange_concrete'))
        for i,r in d['덩이']: m.p(i-h,0,a+3+r,R('packed_ice')); m.p(i-h,1,a+3+r,R('packed_ice'))
        resetpad(m,k)
    return fin(m,12,4)
def cmd12(c,m):
    st=[]; core=[f'execute as @e[type=minecraft:interaction,tag=q12,tag=mv,distance=..115] at @s run '+c.f('move')]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        h=d['n']//2; hm=[]
        for i,(x,r) in enumerate(d['덩이']): st+=c.q(k,i,x-h+.5,0,a+3.5+r,1.05,2.03); hm+=[f'tp {c.E(k,f"tag=i{i}")} {pos(x-h+.5,0,a+3.5+r)}',fillc(x-h,0,a+3+r,x-h,1,a+3+r,'packed_ice')]
        c.W(f'reset{k}',f'execute as {c.E(k)} at @s run fill ~ ~ ~ ~ ~1 ~ minecraft:air',f'tag {c.E(k)} remove mv',*hm); c.W(f'chk{k}','scoreboard players set #bad bt_s 0',f'execute as {c.E(k)} at @s unless block ~ ~-1 ~ minecraft:orange_concrete run scoreboard players set #bad bt_s 1','execute if score #bad bt_s matches 0 run '+c.done(k)); st.append(c.rule(k,('얼음덩이 바로 뒤에 서서 누르면 막힐 때까지 미끄러집니다\n주황 자리를 모두 채우세요','덩이끼리도 서로 막아 줍니다','순서가 틀리면 노란 판에서 처음부터 다시')[k-1],5.8))
    c.W('click','execute if entity @s[tag=mv] run return 0',*[f'execute positioned ~{-x} ~ ~{-z} if entity @e[tag=pusher,distance=..0.98] run return run '+c.f(f'go{q}') for q,(x,z) in enumerate(D4)],'title @a[tag=pusher] actionbar '+c.tx('덩이 바로 뒤에 서서 누르세요','yellow'))
    for q in range(4): c.W(f'go{q}','tag @s add mv',c.S('bt_dr',q),'playsound minecraft:block.glass.place block @a[distance=..20] ~ ~ ~ 1 .7')
    c.W('move',*[f'execute if score @s bt_dr matches {q} if block ~{x} ~ ~{z} minecraft:air run return run '+c.f(f'mv{q}') for q,(x,z) in enumerate(D4)],'tag @s remove mv','playsound minecraft:block.stone.place block @a[distance=..20] ~ ~ ~ 1 .8',*[f'execute if entity @s[tag=g{k}] as {c.CORE} at @s run return run '+c.f(f'chk{k}') for k in(1,2,3)])
    for q,(x,z) in enumerate(D4): c.W(f'mv{q}','fill ~ ~ ~ ~ ~1 ~ minecraft:air',f'fill ~{x} ~ ~{z} ~{x} ~1 ~{z} minecraft:packed_ice',f'tp @s ~{x} ~ ~{z}')
    c.W('core2',*core); return st
# ───────── 13 물 높이
TN={2:['큰 통','작은 통'],3:['큰 통','가운데 통','작은 통']}; TX={2:[4,-4],3:[7,0,-7]}
def room13():
    D=J(13); m=chain([(12,13,14,0)]*3); m.D=D
    for d,(a,e) in zip(D,m.st):
        n=len(d['통'])
        for i,cap in enumerate(d['통']):
            X=TX[n][i]; q=(m.x>=X-2)&(m.x<=X+1)&(m.z>=a+7)&(m.z<=a+10)&(m.y>=0); inn=(m.x>=X-1)&(m.x<=X)&(m.z>=a+8)&(m.z<=a+9)&(m.y>=0); m.f(q&~inn&(m.y<=cap),R('glass')); m.f(q&~inn&(m.y==cap),R('polished_tuff'))
            if d['목표'][i] is not None and d['목표'][i]>0: m.f(q&~inn&(m.y==d['목표'][i]-1),R('orange_stained_glass'))
            m.f(inn&(m.y<d['처음'][i]),B('water',level='0'))
        for j in range(len(d['손잡이'])): m.p(bx(j),0,a+3,R('chiseled_tuff'))
    return fin(m,13,5)
bx=lambda j:10-4*j-(1 if j>2 else 0)
def cmd13(c,m):
    st=[]; O=['bt_l','bt_r','bt_g']
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        n=len(d['통']); draw=[]; act=[]; st+=[f'execute if score #zero bt_s matches 0 run scoreboard players set {c.CORE} {O[i]} {v}' if False else '' for i,v in enumerate(d['처음'])]; st=[q for q in st if q]
        for i,cap in enumerate(d['통']):
            X=TX[n][i]; st.append(disp('spruce_planks',X,d['처음'][i]+.02,a+9,1.7,.15,1.7,f'rf{k}_{i}')); st.append(c.label(f'{TN[n][i]} ({cap})',X,cap+1.7,a+9,'aqua',1.1))
            for y in range(cap): draw.append(f'execute if score @s {O[i]} matches {y+1}.. run '+fillc(X-1,y,a+8,X,y,a+9,'water')); draw.append(f'execute unless score @s {O[i]} matches {y+1}.. run '+fillc(X-1,y,a+8,X,y,a+9,'air'))
            draw+=[f'execute if score @s {O[i]} matches {y} run tp @e[type=minecraft:block_display,tag=rf{k}_{i},distance=..115] {pos(X,y+.02,a+9)}' for y in range(cap+1)]
        for j,(t,p,q) in enumerate(d['손잡이']):
            st+=c.q(k,j,bx(j)+.5,0,a+3.5,1.1,1.8); st.append(c.label({'붓':f'{TN[n][p]}\n→ {TN[n][q]}','채':f'{TN[n][p]}\n가득 채우기','비':f'{TN[n][p]}\n비우기'}[t],bx(j)+.5,1.35,a+3.5,{'붓':'white','채':'aqua','비':'gray'}[t],.75))
            c.W(f'a{k}_{j}',*([f'scoreboard players set #m bt_s {d["통"][q]}',f'scoreboard players operation #m bt_s -= @s {O[q]}',f'scoreboard players operation #m bt_s < @s {O[p]}',f'scoreboard players operation @s {O[p]} -= #m bt_s',f'scoreboard players operation @s {O[q]} += #m bt_s'] if t=='붓' else [c.S(O[p],d['통'][p] if t=='채' else 0)]),c.f(f'draw{k}'))
        js=json.dumps([w_ for i in range(n) for w_ in({'text':f'{TN[n][i]} ','color':'aqua'},{'score':{'name':c.CORE,'objective':O[i]},'color':'white'},{'text':'   '})],ensure_ascii=False); c.w(f'say/w{k}','title @s actionbar '+js)
        c.W(f'draw{k}',draw,c.snd('item.bucket.empty',1,.7),f'execute as {c.near} run '+c.fn(f'say/w{k}'),'execute '+' '.join(f'if score @s {O[i]} matches {v}' for i,v in enumerate(d['목표']) if v is not None)+' run '+c.done(k,*([c.S(O[i],v) for i,v in enumerate(m.D[k]['처음'])] if k<3 else [])))
        tgt=' · '.join(f'{TN[n][i]} {v}' for i,v in enumerate(d['목표']) if v); st.append(c.rule(k,f'주황 띠까지: {tgt}\n'+('채우고 비우고 옮겨 부어 맞추세요','물은 옮겨 붓기만 할 수 있습니다','옮겨 붓기만으로 똑같이 나누세요')[k-1],9.,1.3))
    c.W('click','playsound minecraft:block.lever.click block @a[distance=..20] ~ ~ ~ 1 1',*[f'execute if entity @s[tag=g{k},tag=i{j}] as {c.CORE} at @s run return run '+c.f(f'a{k}_{j}') for k in(1,2,3) for j in range(6)]); return st+[f'scoreboard players set {c.CORE} {o} {v}' for o,v in zip(O,m.D[0]['처음'])]
# ───────── 14 구슬 길
OC=['red_terracotta','blue_terracotta','yellow_terracotta','lime_terracotta','purple_terracotta','white_terracotta']
def room14():
    D=J(14); m=chain([(9 if d['W']==4 else 12,3*d['H']+5,9,0) for d in D]); m.D=D; tiles(m,D,lambda d:(d['W'],d['H']),lambda d,i,r:R(OC[d['무리'][i][r]])); pq=R('smooth_quartz'); m.keep=np.zeros(m.V.shape,bool)
    for d,(X,a) in zip(D,m.tc):
        for i in d['샘']: m.p(X(i),-1,a+1,pq); m.p(X(i),-1,a,R('sea_lantern')); 
        for i in d['구멍']: m.p(X(i),-1,a+2+3*d['H'],R('black_concrete'))
        m.p(-int(m.sz[D.index(d)][0])+2,0,a,R('chiseled_quartz_block'))
    return fin(m,14,4)
def cmd14(c,m):
    st=[]; PQ='smooth_quartz'; tilefn(c,PQ); core=['scoreboard players add @s bt_t 1','execute unless score @s bt_t matches 2.. run return 0',c.S('bt_t',0),'execute unless score @s bt_n matches 1 run return 0']
    for k,(d,(X,a)) in enumerate(zip(m.D,m.tc),1):
        W,H=d['W'],d['H']; hm=[]
        for i in range(W):
            for r in range(H): st+=c.q(k,i*H+r,X(i)+.5,0,a+3.5+3*r,2.85,.06,'tl',bt_a=d['무리'][i][r]); st.append(f'execute as {c.E(k,f"tag=i{i*H+r},tag=tl")} at @s run '+c.f(f't{d["처음"][i][r]}'))
        bxx=-int(m.sz[k-1][0])+2; st+=c.q(k,99,bxx+.5,0,a+.5,1.1,1.8,'btn'); st.append(c.label('구슬 굴리기',bxx+.5,1.5,a+.5,'gold',1.1))
        for j,i in enumerate(d['샘']): st.append(disp('shroomlight',X(i)+.5,0,a+1.5,.7,.7,.7,f'orb g{k} o{j}').replace('teleport_duration:8','teleport_duration:2')); hm.append(f'tp @e[type=minecraft:block_display,tag=orb,tag=g{k},tag=o{j},distance=..115] {pos(X(i)+.5,0,a+1.5)}')
        O=f'@e[type=minecraft:block_display,tag=orb,tag=g{k}%s,distance=..115]'
        c.W(f'home{k}',*hm,f'tag {O%""} remove in',f'tag {O%""} remove out',c.S('bt_n',0)); c.W(f'go{k}','execute if score @s bt_n matches 1 run return 0',c.f(f'home{k}'),f'scoreboard players set {O%""} bt_dr 0',c.S('bt_n',1),c.snd('block.stone_button.click_on',1))
        c.W(f'end{k}',f'execute unless entity {O%",tag=!in"} run return run '+c.done(k,c.S('bt_n',0)),c.say('o_bad','구슬이 길에서 벗어났습니다' if k==1 else '구슬 둘이 모두 구멍에 들어가야 합니다','red','block.note_block.bass'),c.f(f'home{k}'))
        core+=[f'execute if score @s bt_st matches {k} as {O%",tag=!in,tag=!out"} at @s run '+c.f('step'),f'execute if score @s bt_st matches {k} unless entity {O%",tag=!in,tag=!out"} run '+c.f(f'end{k}')]
        st.append(c.rule(k,('귀퉁이 색이 같은 판은 함께 돌아갑니다\n길을 맞춘 뒤 구슬을 굴리세요','구슬 둘을 한꺼번에 보내야 합니다')[k-1]))
        c.W(f'turn{k}','execute if score '+c.CORE+' bt_n matches 1 run return 0','scoreboard players operation #g bt_s = @s bt_a',f'execute as {c.E(k,"tag=tl")} if score @s bt_a = #g bt_s at @s run '+c.f('rot'),'playsound minecraft:block.stone.place block @a[distance=..24] ~ ~ ~ 1 1.3')
    mvb=lambda q:f'if block ~{D4[q][0]} ~-1 ~{D4[q][1]}'
    c.W('step',*[f'execute if score @s bt_dr matches {q} {mvb(q)} minecraft:{b} run return run '+c.f(f'm{q}') for q in range(4) for b in(PQ,'black_concrete')],'scoreboard players operation #d bt_s = @s bt_dr',*[f'execute if score #d bt_s matches {q} {mvb(t)} minecraft:{PQ} run return run '+c.f(f'm{t}') for q in range(4) for t in((q+1)%4,(q+3)%4)],'tag @s add out')
    for q,(x,z) in enumerate(D4): c.W(f'm{q}',c.S('bt_dr',q),f'tp @s ~{x} ~ ~{z}',f'execute if block ~{x} ~-1 ~{z} minecraft:black_concrete run tag @s add in')
    c.W('click',*[f'execute if entity @s[tag=btn,tag=g{k}] as {c.CORE} at @s run return run '+c.f(f'go{k}') for k in(1,2)],*[f'execute if entity @s[tag=g{k}] run return run '+c.f(f'turn{k}') for k in(1,2)]); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_n 0']
# ───────── 15 돌아가는 미로
MC=['magenta_terracotta','light_blue_terracotta','lime_terracotta']
def seg(m_a,s): t,i,j=s; return (-11+4*i,m_a+2+4*j,-9+4*i,m_a+2+4*j) if t=='H' else (-12+4*i,m_a+3+4*j,-12+4*i,m_a+5+4*j)
def room15():
    d=J(15)[0]; m=chain([(13,29,7,0)]); m.D=d; a,e=m.st[0]; wl=R('stone_bricks'); n=6; bd=(m.z>=a+2)&(m.z<=a+26)&(m.y>=0)&(m.y<4); m.f(bd&((m.x<=-12)|(m.x>=12)|(m.z==a+2)|(m.z==a+26)),wl)
    for i in range(1,n):
        for j in range(1,n): m.f(bd&(m.x==-12+4*i)&(m.z==a+2+4*j),R('chiseled_stone_bricks'))
    box=lambda s:(lambda q:bd&(m.x>=q[0])&(m.x<=q[2])&(m.z>=q[1])&(m.z<=q[3]))(seg(a,s))
    for s in d['벽']: m.f(box(s),wl)
    for i,j,c,o in d['돌문']:
        for s in((('H',i-1,j),('H',i,j)) if o else (('V',i,j-1),('V',i,j))): m.f(box(s),R(MC[c]))
    m.f(box(('H',d['들'][0],0)),AIR); m.f(box(('H',d['날'][0],6)),AIR); m.keep=np.zeros(m.V.shape,bool)
    for i,j,c in d['발판']: m.f((np.abs(m.x+10-4*i)<=0)&(np.abs(m.z-a-4-4*j)<=0)&(m.y==-1),R(MC[c])); [m.p(-10+4*i+u,-1,a+4+4*j+v,R('polished_blackstone')) for u in(-1,0,1) for v in(-1,0,1) if u or v]
    return fin(m,15,5)
def cmd15(c,m):
    d=m.D; a,e=m.st[0]; F=lambda s,b:(lambda q:fillc(q[0],0,q[1],q[2],3,q[3],b))(seg(a,s))
    for k in range(3):
        for v in(0,1):          # v = 켠 상태로 바꿈
            L=[]
            for i,j,cc,o in d['돌문']:
                if cc!=k: continue
                H,Vv=(('H',i-1,j),('H',i,j)),(('V',i,j-1),('V',i,j)); on,off=(H,Vv) if v^o else (Vv,H); L+=[F(s,'air') for s in off]+[F(s,MC[k]) for s in on]
            c.W(f's{k}_{v}',(f'tag @s add c{k}' if v else f'tag @s remove c{k}'),*L)
        c.W(f't{k}',c.snd('block.piston.extend',.7),f'execute if entity @s[tag=c{k}] run return run '+c.f(f's{k}_0'),c.f(f's{k}_1'))
    c.W('feet2',*[f'execute unless score @s bt_p matches 1 if block ~ ~-1 ~ minecraft:{MC[k]} run return run '+c.f(f'ps{k}') for k in range(3)],'execute '+' '.join(f'unless block ~ ~-1 ~ minecraft:{b}' for b in MC)+' run '+c.S('bt_p',0))
    for k in range(3): c.W(f'ps{k}',c.S('bt_p',1),f'execute as {c.CORE} at @s run '+c.f(f't{k}'),'title @s actionbar '+c.tx(('분홍','하늘','연두')[k]+' 벽이 돌아갔습니다',('light_purple','aqua','green')[k]))
    c.W('core2',c.reach(1,e-1)); return [c.label('색 발판을 밟으면 같은 색 벽이 모두 돌아갑니다\n밟을 때마다 다시 돌아갑니다',0,4.7,a+.6,'white',1.2)]
# ───────── 16 노래하는 나무
SX=[8,4,0,-4,-8]; NC=['red_wool','orange_wool','lime_wool','light_blue_wool','purple_wool']; PT=[.707,.794,.944,1.059,1.189]; PT=[2**((v-12)/12) for v in(6,8,11,13,16)]
def room16():
    m=chain([(12,20,13,0)]); a,e=m.st[0]
    for x,b,z in zip(SX,NC,(a+7,a+6,a+5,a+6,a+7)): m.f((m.x>=x-1)&(m.x<=x)&(m.z>=z-1)&(m.z<=z)&(m.y==0),R(b))
    T=(m.ax<1)&(m.z>=a+12)&(m.z<=a+13); m.f(T&(m.y>=0)&(m.y<8),B('oak_wood',axis='y')); d=np.sqrt(m.ax**2+(m.z-a-12.0+.5-.5)**2*1.+((m.y-8.5)*1.4)**2); m.f((d<6.2)&m.A&(m.y>=5)&~(T&(m.y<8))&((m.x*7+m.y*5+m.z*3)%11!=0),B('flowering_azalea_leaves',distance='1',persistent='true',waterlogged='false'))
    m.f((m.ax<2)&(m.ax>1)&(m.z>=a+11)&(m.z<=a+14)&(m.y==0),B('oak_wood',axis='y')); return fin(m,16,4)
def cmd16(c,m):
    a,e=m.st[0]; st=[]; Mx=[f'bt_m{i}' for i in range(9)]; Z=(a+7,a+6,a+5,a+6,a+7); L=J(16)[0]['길이']
    for i,(x,z) in enumerate(zip(SX,Z)): st+=c.q(1,i,x,0,z,2.1,1.1)
    st+=c.q(1,9,0,0,a+13,3.,3.2); st+=[c.label('나무를 누르면 가락을 다시 들려줍니다',0,3.7,a+10.8,'green',1.),c.rule(1,'가락 셋을 차례로 따라 치면 문이 열립니다\n가락은 들어올 때마다 바뀝니다',5.8)]
    for i,(x,z) in enumerate(zip(SX,Z)): c.W(f'n{i}',fillc(x-1,0,z-1,x,0,z,'sea_lantern'),c.snd('block.note_block.harp',f'{PT[i]:.3f}',1),c.S('bt_hd',7))
    c.W('dim',*[fillc(x-1,0,z-1,x,0,z,b) for x,z,b in zip(SX,Z,NC)])
    c.W('new',*[f'execute store result score @s {o} run random value 0..4' for o in Mx],c.f('play')); c.W('play',c.S('bt_n',-1),c.S('bt_t',-25),c.f('dim'))
    c.W('core2','execute unless score @s bt_st matches 1 run return 0',c.IF('bt_hd','1..','scoreboard players remove @s bt_hd 1'),c.IF('bt_hd','1',c.f('dim')),f'execute unless entity @s[tag=go] positioned {pos(-15,0,a)} if entity {c.A("dx=29,dy=4,dz=19")} run '+c.f('go'),'execute if score @s bt_n matches -1 run '+c.f('pl'))
    c.W('go',f'execute as {c.CORE} at @s run '+c.f('go2')); c.W('go2','tag @s add go',c.S('bt_ln',0),c.f('new'))
    c.W('pl','scoreboard players add @s bt_t 1',*[f'execute if score @s bt_t matches {12*k} '+(f'if score @s bt_ln matches {0 if k<L[0] else 1 if k<L[1] else 2}.. ')+f'if score @s {Mx[k]} matches {i} run '+c.f(f'n{i}') for k in range(9) for i in range(5)],*[f'execute if score @s bt_ln matches {r} if score @s bt_t matches {12*l}.. run '+c.f('ask') for r,l in enumerate(L)])
    c.W('ask',c.S('bt_n',0),c.say('m_you','이제 따라 치세요','aqua'))
    c.W('click',f'execute if score {c.CORE} bt_n matches -1 run return 0',f'execute if score @s bt_i matches 9 as {c.CORE} at @s run return run '+c.f('play'),'scoreboard players operation #k bt_s = @s bt_i',f'execute as {c.CORE} at @s run '+c.f('hit'))
    c.W('hit',c.f('dim'),*[f'execute if score #k bt_s matches {i} run '+c.f(f'n{i}') for i in range(5)],'scoreboard players set #ok bt_s 0',*[f'execute if score @s bt_n matches {k} if score @s {Mx[k]} = #k bt_s run scoreboard players set #ok bt_s 1' for k in range(9)],'execute if score #ok bt_s matches 0 run return run '+c.f('miss'),'scoreboard players add @s bt_n 1',*[f'execute if score @s bt_ln matches {r} if score @s bt_n matches {l} run return run '+c.f('next') for r,l in enumerate(L)])
    c.W('miss',c.say('m_bad','가락이 다릅니다. 다시 들려줍니다','red','block.note_block.bass'),c.S('bt_n',-1),c.S('bt_t',-35)); c.W('next','scoreboard players add @s bt_ln 1','execute if score @s bt_ln matches 3.. run return run '+c.done(1,c.S('bt_n',0)),c.say('m_ok','맞았습니다. 더 긴 가락입니다','green','entity.experience_orb.pickup'),c.f('new'),c.S('bt_t',-45)); return st+[f'scoreboard players set {c.CORE} bt_n 0']
# ───────── 17 버섯 등불
def room17():
    D=J(17); m=chain([({3:9,4:10,5:12}[d['n']],4*d['n']+2,9,0) for d in D]); m.D=D
    for d,(a,e) in zip(D,m.st):
        n=d['n']
        for i in range(n):
            for r in range(n):
                X,Z=4*i-2*(n-1),a+3+4*r; q=(m.x>=X-1)&(m.x<=X)&(m.z>=Z-1)&(m.z<=Z); m.f((m.x>=X-2)&(m.x<=X+1)&(m.z>=Z-2)&(m.z<=Z+1)&(m.y==-1),R('mushroom_stem') if False else R('polished_tuff')); m.f(q&(m.y==-1),R('brown_mushroom_block') if [i,r] in d['꺼짐'] else R('shroomlight'))
    return fin(m,17,4)
def cmd17(c,m):
    st=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        n=d['n']
        for i in range(n):
            for r in range(n): st+=c.q(k,i*n+r,4*i-2*(n-1),0,a+3+4*r,2.05,.06,'' if [i,r] in d['꺼짐'] else 'on')
        st.append(c.rule(k,('등을 누르면 그 등과 앞뒤·양옆 등이 바뀝니다\n모두 켜면 문이 열립니다','같은 등을 두 번 누르면 처음과 같습니다','윗줄부터 정하면 아랫줄이 따라 정해집니다')[k-1]))
    c.W('flip','execute if entity @s[tag=on] run return run '+c.f('fo'),'tag @s add on','fill ~-1 ~-1 ~-1 ~ ~-1 ~ minecraft:shroomlight'); c.W('fo','tag @s remove on','fill ~-1 ~-1 ~-1 ~ ~-1 ~ minecraft:brown_mushroom_block')
    c.W('click','execute as @e[type=minecraft:interaction,tag=q17,distance=..4.1] at @s run '+c.f('flip'),'playsound minecraft:block.shroomlight.place block @a[distance=..24] ~ ~ ~ 1 1',*[f'execute if entity @s[tag=g{k}] unless entity {c.E(k,"tag=!on")} run return run '+c.done(k) for k in(1,2,3)]); return st
# ───────── 18 쌍둥이 방
VC=['black_concrete','verdant_froglight','ochre_froglight']
def room18():
    m=chain([(12,17,9,0)]*3)
    for a,e in m.st:
        m.f((m.ax<1)&(m.z>=a+4)&(m.z<=e-4)&(m.y>=0)&(m.y<9),R('smooth_basalt')); m.f((m.ax>=4)&(m.ax<11)&(m.z==e)&(m.y>=0)&(m.y<=6),R('polished_deepslate')); m.f((m.ax>=5)&(m.ax<10)&(m.z==e)&(m.y>=1)&(m.y<=5),R('black_concrete')); m.f((m.x>=6)&(m.x<=8)&(m.z>=a+7)&(m.z<=a+8)&(m.y==-1),R('lime_concrete')); m.f((m.x>=-9)&(m.x<=-7)&(m.z>=a+7)&(m.z<=a+8)&(m.y==-1),R('polished_deepslate'))
    return fin(m,18,4)
def cmd18(c,m):
    st=[]; core=[]; D=J(18); VL=lambda v:VC[v]+('[axis=y]' if v else '')
    for v in range(3): c.W(f'v{v}',f'setblock ~ ~ ~ minecraft:{VL(v)}')
    c.W('sha','execute if score @s bt_a matches 0 run return run '+c.f('v0'),*[c.IF('bt_a',v,c.f(f'v{v}')) for v in(1,2)]); c.W('shb',c.IF('bt_b',0,c.f('v0')),c.IF('bt_b',1,c.f('v2')))
    for k,(d,(a,e)) in enumerate(zip(D,m.st),1):
        for v in range(5):
            for u in range(5):
                i=v*5+u; bu=4-u if d['거울'] else u; st+=c.k(k,i,9.5-u,5.5-v,e+.5,'pt'); st+=c.q(k,i,-5.5-bu-0,5-v,e+.5,1.03,1.02,bt_v=0); P=c.E(k,f'tag=i{i}','k').replace('distance','limit=1,distance'); Q=c.E(k,f'tag=i{i}').replace('distance','limit=1,distance')
                st+=[f'execute store result score {P} bt_a run random value 0..{d["색"]-1}',f'scoreboard players operation {Q} bt_a = {P} bt_a']
                if d['겹']: st+=[f'execute store result score {P} bt_b run random value 0..1',f'execute if score {P} bt_b matches 1 run scoreboard players remove {Q} bt_a 1',f'execute if score {Q} bt_a matches -1 run scoreboard players set {Q} bt_a 1']
        pad=f'positioned {pos(7,0,a+8)} if entity {c.A("distance=..2")}'; hide=fillc(5,1,e,9,5,e,'black_concrete')
        c.W(f'look{k}',*([f'execute if score @s bt_t matches 0 as {c.E(k,"","k")} at @s run '+c.f('sha'),f'execute if score @s bt_t matches 30 as {c.E(k,"","k")} at @s run '+c.f('shb'),'scoreboard players add @s bt_t 1',c.IF('bt_t','60..',c.S('bt_t',0))] if d['겹'] else [f'execute unless entity @s[tag=sh] as {c.E(k,"","k")} at @s run '+c.f('sha')]),'tag @s add sh'); c.W(f'hide{k}','tag @s remove sh',c.S('bt_t',0),hide)
        core+=[f'execute if score @s bt_st matches {k} store success score #p bt_s {pad}',f'execute if score @s bt_st matches {k} if score #p bt_s matches 1 run '+c.f(f'look{k}'),f'execute if score @s bt_st matches {k} if score #p bt_s matches 0 if entity @s[tag=sh] run '+c.f(f'hide{k}')]
        c.W(f'chk{k}','scoreboard players set #bad bt_s 0',f'execute as {c.E(k)} unless score @s bt_v = @s bt_a run scoreboard players set #bad bt_s 1','execute if score #bad bt_s matches 0 run '+c.done(k,'tag @s remove sh',c.S('bt_t',0)))
        st+=[c.label('초록 판에 서 있는 동안만 보입니다',7.5,6.8,e-.3,'green',.9),c.label('여기에 만드세요\n누를 때마다 바뀝니다',-7.5,6.9,e-.3,'aqua',.9),c.label(('왼쪽 무늬를 외워 오른쪽에 똑같이','왼쪽 무늬를 거울에 비친 모습으로, 빛깔은 둘','번갈아 보이는 두 무늬 가운데 꼭 한 번만 켜지는 칸을 초록으로')[k-1],0,5.6,a+2.4,'white',1.15)]
        c.W(f'ck{k}','scoreboard players add @s bt_v 1',c.IF('bt_v',f'{d["색"]}..',c.S('bt_v',0)),*[f'execute if score @s bt_v matches {v} positioned ~ ~.5 ~ run '+c.f(f'v{v}') for v in range(3)],'playsound minecraft:block.amethyst_block.place block @a[distance=..20] ~ ~ ~ 1 1.2',f'execute as {c.CORE} at @s run '+c.f(f'chk{k}'))
    c.W('click',*[f'execute if entity @s[tag=g{k}] run return run '+c.f(f'ck{k}') for k in(1,2,3)]); c.W('feet2','attribute @s minecraft:entity_interaction_range modifier add bt_shrine:r 2 add_value'); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_t 0']
# ───────── 19 흩어진 그림
PC_={'별':'yellow_concrete','물고기':'orange_terracotta','왕관':'gold_block','잎':'lime_concrete','달':'white_concrete','열쇠':'light_blue_concrete'}; PC_['물고기']='cyan_concrete'
def room19(): m=chain([(11,18,11,0)]*3); m.f((m.y==-1)&False,AIR); return fin(m,19,4)
def cmd19(c,m):
    D=J(19); st=[]; core=[]
    for k,(L,(a,e)) in enumerate(zip(D,m.st),1):
        for i,p in enumerate(L):
            ex,ez=p['눈']; X,Y,Z=p['가운데']; yaw=math.degrees(math.atan2(-(X-ex),Z-ez)); pit=-math.degrees(math.atan2(Y-1.62,math.hypot(X-ex,Z-ez))); p['yaw']=yaw; f=lambda v:f'{v:.1f}'
            st+=c.k(k,i,ex,0,a+ez,'eye',bt_v=0)
            for x,y,z,s in p['점']: st.append(f'summon minecraft:block_display {pos(x,y,a+z)} {{Tags:["pc","p{k}_{i}"],block_state:{{Name:"minecraft:{PC_[p["이름"]]}"}},brightness:{{sky:9,block:9}},transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[{-s/2:.4f}f,{-s/2:.4f}f,0f],scale:[{s:.4f}f,{s:.4f}f,.04f]}}}}')
            c.W(f'e{k}_{i}',f'execute store success score #p bt_s if entity {c.A(f"distance=..0.75,y_rotation={f(yaw-15)}..{f(yaw+15)},x_rotation={f(pit-18)}..{f(pit+18)}")}','execute if score #p bt_s matches 0 run return run '+c.S('bt_v',0),'scoreboard players add @s bt_v 1','execute if score @s bt_v matches 1 run playsound minecraft:block.amethyst_block.chime block @a[distance=..6] ~ ~ ~ 1 1',c.IF('bt_v','30..',c.f(f'ok{k}_{i}')))
            c.W(f'ok{k}_{i}','tag @s add ok',f'execute as @e[type=minecraft:block_display,tag=p{k}_{i},distance=..60] run data merge entity @s {{brightness:{{sky:15,block:15}},Glowing:1b}}','playsound minecraft:block.beacon.activate block @a[distance=..30] ~ ~ ~ 1 1.5',f'execute unless entity {c.E(k,"tag=eye,tag=!ok","k")} run '+c.done(k)); core.append(f'execute if score @s bt_st matches {k} as {c.E(k,f"tag=eye,tag=i{i},tag=!ok","k")} at @s run '+c.f(f'e{k}_{i}'))
        st.append(c.label(('흩어진 조각이 하나의 그림으로 보이는 자리가 있습니다\n그 자리에서 그림을 보며 잠시 서 있으세요','그림 둘은 서로 다른 자리에서 보입니다','그림 셋이 뒤섞여 있습니다. 한 빛깔씩 맞춰 보세요')[k-1],0,8.6,a+.8,'white',1.1))
    c.W('core2',*core); return st
# ───────── 20 한 번만 밟는 다리
def room20():
    D=J(20); m=chain([(9,2*d['m']+6,9,-9) for d in D]); m.D=D; m.fall=-5
    for d,(a,e) in zip(D,m.st):
        for q in d['답']: m.f((m.x>=2*q[0]-d['n'])&(m.x<=2*q[0]-d['n']+1)&(m.z>=a+3+2*q[1])&(m.z<=a+4+2*q[1])&(m.y==-1),R(tb(d,q)))
    return fin(m,20,4)
tb=lambda d,q:'moss_block' if q==d['들'] else 'gold_block' if q==d['날'] else ('packed_mud','light_gray_terracotta')[(q[0]+q[1])%2]
def cmd20(c,m):
    st=[]; 
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        for i,q in enumerate(d['답']): st+=c.k(k,i,2*q[0]-d['n']+1,0,a+4+2*q[1],'tl'+(' s0' if q==d['들'] else '')+(' s1' if q==d['날'] else ''))
        B_=[fillc(2*q[0]-d['n'],-1,a+3+2*q[1],2*q[0]-d['n']+1,-1,a+4+2*q[1],tb(d,q)) for q in d['답']]
        c.W(f'reset{k}',f'tag {c.E(k,"","k")} remove v',f'tag {c.E(k,"","k")} remove cur',*B_)
        c.W(f'st{k}','execute if entity @s[tag=cur] run return 0',f'execute unless entity {c.E(k,"tag=cur","k")} unless entity @s[tag=s0] run return run '+c.f(f'bad{k}'),f'execute if entity {c.E(k,"tag=cur","k")} unless entity @e[type=minecraft:marker,tag=k20,tag=cur,distance=..2.1] run return run '+c.f(f'bad{k}'),f'execute as {c.E(k,"tag=cur","k")} at @s run '+c.f('gone'),'tag @s add cur','tag @s add v','fill ~-1 ~-1 ~-1 ~ ~-1 ~ minecraft:ochre_froglight','playsound minecraft:block.note_block.chime block @a[distance=..20] ~ ~ ~ 1 1.3',f'execute if entity @s[tag=s1] unless entity {c.E(k,"tag=!v","k")} run return run '+c.done(k,*B_),f'execute if entity @s[tag=s1] run '+c.f(f'bad{k}'))
        c.W(f'bad{k}',f'execute as {c.CORE} at @s run '+c.f(f'bd{k}')); c.W(f'bd{k}',c.f(f'reset{k}'),f'execute positioned {pos(-15,0,a+3)} as {c.A(f"dx=29,dy=6,dz={2*d["m"]-1}")} at {c.CORE} run tp @s {pos(0,0,a+1.5)}',c.say('b_bad','순서가 어긋났습니다. 처음부터 다시','red','block.note_block.bass')); st.append(c.rule(k,('풀빛 판에서 시작해 금빛 판에서 끝내세요\n밟고 지나간 판은 사라집니다','대각선으로는 갈 수 없습니다','막다른 칸은 언제 들러야 할까요?')[k-1]))
    c.W('fell','# 마지막으로 판을 밟은 사람이 떨어졌을 때만 처음으로','execute unless entity @s[tag=bt_last] run return 0','tag @s remove bt_last',*[f'execute if score {c.CORE} bt_st matches {k} as {c.CORE} at @s run '+c.f(f'reset{k}') for k in(1,2,3)]); c.W('gone','tag @s remove cur','fill ~-1 ~-1 ~-1 ~ ~-1 ~ minecraft:air','particle minecraft:crit ~ ~ ~ .6 .1 .6 .1 10')
    c.W('last',f'tag {c.A("distance=..60")} remove bt_last','tag @s add bt_last'); c.W('feet2','execute unless block ~ ~-1 ~ minecraft:air if entity @e[type=minecraft:marker,tag=k20,distance=..0.95] run '+c.f('last'),*[f'execute if score {c.CORE} bt_st matches {k} unless block ~ ~-1 ~ minecraft:air as @e[type=minecraft:marker,tag=k20,tag=g{k},distance=..0.95,limit=1,sort=nearest] at @s run '+c.f(f'st{k}') for k in(1,2,3)]); return st
