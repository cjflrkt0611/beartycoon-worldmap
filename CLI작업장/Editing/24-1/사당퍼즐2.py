"""사당 21~35호: 방(room<N>)과 장치(cmd<N>). 판은 판/<N>.json(퍼즐판2.py). 사당퍼즐의 도우미를 그대로 씀"""
from 사당퍼즐 import *; import 사당퍼즐 as Q, numpy as np, math, json
Q.NAME.update({21:'눈 감은 외길',22:'물길 열기',23:'뒤섞인 방',24:'화살 바닥',25:'차오르는 섬',26:'거울 인형',27:'시곗바늘 다리',28:'거짓말하는 석상',29:'항아리 속 스위치',30:'대포 섬',31:'바위 다리',32:'파수꾼의 눈길',33:'양 떼 몰기',34:'색 자물쇠',35:'보이지 않는 벽'})
Q.HOW.update({21:'앞이 보이지 않는 외길을 떨어지지 않고 건너세요',22:'수문을 여닫아 그릇마다 물을 채우세요',23:'같은 색 판끼리 이어집니다. 금빛 판까지 가세요',24:'화살에 몸을 맡겨 출구로 가세요',25:'물 높이를 바꾸며 뗏목으로 섬을 건너세요',26:'거꾸로 따라 하는 인형과 함께 금빛 칸에 서세요',27:'바늘을 돌려 다리를 놓으며 건너편으로 가세요',28:'석상의 말을 따져 증표를 가진 석상을 고르세요',29:'항아리를 열어 숨은 스위치를 모두 찾으세요',30:'대포를 골라 타고 섬을 건너세요',31:'바위를 밀어 용암에 빠뜨려 길을 만드세요',32:'파수꾼의 붉은 눈길을 피해 건너세요',33:'양을 몰아 우리에 모두 넣으세요',34:'숨은 색 조합을 알아맞히세요',35:'발밑의 그림을 보고 보이지 않는 벽을 피해 가세요'})
Q.THEME.update({21:('purple','smooth_basalt','polished_blackstone','polished_blackstone_bricks'),22:('light_blue','prismarine_bricks','dark_prismarine','polished_tuff'),23:('magenta','purpur_block','purpur_pillar','polished_blackstone_bricks'),24:('orange','smooth_red_sandstone','chiseled_red_sandstone','polished_granite'),25:('cyan','prismarine','dark_prismarine','stone_bricks'),26:('pink','smooth_quartz','chiseled_quartz_block','polished_diorite'),27:('yellow','smooth_sandstone','chiseled_sandstone','bricks'),28:('white','smooth_stone','chiseled_stone_bricks','polished_andesite'),29:('orange','cut_sandstone','chiseled_sandstone','mud_bricks'),30:('light_blue','smooth_quartz','chiseled_quartz_block','polished_andesite'),31:('orange','basalt','polished_blackstone','blackstone'),32:('orange','polished_blackstone','chiseled_polished_blackstone','deepslate_bricks'),33:('lime','stripped_oak_wood','chiseled_stone_bricks','mossy_stone_bricks'),34:('purple','smooth_quartz','chiseled_quartz_block','deepslate_tiles'),35:('light_blue','snow_block','chiseled_quartz_block','polished_diorite')})
NOCLICK=(21,23,24,25,26,27,30,32,33,35); CL=['orange','magenta','lime','yellow','white','purple']; CN={'orange':'주황','magenta':'분홍','lime':'연두','yellow':'노랑','white':'하양','purple':'보라'}; TC={'orange':'gold','magenta':'light_purple','lime':'green','yellow':'yellow','white':'white','purple':'dark_purple'}
NOJ='attribute @s minecraft:jump_strength modifier add bt_shrine:j -1 add_multiplied_total'; AF=['north','west','south','east']; ARW='magenta_glazed_terracotta'; arrow=lambda d:B(ARW,facing=AF[d%4]); FALL='tag @s add bt_fall'
def lab(c,tags,*a): return c.label(*a).replace('"bt_txt"','"bt_txt",'+','.join(f'"{t}"' for t in tags.split()))
def T_(c,k,x0,z0,x1,z1,y0=-15,dy=40): return f'positioned {pos(x0,y0,z0)} if entity @s[dx={x1-x0},dy={dy},dz={z1-z0}]'          # 알맹이 자리에서 칸 범위 안인지
def init(c,k): return f'execute if score @s bt_st matches {k} unless entity @s[tag=in{k}] run '+c.f(f'init{k}')
def INIT(c,k,*L): c.W(f'init{k}',f'tag @s add in{k}',*L)
def fell(c,n): c.W('fell','# 아직 건너는 사람이 있으면 방을 되돌리지 않음',*[f'execute if score {c.CORE} bt_st matches {k} at {c.CORE} positioned {pos(-15,-12,a+3)} unless entity '+c.A(f'dx=29,dy=30,dz={e-a-6}')+f' as {c.CORE} at @s run '+c.f(f'reset{k}') for k,(a,e) in enumerate(c.m.st[:n],1)])
def kit(c,tag,dur,snap='align xyz positioned ~.5 ~ ~.5'):          # 보이지 않는 썰매(11호와 같은 방식): bt_dr·bt_a 를 물려받음
    N=f'@e[type=minecraft:block_display,tag=nw,distance=..2]'
    c.W('ride','tag @s add bt_sl','execute store result score @s bt_p run scoreboard players add #sled bt_s 1',f'summon minecraft:block_display ~ ~.6 ~ {{Tags:["{tag}","sled","nw"],teleport_duration:{dur},block_state:{{Name:"minecraft:air"}}}}',*[f'scoreboard players operation {N} {v} = @s {v}' for v in('bt_dr','bt_p','bt_a')],f'scoreboard players set {N} bt_v -2',f'ride @s mount {N[:-1]},limit=1]',f'tag {N} remove nw')
    c.W('again','scoreboard players operation #p bt_s = @s bt_p','tag @s add me','execute as '+c.A('distance=..14,tag=bt_sl')+' if score @s bt_p = #p bt_s run ride @s mount @e[type=minecraft:block_display,tag=me,distance=..1,limit=1]','tag @s remove me','execute on passengers run scoreboard players set #ok bt_s 1')
    c.W('off','ride @s dismount','tp @s ~ ~ ~','tag @s remove bt_sl'); c.W('rest',f'execute on passengers {snap} run '+c.f('off'),'kill @s')
    return ['scoreboard players set #ok bt_s 0','execute on passengers run scoreboard players set #ok bt_s 1','execute if score #ok bt_s matches 0 run '+c.f('again'),'execute if score #ok bt_s matches 0 run return run kill @s','execute if score @s bt_v matches -1 on passengers run title @s actionbar ""']
SL=lambda tag:f'execute as @e[type=minecraft:block_display,tag={tag},distance=..115] at @s run '
def ring(m,q,b,h=2): m.f(q&(m.y>=0)&(m.y<h),R(b))
# ───────── 21 눈 감은 외길
P1=lambda a,c:(-6+4*c[0],a+4+4*c[1]); P2=lambda a,c:(-6+2*c[0],a+3+2*c[1])
def room21():
    D=J(21); m=chain([(9,25,8,-9),(9,20,8,-9),(12,22,11,-9)]); m.D=D; m.fell=1; PV=R('polished_blackstone')
    a=m.st[0][0]; d=D[0]
    for u,v in d['이음']:
        (x0,z0),(x1,z1)=P1(a,u),P1(a,v); m.f((m.x>=min(x0,x1))&(m.x<=max(x0,x1))&(m.z>=min(z0,z1))&(m.z<=max(z0,z1))&(m.y==-1),PV)
    x,z=P1(a,d['들']); m.p(x,-1,a+3,PV); x,z=P1(a,d['날']); m.p(x,-1,z+1,PV)
    for k in(1,2):
        a,e=m.st[k]; d=D[k]; m.f((m.x>=-6)&(m.x<6)&(m.z>=a+3)&(m.z<a+3+2*d['H'])&(m.y==-1),R('gray_concrete_powder' if 0 else 'cobbled_deepslate'))
        s,g=d['길'][0],d['길'][-1]; X=P2(a,s)[0]; m.f((m.x>=X)&(m.x<=X+1)&(m.z==a+2)&(m.y==-1),R('gold_block')); X=P2(a,g)[0]; m.f((m.x>=X)&(m.x<=X+1)&(m.z==a+3+2*d['H'])&(m.y==-1),R('gold_block'))
    a,e=m.st[2]; d=D[2]; m.f((m.z==e)&(m.x>=3)&(m.x<=10)&(m.y>=0)&(m.y<=9),R('polished_deepslate'))
    for i in range(6):
        for r in range(d['H']): m.p(4+i,1+r,e,R('sea_lantern' if [i,r] in d['길'] else 'black_concrete'))
    return fin(m,21,4)
def cmd21(c,m):
    D=m.D; st=[]; core=['scoreboard players add @s bt_t 1',c.IF('bt_t','26..',c.S('bt_t',0))]; zone=[]
    for k,(a,e) in enumerate(m.st,1):
        zone.append(f'execute if score {c.CORE} bt_st matches {k} at {c.CORE} positioned {pos(-15,-12,a+3.3)} if entity @s[dx=30,dy=26,dz={e-3-a-3.3-1+1:.1f}] run return run execute at @s run '+c.f(f'dark{k}')); core.append(c.reach(k,e-2))
        d=D[k-1]
        if k>1:
            H=d['H']
            for i in range(6):
                for r in range(H):
                    X,Z=P2(a,(i,r)); g=[i,r] in d['길']; st+=c.k(k,d['길'].index([i,r]) if g else 100+i*H+r,X+1,0,Z+1,'ok' if g else 'bad')
            c.W(f'reset{k}',fillc(-6,-1,a+3,5,-1,a+2+2*H,'cobbled_deepslate'))
    c.W(f'reset1','return 0')
    bl=['execute unless entity @s[tag=bt_on] run playsound minecraft:block.sculk_shrieker.shriek block @s ~ ~ ~ .3 1.6','tag @s add bt_on','effect give @s minecraft:blindness 3 0 true']
    c.W('dark1',*bl); cr=lambda k:f'execute as @e[type=minecraft:marker,tag=k21,tag=g{k},tag=bad,distance=..1.35] at @s if entity {c.A("dx=0",) if 0 else c.A("distance=..1.05")} run '+c.f('crumble')
    for k in(2,3): c.W(f'dark{k}',*bl,'execute if entity @s[y=63.9,dy=.3] '.replace('dy=.3','dy=0')+f'as @e[type=minecraft:marker,tag=k21,tag=g{k},tag=bad,distance=..0.98,limit=1,sort=nearest] at @s run '+c.f('crumble'))
    c.W('crumble','execute if block ~ ~-1 ~ minecraft:air run return 0','fill ~-1 ~-1 ~-1 ~ ~-1 ~ minecraft:air','playsound minecraft:block.deepslate.break block @a[distance=..16] ~ ~ ~ 1 .7','particle minecraft:large_smoke ~ ~-.5 ~ .5 .1 .5 .02 12')
    c.W('feet2',NOJ,*zone,'execute if entity @s[tag=bt_on] run '+c.f('light')); c.W('light','tag @s remove bt_on','effect clear @s minecraft:blindness')
    # 둘째 방: 다음에 디딜 판에서 종소리
    a,e=m.st[1]; core.append(f'execute if score @s bt_st matches 2 if score @s bt_t matches 0 as {c.A("distance=..110")} at @s run '+c.f('hint')); n=len(D[1]['길'])
    c.W('hint','scoreboard players set #n bt_s 0','execute as @e[type=minecraft:marker,tag=k21,tag=g2,tag=ok,distance=..1.5,limit=1,sort=nearest] store result score #n bt_s run scoreboard players add @s bt_i 1','execute if score #n bt_s matches 1.. as @e[type=minecraft:marker,tag=k21,tag=g2,tag=ok,distance=..1.5,limit=1,sort=nearest] run scoreboard players remove @s bt_i 1',f'execute if score #n bt_s matches {n} at {c.CORE} positioned {pos(P2(a,D[1]["길"][-1])[0]+1,1,a+4+2*D[1]["H"])} run return run playsound minecraft:block.note_block.bell block @s ~ ~ ~ 1 1.6',f'execute as @e[type=minecraft:marker,tag=k21,tag=g2,tag=ok,distance=..30] if score @s bt_i = #n bt_s at @s run playsound minecraft:block.note_block.bell block @a[distance=..16] ~ ~1 ~ 1 1.2')
    fell(c,3); c.W('core2',*core)
    return st+[f'scoreboard players set {c.CORE} bt_t 0']+[c.rule(k,t,6.2 if k<3 else 7) for k,t in((1,'들어서면 앞이 보이지 않습니다\n발밑의 외길만 따라가세요. 막다른 길도 있습니다'),(2,'거짓 바닥은 디디면 무너집니다\n종소리가 나는 쪽이 다음 자리입니다'),(3,'건너편 왼쪽 벽의 지도를 외우세요\n아래 줄이 첫 줄입니다'))]
# ───────── 22 물길 열기
def G22(d,a): x0=-2*(d['W']-1); return lambda c:(x0+4*c[0],a+6+4*c[1])
def room22():
    D=J(22); m=chain([(12,20,9,-5),(12,24,9,-5),(12,24,9,-5)],pre=4,post=3); m.D=D; m.fall=-4
    for d,(a,e) in zip(D,m.st):
        pit=(m.z>=a+4)&(m.z<=e-3)&(m.y<0); m.f(pit&(m.ax>=10)&m.A,R('smooth_sandstone')); m.A&=~(pit&(m.ax>=10)); f=(m.y==-6)&(m.z>=a+4)&(m.z<=e-3)&(m.ax<10); m.f(f,R('stone_bricks')); m.f((m.y==-7)&(m.z>=a+4)&(m.z<=e-3)&(m.ax<10),R('dark_prismarine')); P=G22(d,a)
        def ch(u,v,b,y=-6):
            (x0,z0),(x1,z1)=u,v; m.f((m.x>=min(x0,x1))&(m.x<=max(x0,x1))&(m.z>=min(z0,z1))&(m.z<=max(z0,z1))&(m.y==y),b)
        for u,v,g,inv in d['이음']: ch(P(u),P(v),AIR)
        for u,v,g,inv in d['이음']:
            if g is None: continue
            (x0,z0),(x1,z1)=P(u),P(v); xm,zm=(x0+x1)//2,(z0+z1)//2; b=R(CL[g]+'_terracotta'); q=[(xm+(z0!=z1)*s,zm+(x0!=x1)*s) for s in(-1,1)]; [m.p(x,-6,z,b) for x,z in q]
        for c,b in [(d['샘'],'sea_lantern')]+[(g,'gold_block') for g in d['그릇']]+[(g,'red_nether_bricks') for g in d['구멍']]:
            x,z=P(c); m.p(x,-7,z,R('sea_lantern' if b!='red_nether_bricks' else 'shroomlight')); [m.p(x+s,-6,z+t,R(b)) for s in(-1,1) for t in(-1,1)]
        for x in(-9,-3,2,8):
            for z in range(a+5,e-3,5): m.p(x,-2,z,B('light',level='14',waterlogged='false'))
        L=len(d['손잡이'])
        for j,s in enumerate(d['손잡이']):
            for y in range(3): m.p(LVX(j,L),y,a+3,R(CL[s[min(y,len(s)-1)]]+'_concrete'))
    m.keep=np.zeros(m.V.shape,bool); return fin(m,22,5)
LVX=lambda j,L:-4*j+2*(L-1)-(0 if j<L/2 else 1)
def cmd22(c,m):
    st=[]; core=['scoreboard players add @s bt_t 1']
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        P=G22(d,a); src=tuple(d['샘']); nd={}
        for i in range(d['W']):
            for r in range(d['H']): x,z=P((i,r)); nd[(i,r)]=len(nd); st+=c.k(k,nd[(i,r)],x+.5,-6,z+.5,'nd'+(' src' if (i,r)==src else '')+(' goal' if [i,r] in d['그릇'] else '')+(' hole' if [i,r] in d['구멍'] else ''))
        for q in range(d['색수']):
            for v in(0,1):
                L=[]
                for u,w,g,inv in d['이음']:
                    if g!=q: continue
                    (x0,z0),(x1,z1)=P(u),P(w); xm,zm=(x0+x1)//2,(z0+z1)//2; L.append(fillc(xm,-6,zm,xm,-5,zm,'air' if v^inv else CL[q]+'_concrete'))
                c.W(f'g{k}_{q}_{v}',(f'tag @s add c{q}' if v else f'tag @s remove c{q}'),*L)
            c.W(f'tg{k}_{q}',f'execute if entity @s[tag=c{q}] run return run '+c.f(f'g{k}_{q}_0'),c.f(f'g{k}_{q}_1'))
        sx,sz=P(src); c.W(f'dry{k}',fillc(-10,-6,a+4,9,-6,e-3,'air','water'),f'tag {c.E(k,"","k")} remove wet',f'setblock {pos(sx,-6,sz)} minecraft:water',f'tag {c.E(k,"tag=src","k")} add wet',c.S('bt_t',0))
        INIT(c,k,*[c.f(f'g{k}_{q}_0') for q in range(d['색수'])],c.f(f'dry{k}')); core+=[init(c,k),f'execute if score @s bt_st matches {k} if score @s bt_t matches ..44 as {c.E(k,"tag=wet","k")} at @s run '+c.f('flow'),f'execute if score @s bt_st matches {k} if score @s bt_t matches 46 run '+c.f(f'chk{k}')]
        c.W(f'chk{k}',f'execute if entity {c.E(k,"tag=hole,tag=wet","k")} run return run '+c.say('w_hole','붉은 구멍으로 물이 샙니다','red'),f'execute unless entity {c.E(k,"tag=goal,tag=!wet","k")} run return run '+c.done(k),c.say('w_dry','물이 닿지 않은 금빛 그릇이 있습니다','yellow'))
        L=len(d['손잡이'])
        for j,s in enumerate(d['손잡이']):
            X=LVX(j,L); st+=c.q(k,j,X+.5,0,a+3.5,1.05,3.03); st.append(c.label('·'.join(CN[CL[q]] for q in s),X+.5,3.3,a+3.5,'white',.9)); c.W(f'lv{k}_{j}',*[c.f(f'tg{k}_{q}') for q in s],c.f(f'dry{k}'),c.snd('block.piston.extend',.8))
        st.append(c.rule(k,('기둥을 누르면 같은 색 수문이 모두 뒤집힙니다\n금빛 그릇에는 물을, 붉은 구멍에는 물이 가지 않게','기둥 하나가 여러 색을 함께 바꿉니다','누르는 차례는 상관없습니다. 어느 기둥들을 누를지만 정하세요')[k-1])); x,z=P(src); st.append(c.label('샘',x+.5,-3.6,z+.5,'aqua',1.2))
        c.W(f'cl{k}',*[f'execute if entity @s[tag=i{j}] as {c.CORE} at @s run return run '+c.f(f'lv{k}_{j}') for j in range(L)])
    c.W('flow',*[f'execute if block ~{2*x} ~ ~{2*z} minecraft:air if block ~{x} ~ ~{z} #minecraft:replaceable run '+c.f(f'fl{q}') for q,(x,z) in enumerate(D4)],*[f'execute if block ~{2*x} ~ ~{2*z} minecraft:water positioned ~{4*x} ~ ~{4*z} run tag @e[type=minecraft:marker,tag=k22,tag=nd,distance=..0.5] add wet' for x,z in D4])
    for q,(x,z) in enumerate(D4): c.W(f'fl{q}',f'fill ~{x} ~ ~{z} ~{4*x} ~ ~{4*z} minecraft:water',f'execute positioned ~{4*x} ~ ~{4*z} run tag @e[type=minecraft:marker,tag=k22,tag=nd,distance=..0.5] add wet')
    c.W('click',*[f'execute if entity @s[tag=g{k}] run return run '+c.f(f'cl{k}') for k in(1,2,3)]); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_t 0']
# ───────── 23 뒤섞인 방
WC=['white','orange','magenta','light_blue','lime','pink','cyan','purple','blue','brown','green','black','gray','light_gray']; RX=lambda b:(-10+7*(b%3),7*(b//3)); PO=[(1,1),(4,1),(1,4),(4,4)]
def room23():
    D=[J(23)[0],J(23)[2]]; m=chain([(12,29,9,-6)]*2,pre=4,post=3); m.D=D; m.fall=-9; bar=R('barrier'); m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        z0=a+4; pit=(m.z>=z0)&(m.z<=e-3)&(m.y<0); m.f(pit&(m.ax>=11),R('smooth_basalt')); m.A&=~(pit&(m.ax>=11)); u,v=(m.x+11)%7,(m.z-z0)%7; w=pit&(m.ax<11)&(m.y<-2); m.f(w&((u==0)|(v==0)),R('glass')); m.f(w&(u==0)&(v==0),R('smooth_sandstone')); m.f((m.y==-7)&(m.z>=z0)&(m.z<=e-3)&(m.ax<11),R('smooth_quartz'))
        m.f(((m.z==z0)|(m.z==e-3))&(m.y>=0)&(m.y<9)&m.A,bar)
        for n,(p,q) in enumerate(d['짝']):
            for w_,t in((p,'concrete'),(q,'wool' if d['한쪽'] else 'concrete')): X,Z=RX(w_[0]); m.p(X+PO[w_[1]][0],-7,z0+1+Z+PO[w_[1]][1],R(f'{WC[n]}_{t}'))
        X,Z=RX(d['날']); m.f((m.x>=X+2)&(m.x<=X+3)&(m.z>=z0+3+Z)&(m.z<=z0+4+Z)&(m.y==-7),R('gold_block')); m.f((m.ax<1)&(m.z>=a+1)&(m.z<=a+2)&(m.y==-1),R('lodestone')); X,Z=RX(d['들']); m.f((m.x>=X+2)&(m.x<=X+3)&(m.z>=z0+3+Z)&(m.z<=z0+4+Z)&(m.y==-7),R('lodestone'))
        lights(m,[(x,-2,z0+4+7*r) for r in range(3) for x in(-8,-1,6)]+[(x,-2,z0+2+7*r) for r in range(3) for x in(-6,1,8)])
    return fin(m,23,5)
def cmd23(c,m):
    st=[]; core=[]; mk=[]; go=lambda n,*p:c.W(n,f'execute at {c.CORE} run tp {c.A("tag=bt_go,distance=..115")} {pos(*p)}',f'execute as {c.A("tag=bt_go,distance=..115")} at @s run playsound minecraft:entity.enderman.teleport block @s ~ ~ ~ .6 1.3')
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        z0=a+4; at=lambda w:(RX(w[0])[0]+PO[w[1]][0]+.5,-6,z0+1+RX(w[0])[1]+PO[w[1]][1]+.5)
        for n,(p,q) in enumerate(d['짝']):
            for i,(u,v) in enumerate([(p,q)]+([] if d['한쪽'] else [(q,p)])): mk.append((k,2*n+i)); st+=c.k(k,2*n+i,*at(u),'pd'); go(f'w{k}_{2*n+i}',*at(v))
        X,Z=RX(d['들']); mk.append((k,90)); st+=c.k(k,90,0,0,a+2,'pd big'); go(f'w{k}_90',X+3,-6,z0+4+Z+1); X,Z=RX(d['날']); mk.append((k,91)); st+=c.k(k,91,X+3,-6,z0+4+Z,'pd big'); go(f'w{k}_91',0,0,e-.5); core.append(c.reach(k,e-1.8))
        st.append(c.rule(k,('같은 색 판끼리 서로 이어져 있습니다\n위에서 길을 살핀 뒤 검은 돌판에 올라서세요','이번에는 한쪽으로만 갑니다\n단단한 판에서 같은 색 양털 자리로')[k-1])); st.append(c.label('들어가는 자리',0,1.6,a+2,'aqua',.9)); st.append(c.label('나가는 자리',X+3,-4.6,z0+4+Z,'gold',1.1))
    near='@e[type=minecraft:marker,tag=k23,tag=pd,distance=..%s,limit=1,sort=nearest]'
    c.W('feet2',NOJ,f'execute if entity @s[tag=bt_on] unless entity {near%"0.95"} unless entity @e[type=minecraft:marker,tag=k23,tag=big,distance=..1.5] run tag @s remove bt_on','execute if entity @s[tag=bt_on] run return 0',f'execute unless entity {near%"0.62"} unless entity @e[type=minecraft:marker,tag=k23,tag=big,distance=..1.1] run return 0','tag @s add bt_on','tag @s add bt_go',f'execute as {near%"1.1"} run '+c.f('jump'),'tag @s remove bt_go')
    c.W('jump',*[f'execute if entity @s[tag=g{k},tag=i{i}] run return run '+c.f(f'w{k}_{i}') for k,i in mk]); c.W('core2',*core); return st
# ───────── 24 화살 바닥
FL={0:'smooth_stone',2:'yellow_terracotta',3:'lapis_block'}
def room24():
    D=J(24); m=chain([(9,d['n']+6,8,0) for d in D]); m.D=D; m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        n=d['n']; h=n//2; g=(m.x>=-h)&(m.x<n-h)&(m.z>=a+3)&(m.z<a+3+n); q=(m.z>=a+2)&(m.z<=a+3+n)&m.A&(m.y<1)&~g; m.f(q,R('polished_deepslate'))
        for i in range(n):
            for r in range(n):
                v=d['판'][i][r]; m.p(i-h,-1,a+3+r,arrow(v-4) if v>=4 else R(FL.get(v,'smooth_stone')))
                if v==1: m.p(i-h,0,a+3+r,R('polished_deepslate'))
        for i,z in((d['들'],a+2),(d['날'],a+3+n)): [m.p(i-h,y,z,AIR) for y in range(2)]; m.p(i-h,-1,z,R('gold_block'))
        m.keep|=g&(m.y==-1)
    return fin(m,24,4)
def cmd24(c,m):
    st=[]; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        n=d['n']; h=n//2; core.append(c.reach(k,e-1)); st.append(c.rule(k,('화살을 밟으면 그쪽으로 밀려갑니다\n노란 칸이나 벽에 닿으면 멈춥니다','출구에서 거꾸로 따라가 보세요','푸른 칸을 밟을 때마다 모든 화살이 돌아갑니다')[k-1],5.6))
        for i in range(n):
            for r in range(n):
                if d['판'][i][r]>=4 and k==3: st+=c.k(k,i*n+r,i-h+.5,0,a+3.5+r,'ar')
    hd=kit(c,'sl24',2); ar=[f'execute if block ~ ~-1 ~ minecraft:{ARW}[facing={AF[d]}] run '+c.S('bt_dr',d+1) for d in range(4)]
    OLD=['scoreboard players operation @s bt_m0 = #x bt_s','scoreboard players operation @s bt_m1 = #z bt_s']; c.W('diag','# 네 칸이 만나는 모서리를 비스듬히 넘으면 앞 칸으로 되돌림','scoreboard players operation #x bt_s -= @s bt_m0','scoreboard players operation #z bt_s -= @s bt_m1',*[f'execute if score #x bt_s matches {x} if score #z bt_s matches {z} if block ~{u} ~-1 ~{v} minecraft:{ARW} align xz run return run tp @s ~{.5-x} ~ ~{.5-z}' for x in(1,-1) for z in(1,-1) for u,v in((-x,0),(0,-z))])
    c.W('feet2',NOJ,'execute store result score #x bt_s run data get entity @s Pos[0]','execute store result score #z bt_s run data get entity @s Pos[2]','execute unless entity @s[tag=bt_sl] unless score #x bt_s = @s bt_m0 unless score #z bt_s = @s bt_m1 run '+c.f('diag'),'execute store result score #x bt_s run data get entity @s Pos[0]','execute store result score #z bt_s run data get entity @s Pos[2]',*OLD,'execute if entity @s[tag=bt_sl] run return 0','execute unless block ~ ~-1 ~ minecraft:lapis_block run tag @s remove bt_on','execute if block ~ ~-1 ~ minecraft:lapis_block unless entity @s[tag=bt_on] run '+c.f('sw'),'execute if entity @s[tag=bt_go] run '+c.f('same'),f'execute if block ~ ~-1 ~ minecraft:{ARW} unless entity @s[tag=bt_go] run '+c.f('ride'))
    XZ=['execute store result score #x bt_s run data get entity @s Pos[0]','execute store result score #z bt_s run data get entity @s Pos[2]']; c.W('same','# 화살 위에서 벽에 막혀 멈춘 칸: 벗어날 때까지 다시 태우지 않음',*XZ,'execute unless score #x bt_s = @s bt_ix run tag @s remove bt_go','execute unless score #z bt_s = @s bt_iz run tag @s remove bt_go'); c.W('stay','tag @s add bt_go',*XZ,'scoreboard players operation @s bt_ix = #x bt_s','scoreboard players operation @s bt_iz = #z bt_s')
    c.W('sw','tag @s add bt_on',f'execute as {c.CORE} at @s as {c.E(3,"tag=ar","k")} at @s run '+c.f('rot'),'playsound minecraft:block.piston.contract block @a[distance=..30] ~ ~ ~ 1 1.2','title @s actionbar '+c.tx('모든 화살이 돌아갔습니다','aqua')); c.W('rot',*[f'execute if block ~ ~-1 ~ minecraft:{ARW}[facing={AF[d]}] run return run setblock ~ ~-1 ~ minecraft:{ARW}[facing={AF[(d+1)%4]}]' for d in range(4)])
    core.append(SL('sl24')+c.f('sled')); c.W('sled',*hd,'execute if score @s bt_v matches -2 run return run '+c.S('bt_v',-1),'execute if score @s bt_v matches -1 align xz run tp @s ~.5 ~ ~.5','execute if score @s bt_v matches -1 run return run '+c.S('bt_v',0),'execute if score @s bt_v matches 10.. run return run '+c.f('hold'),*[f'execute if score @s bt_v matches 1 if score @s bt_dr matches {d+1} run tp @s {n_(x/2)} ~ {n_(z/2)}' for d,(x,z) in enumerate(D4)],'execute if score @s bt_v matches 1 run return run '+c.S('bt_v',0),*ar,*[f'execute if block ~ ~-1 ~ minecraft:{b} run return run '+c.S('bt_v',10) for b in('yellow_terracotta','lapis_block','gold_block')],*[f'execute if score @s bt_dr matches {d+1} if block ~{x} ~ ~{z} minecraft:air run return run '+c.f(f'go{d}') for d,(x,z) in enumerate(D4)],c.S('bt_v',10))
    for d,(x,z) in enumerate(D4): c.W(f'go{d}',f'tp @s {n_(x/2)} ~ {n_(z/2)}',c.S('bt_v',1))
    c.W('hold','scoreboard players add @s bt_v 1','execute if score @s bt_v matches 13.. on passengers run '+c.f('stay'),'execute if score @s bt_v matches 13.. run '+c.f('rest')); c.W('core2',*core); return st
# ───────── 25 차오르는 섬
IX=[-10,-2,6]; LVB=['blue_concrete','light_blue_concrete','white_concrete']; LVR=['blue_terracotta','cyan_terracotta','white_terracotta']; IZ=lambda a,r:a+7+7*r; HY=lambda h:-4+2*h
def raft(a,e,R_,u,v):          # 뗏목 x0,z0,x1,z1
    u,v=sorted((tuple(u),tuple(v)),key=lambda q:(q[1],q[0]))
    if u[1]==v[1]: return IX[u[0]]+4,IZ(a,u[1]),IX[u[0]]+7,IZ(a,u[1])+2
    return IX[u[0]],IZ(a,u[1])+3,IX[u[0]]+3,IZ(a,u[1])+6
def room25():
    D=J(25); m=chain([(12,10+7*d['R'],11,-6) for d in D]); m.D=D; m.tf=1; m.fell=1
    for d,(a,e) in zip(D,m.st):
        for i in range(3):
            for r in range(d['R']):
                h=d['높이'][i][r]; q=(m.x>=IX[i])&(m.x<=IX[i]+3)&(m.z>=IZ(a,r))&(m.z<=IZ(a,r)+2); m.f(q&(m.y>=-6)&(m.y<HY(h)),R('prismarine')); m.f(q&(m.y==HY(h)-1),R(LVR[h])); b=d['단추'][i][r]
                if b is not None: m.f((m.x>=IX[i]+1)&(m.x<=IX[i]+2)&(m.z==IZ(a,r)+1)&(m.y==HY(h)-1),R(LVB[b]))
        m.f((m.ax<2)&((m.z==a+2)|(m.z==e-2))&(m.y==-1),R(LVR[2]))
        if d['들단추'] is not None: m.f((m.x>=5)&(m.x<=6)&(m.z==a+1)&(m.y==-1),R(LVB[d['들단추']]))
    for a,e in m.st: lights(m,[(x,1,z) for x in(-9,-1,8) for z in range(a+4,e-2,4)])
    m.keep=np.zeros(m.V.shape,bool); return fin(m,25,5)
def cmd25(c,m):
    st=[]; core=[]; NW=['낮게','가운데','높게']; W_=lambda a,e,y,on:fillc(-12,y,a+3,11,y,e-3,'water' if on else 'air','air' if on else 'water')
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        rf=[raft(a,e,d['R'],u,v) for u,v in d['이음']]
        for i,(x0,z0,x1,z1) in enumerate(rf):
            w,l=x1-x0+1,z1-z0+1; st.append(disp('spruce_planks',x0+w/2,HY(0)-.5,z0+l/2,w,.5,l,f'rf rg{k} n{i}').replace('teleport_duration:8','teleport_duration:16'))
        bars=lambda L,b,f='':[fillc(x0,HY(L)-1,z0,x1,HY(L)-1,z1,b,f) for x0,z0,x1,z1 in rf]
        for L in range(3): c.W(f'set{k}_{L}',*[s for q in range(3) for s in bars(q,'air','barrier')],*[W_(a,e,y,y<HY(L)) for y in range(-6,0)],*bars(L,'barrier'),*[f'execute as @e[type=minecraft:block_display,tag=rg{k},tag=n{i},distance=..115] run tp @s {pos((x0+x1+1)/2,HY(L)-.5,(z0+z1+1)/2)}' for i,(x0,z0,x1,z1) in enumerate(rf)],c.S('bt_hl',L),c.S('bt_g',0),c.S('bt_nx',L))
        INIT(c,k,c.f(f'reset{k}')); c.W(f'reset{k}',f'execute as {c.A("tag=bt_sl,distance=..115")} run ride @s dismount',f'tag {c.A("tag=bt_sl,distance=..115")} remove bt_sl','kill @e[type=minecraft:block_display,tag=sl25,distance=..115]',c.f(f'set{k}_{d["처음"]}')); core+=[init(c,k),c.reach(k,e-1.5)]
        for i in range(3):
            for r in range(d['R']):
                b=d['단추'][i][r]
                if b is not None: st+=c.k(k,i*9+r,IX[i]+2,HY(d['높이'][i][r]),IZ(a,r)+1.5,'bt',bt_a=b); st.append(c.label('물 '+NW[b],IX[i]+2,HY(d['높이'][i][r])+1.5,IZ(a,r)+1.5,('blue','aqua','white')[b],.9))
        if d['들단추'] is not None: st+=c.k(k,99,6,0,a+1.5,'bt',bt_a=d['들단추']); st.append(c.label('물 '+NW[d['들단추']],6,1.5,a+1.5,('blue','aqua','white')[d['들단추']],.9))
        for f in range(3):
            for t in range(3):
                if f==t: continue
                n=2*abs(t-f); ys=range(HY(f),HY(t)) if t>f else range(HY(f)-1,HY(t)-1,-1); dy=2*(t-f)
                L=['execute if score @s bt_g matches 1 as '+c.A('distance=..110,tag=!bt_sl')+' at @s run '+c.f('board'),*[f'execute if score @s bt_g matches 3 run {s}' for s in bars(f,'water','barrier')],f'execute if score @s bt_g matches 3 as @e[type=minecraft:block_display,tag=rg{k},distance=..115] at @s run tp @s ~ ~{dy} ~',f'execute if score @s bt_g matches 3 as @e[type=minecraft:block_display,tag=sl25,distance=..115] at @s run tp @s ~ ~{dy} ~',*[f'execute if score @s bt_g matches {3+round((j+.5)*16/n)} run {W_(a,e,y,t>f)}' for j,y in enumerate(ys)],f'execute if score @s bt_g matches 21 run '+c.f(f'set{k}_{t}')]
                c.W(f'mv{k}_{f}{t}',*L); core.append(f'execute if score @s bt_st matches {k} if score @s bt_g matches 1.. if score @s bt_hl matches {f} if score @s bt_nx matches {t} run '+c.f(f'mv{k}_{f}{t}'))
        st.append(c.rule(k,('섬 색과 같은 높이로 물이 차야 뗏목이 섬에 닿습니다\n판을 밟으면 3초 뒤 물이 움직입니다','물이 움직이기 전에 뗏목에 올라타면 함께 오르내립니다\n높이: 남색 낮게, 청록 가운데, 하양 높게')[k-1],6.4,1.1))
    hd=kit(c,'sl25',16,'align y positioned ~ ~ ~'); core.append(SL('sl25')+c.f('sled')); c.W('sled',*hd,'scoreboard players add @s bt_v 1','execute if score @s bt_v matches 21.. run '+c.f('rest'))
    core=['execute if score @s bt_g matches 1.. run scoreboard players add @s bt_g 1','execute if score @s bt_g matches 24.. run '+c.S('bt_g',0),'execute if score @s bt_g matches ..-1 run '+c.f('count')]+core
    c.W('board','execute if block ~ ~-1 ~ minecraft:barrier run return run '+c.f('ride'),'execute unless block ~ ~-1 ~ minecraft:water unless block ~ ~-1 ~ minecraft:air run return 0','# 몸 가운데는 뗏목 밖, 발은 걸친 사람',*[f'execute if block ~{u} ~-1 ~{v} minecraft:barrier run return run '+c.f('ride') for u in(-.3,0,.3) for v in(-.3,0,.3) if u or v])
    c.W('count','scoreboard players add @s bt_g 1',*[f'execute if score @s bt_g matches {-20*q+1} run '+c.say(f'wt{q}',f'물이 움직입니다 — {q}','aqua','block.note_block.hat') for q in(1,2,3)],'execute if score @s bt_g matches 0 run '+c.f('begin')); c.W('begin',c.S('bt_g',1),c.snd('block.water.ambient',.8,1))
    c.W('press','scoreboard players operation #n bt_s = @s bt_a',f'execute as {c.CORE} if score @s bt_g matches 0 unless score @s bt_hl = #n bt_s run '+c.f('set')); c.W('set','scoreboard players operation @s bt_nx = #n bt_s',c.S('bt_g',-61))
    c.W('feet2',NOJ,'execute if entity @s[tag=bt_sl] run return 0','execute if block ~ ~ ~ minecraft:water run return run '+FALL,'execute unless entity @e[type=minecraft:marker,tag=k25,tag=bt,distance=..1.3] run return run tag @s remove bt_on','execute if entity @s[tag=bt_on] run return 0','execute unless block ~ ~-1 ~ '+f'minecraft:{LVB[0]} unless block ~ ~-1 ~ minecraft:{LVB[1]} unless block ~ ~-1 ~ minecraft:{LVB[2]} run return 0','tag @s add bt_on','playsound minecraft:block.stone_pressure_plate.click_on block @s ~ ~ ~ 1 1','execute as @e[type=minecraft:marker,tag=k25,tag=bt,distance=..1.3,limit=1,sort=nearest] at @s run '+c.f('press'))
    fell(c,2); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_g 0']
# ───────── 26 거울 인형
FX=lambda n,i:2+i; GX=lambda n,i:-n-2+i
def room26():
    D=J(26); m=chain([(13,d['n']+8,8,0) for d in D]); m.D=D; m.tf=1; m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        n=d['n']; z0=a+4
        for F_,w,hole,s,g,b in((FX,d['벽'],[],d['들'],d['날'],'light_blue_concrete'),(GX,d['인형벽'],d['구멍'],None,d['인형날'],'pink_concrete')):
            x0=F_(n,0); box=(m.x>=x0-1)&(m.x<=x0+n)&(m.z>=z0-1)&(m.z<=z0+n); f=(m.x>=x0)&(m.x<x0+n)&(m.z>=z0)&(m.z<z0+n); m.f(box&~f&(m.y>=0)&(m.y<1),R('smooth_sandstone')); m.f(f&(m.y==-1),R('smooth_quartz')); m.f(f&(m.y==-1)&((m.x+m.z)%2==0),R(b)); m.keep|=f
            if F_ is FX: m.f(f&(m.y==-1)&((m.x+m.z)%2!=0),R('white_concrete'))
            for i,r in w: m.p(x0+i,0,z0+r,R('smooth_sandstone'))
            for i,r in hole: m.p(x0+i,-1,z0+r,R('black_concrete'))
            m.p(x0+g[0],-1,z0+g[1],R('gold_block'))
            if s: [m.p(x0+s[0],y,z0-1,AIR) for y in(0,1)]
    return fin(m,26,4)
def cmd26(c,m):
    st=[]; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        n=d['n']; z0=a+4; hx,hz=GX(n,d['인형들'][0])+.5,z0+d['인형들'][1]+.5; pu=f'@e[type=minecraft:armor_stand,tag=pu,tag=pg{k},distance=..115,limit=1]'; dy=lambda q:f'{{id:"minecraft:leather_{q}",count:1,components:{{"minecraft:dyed_color":16738740}}}}'
        st.append(f'summon minecraft:armor_stand {pos(hx,0,hz)} {{Tags:["pu","pg{k}"],NoGravity:1b,Invulnerable:1b,Marker:1b,NoBasePlate:1b,ShowArms:1b,DisabledSlots:4144959,equipment:{{head:{{id:"minecraft:carved_pumpkin",count:1}},chest:{dy("chestplate")},legs:{dy("leggings")},feet:{dy("boots")}}}}}')
        c.W(f'home{k}',f'execute at {c.CORE} run tp {pu} {pos(hx,0,hz)}')
        dn=c.done(k,fillc(FX(n,0),0,z0,FX(n,n-1),1,z0+n-1,'air'),fillc(FX(n,0),0,z0+n,FX(n,n-1),1,z0+n,'air'))
        for q,(x,z) in enumerate(D4):
            x,z=-x,(-z if d['세로뒤집힘'] else z); c.W(f'm{k}_{q}',f'execute as {pu} at @s if block ~{x} ~ ~{z} minecraft:air run tp @s ~{x} ~ ~{z}',f'execute as {pu} at @s if block ~ ~-1 ~ minecraft:black_concrete run scoreboard players set #bad bt_s 1')
        c.W(f'end{k}',f'execute if block ~ ~-1 ~ minecraft:gold_block at {pu} if block ~ ~-1 ~ minecraft:gold_block run '+dn)
        st.append(c.rule(k,('왼쪽 칸에 들어가면 인형이 거울처럼 따라 합니다\n둘이 함께 금빛 칸에 서면 문이 열립니다','인형이 검은 구멍에 빠지면 처음부터입니다','이번 인형은 앞뒤까지 거꾸로 움직입니다')[k-1],5.8)); st.append(c.label('들어가는 곳',FX(n,d['들'][0])+.5,2.6,z0-.5,'aqua',.9))
    c.W('mv',*[f'execute if score {c.CORE} bt_st matches {k} run '+c.f(f'mv{k}') for k in(1,2,3)])
    for k in(1,2,3): c.W(f'mv{k}',*[f'execute if score {a_} {op} {b_} run '+c.f(f'm{k}_{q}') for q,a_,op,b_ in((1,'#x bt_s','>','@s bt_ix'),(3,'#x bt_s','<','@s bt_ix'),(0,'#z bt_s','>','@s bt_iz'),(2,'#z bt_s','<','@s bt_iz'))],'playsound minecraft:block.wooden_button.click_on block @s ~ ~ ~ .4 1.5','execute if score #bad bt_s matches 1 run return run '+c.f('bad'),c.f(f'end{k}'))
    o=['execute store result score #x bt_s run data get entity @s Pos[0]','execute store result score #z bt_s run data get entity @s Pos[2]']; ix=['scoreboard players operation @s bt_ix = #x bt_s','scoreboard players operation @s bt_iz = #z bt_s']; home=[f'execute if score {c.CORE} bt_st matches {k} run '+c.f(f'home{k}') for k in(1,2,3)]
    c.W('bad','title @s actionbar '+c.tx('인형이 구멍에 빠졌습니다','red'),'playsound minecraft:entity.armor_stand.break block @s ~ ~ ~ 1 .8',FALL,'tag @s remove bt_drv',*home); c.W('out','tag @s remove bt_drv',*home); c.W('take','tag @s add bt_drv','# 번호가 바뀌면 앞 몰이꾼(끊겼다 돌아온 사람)은 무효',f'execute store result score @s bt_p run scoreboard players add {c.CORE} bt_p 1',*o,*ix,*home)
    c.W('feet2',NOJ,f'execute if entity @s[tag=bt_drv] unless score @s bt_p = {c.CORE} bt_p run tag @s remove bt_drv','scoreboard players set #in bt_s 0',*[f'execute if block ~ ~-1 ~ minecraft:{b} run scoreboard players set #in bt_s 1' for b in('light_blue_concrete','white_concrete','gold_block')],'execute if score #in bt_s matches 0 if entity @s[tag=bt_drv] run '+c.f('out'),'execute if score #in bt_s matches 0 run return 0',f'execute unless entity {c.A("tag=bt_drv,distance=..110")} run '+c.f('take'),'execute unless entity @s[tag=bt_drv] run return run title @s actionbar '+c.tx('인형은 한 사람만 따라 합니다','yellow'),*o,'scoreboard players set #bad bt_s 0','execute unless score #x bt_s = @s bt_ix run scoreboard players set #in bt_s 2','execute unless score #z bt_s = @s bt_iz run scoreboard players set #in bt_s 2','execute if score #in bt_s matches 2 run '+c.f('mv'),*ix); return st
# ───────── 27 시곗바늘 다리
import math
DIR=lambda i:(math.sin(i*math.pi/4),math.cos(i*math.pi/4)); HC=['orange_terracotta','light_blue_terracotta']; HMAT=lambda i:[(x,z) for x in range(-12,12) for z in range(-14,14) if (lambda u,v,s,c:abs(u*c-v*s)<(1.0 if i%2==0 else 1.25) and u*s+v*c>2.4 and (u*u+v*v)**.5<9.3)(x+.5,z+.5,*DIR(i))]
def room27():
    D=J(27); m=chain([(13,28,10,-9)]*2); m.D=D; m.fell=1; m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        zc=a+14; u,v=m.x+.5,m.z-zc+.5; fl=(m.y==-1)&(m.z>=a+3)&(m.z<=e-3); lg=np.zeros(m.V.shape,bool); r=np.hypot(u,v)
        for i in range(8):
            s,co=DIR(i); q=(np.abs(u*co-v*s)<2.6)&(u*s+v*co>9) if i%2==0 else np.hypot(u-10.4*s,v-10.4*co)<1.9; lg|=q
            if d['판'][i]:
                x,z=PLT(i); q2=(m.x>=x-1)&(m.x<=x)&(m.z>=zc+z-1)&(m.z<=zc+z)&(m.y==-1); p=d['판'][i]; b='orange_concrete' if not p[1] else 'light_blue_concrete' if not p[0] else 'white_concrete'; d.setdefault('px',{})[i]=(x,z,b)
        m.f(fl&lg,R('smooth_sandstone')); m.f(fl&(r<3.2),R('polished_deepslate')); m.f((m.y==-1)&(m.z>=a)&(m.z<=e)&(r<1.2),R('gold_block'))
        for i,(x,z,b) in d['px'].items(): m.f((m.x>=x-1)&(m.x<=x)&(m.z>=zc+z-1)&(m.z<=zc+z)&(m.y==-1),R(b))
    return fin(m,27,5)
PLT=lambda i:(6,-12) if i==4 else (round(11*DIR(i)[0]),round(11*DIR(i)[1])) if i%2==0 else (round(10.4*DIR(i)[0]),round(10.4*DIR(i)[1]))
def cmd27(c,m):
    st=[]; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        zc=a+14
        for h in(0,1):
            for i in range(8): c.W(f'h{k}_{h}{i}',*[f'execute if block {pos(x,-1,zc+z)} minecraft:air run setblock {pos(x,-1,zc+z)} minecraft:{HC[h]}' for x,z in HMAT(i)])
        c.W(f'draw{k}',*[fillc(-12,-1,a+3,11,-1,e-3,'air',b) for b in HC],*[f'execute if score @s bt_hr matches {i} run '+c.f(f'h{k}_1{i}') for i in range(8)],*[f'execute if score @s bt_hl matches {i} run '+c.f(f'h{k}_0{i}') for i in range(8)])
        INIT(c,k,c.f(f'reset{k}')); c.W(f'reset{k}',c.S('bt_hl',d['긴']),c.S('bt_hr',d['짧은']),c.f(f'draw{k}')); core+=[init(c,k),c.reach(k,e-1)]
        for i,(x,z,b) in d['px'].items():
            p=d['판'][i]; st+=c.k(k,i,x,0,zc+z,'pl'); tx=[f'{n} 바늘 {"반시계" if v>0 else "시계"} {abs(v)}칸' for n,v in(('주황',p[0]),('하늘',p[1])) if v]; st.append(c.label('\n'.join(tx),x,1.5,zc+z,'white',.85))
            c.W(f'p{k}_{i}',f'scoreboard players add @s bt_hl {p[0]%8}',f'scoreboard players add @s bt_hr {p[1]%8}',*[f'execute if score @s {o} matches 8.. run scoreboard players remove @s {o} 8' for o in('bt_hl','bt_hr')],c.f(f'draw{k}'),c.snd('block.anvil.land',1.6,.3))
        st.append(c.rule(k,('색판을 밟으면 같은 색 시곗바늘이 돌아갑니다\n바늘을 다리 삼아 가운데를 지나 건너편으로','두 바늘을 번갈아 다리로 쓰세요\n떨어지면 시계가 처음으로 돌아갑니다')[k-1],7))
    c.W('feet2',NOJ,'execute unless entity @e[type=minecraft:marker,tag=k27,tag=pl,distance=..1.6] run return run tag @s remove bt_on','execute if entity @s[tag=bt_on] run return 0','execute unless entity @e[type=minecraft:marker,tag=k27,tag=pl,distance=..1.1] run return 0','tag @s add bt_on','execute as @e[type=minecraft:marker,tag=k27,tag=pl,distance=..1.1,limit=1,sort=nearest] run '+c.f('press')); c.W('press',*[f'execute if entity @s[tag=g{k},tag=i{i}] as {c.CORE} at @s if score @s bt_st matches {k} run return run '+c.f(f'p{k}_{i}') for k,d in enumerate(m.D,1) for i in d['px']])
    fell(c,2); c.W('core2',*core); return st
# ───────── 28 거짓말하는 석상
SC=['red_wool','blue_wool','yellow_wool','lime_wool','white_wool']; SN=['붉은','푸른','노란','초록','흰']; ST5=lambda n,i:(n-1)*5//2-5*i-(0 if i<n/2 else 1)
def room28():
    D=J(28); m=chain([(13,14,9,0)]*3); m.D=D
    for d,(a,e) in zip(D,m.st):
        for i in range(d['n']):
            x=ST5(d['n'],i); [m.p(x,y,a+9,R(b)) for y,b in((0,'chiseled_stone_bricks'),(1,SC[i]),(2,'carved_pumpkin'))]; m.p(x,2,a+9,B('carved_pumpkin',facing='north')); m.f((np.abs(m.x-x)<=1)&(np.abs(m.z-a-9)<=1)&(m.y==-1),R('polished_deepslate'))
    return fin(m,28,4)
def cmd28(c,m):
    st=[]; core=[c.IF('bt_t','1..','scoreboard players remove @s bt_t 1')]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        n=d['n']
        for i in range(n): x=ST5(n,i); st+=c.q(k,i,x+.5,0,a+9.5,1.1,3.05); st.append(lab(c,f'say sy{k}_{i}','…',x+.5,3.5+(.9 if i%2 else 0),a+9.3,('red','blue','yellow','green','white')[i],.82))
        for v,q in enumerate(d['판']): c.W(f'v{k}_{v}',*[f'data merge entity @e[type=minecraft:text_display,tag=sy{k}_{i},distance=..115,limit=1] {{text:{c.tx(s,("red","aqua","yellow","green","white")[i])}}}' for i,s in enumerate(q['말'])])
        c.W(f'new{k}','scoreboard players operation #o bt_s = @s bt_k','execute store result score @s bt_k run random value 0..4','execute if score @s bt_k = #o bt_s run scoreboard players add @s bt_k 1',c.IF('bt_k','5..',c.S('bt_k',0)),*[c.IF('bt_k',v,c.f(f'v{k}_{v}')) for v in range(5)]); INIT(c,k,c.S('bt_n',0),c.S('bt_t',0),c.f(f'new{k}')); core.append(init(c,k)); need=2
        c.W(f'ok{k}','scoreboard players add @s bt_n 1',c.IF('bt_n',f'{need}..','return run '+c.done(k)),c.f(f'new{k}'),c.say('l_ok','맞습니다! 한 번 더 맞히면 문이 열립니다','green','entity.experience_orb.pickup')); c.W(f'no{k}',c.S('bt_n',0),c.S('bt_t',160),c.f(f'new{k}'),c.say('l_no','아닙니다. 석상들이 말을 바꿉니다. 8초 뒤 다시 고르세요','red','block.note_block.bass'))
        c.W(f'cl{k}',f'execute if score {c.CORE} bt_t matches 1.. run return run '+c.say('l_wait','석상들이 아직 입을 다물고 있습니다','gray'),'scoreboard players operation #a bt_s = @s bt_i',f'execute as {c.CORE} at @s run '+c.f(f'an{k}')); c.W(f'an{k}',*[f'execute if score @s bt_k matches {v} if score #a bt_s matches {q["답"]} run return run '+c.f(f'ok{k}') for v,q in enumerate(d['판'])],c.f(f'no{k}'))
        st.append(c.rule(k,(f'셋 가운데 꼭 둘이 거짓말을 합니다\n증표를 가진 석상을 누르세요. 잇따라 두 번 맞혀야 합니다','넷 가운데 꼭 둘이 거짓말을 합니다','다섯 가운데 꼭 셋이 거짓말을 합니다')[k-1],7.2,1.15))
    c.W('click',*[f'execute if entity @s[tag=g{k}] run return run '+c.f(f'cl{k}') for k in(1,2,3)]); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} {o} 0' for o in('bt_t','bt_n','bt_k')]
# ───────── 29 항아리 속 스위치
PX=lambda W,i:(-8+3*i if W==6 else -6+3*i)
def room29():
    D=J(29); m=chain([(10,3*d['H']+5,8,0) for d in D]); m.D=D
    for d,(a,e) in zip(D,m.st):
        for i in range(d['W']):
            for r in range(d['H']): m.p(PX(d['W'],i),0,a+3+3*r,B('decorated_pot',cracked='false',facing='north',waterlogged='false')); m.p(PX(d['W'],i),-1,a+3+3*r,R('polished_tuff'))
    return fin(m,29,4)
TRY=lambda d:d['번']+d['수']
def cmd29(c,m):
    st=['scoreboard players set #-1 bt_s -1']; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        W,H,S_=d['W'],d['H'],d['수']; TT=f'@e[type=minecraft:text_display,tag=nt,tag=ng{k},distance=..115]'
        for i in range(W):
            for r in range(H): x,z=PX(W,i)+.5,a+3.5+3*r; st+=c.q(k,i*H+r,x,0,z,1.05,1.35,bt_ix=i,bt_iz=r); st.append(lab(c,f'nt ng{k}','',x,1.45,z,'white',1.5))
        c.W(f'new{k}',f'tag {c.E(k)} remove op',f'data merge entity {TT} {{text:""}}'.replace('data merge entity '+TT,'execute as '+TT+' run data merge entity @s'),f'execute as {c.E(k)} at @s run setblock ~ ~-1 ~ minecraft:polished_tuff',c.S('bt_n',0),c.S('bt_b',TRY(d)),c.f(f'hide{k}')); same=[f'execute if score @s bt_m{i} = @s bt_m{j} if score @s bt_m{i+3} = @s bt_m{j+3} run return run '+c.f(f'hide{k}') for i in range(S_) for j in range(i)]
        c.W(f'hide{k}',*[s for j in range(3) for s in((f'execute store result score @s bt_m{j} run random value 0..{W-1}',f'execute store result score @s bt_m{j+3} run random value 0..{H-1}') if j<S_ else (c.S(f'bt_m{j}',99),c.S(f'bt_m{j+3}',99)))],*same); INIT(c,k,c.f(f'new{k}')); core.append(init(c,k))
        c.W(f'cl{k}','execute if entity @s[tag=op] run return 0','tag @s add op','scoreboard players set #d bt_s 99',*[s for j in range(S_) for s in(f'scoreboard players operation #a bt_s = @s bt_ix',f'scoreboard players operation #a bt_s -= {c.CORE} bt_m{j}','execute if score #a bt_s matches ..-1 run scoreboard players operation #a bt_s *= #-1 bt_s',f'scoreboard players operation #b bt_s = @s bt_iz',f'scoreboard players operation #b bt_s -= {c.CORE} bt_m{j+3}','execute if score #b bt_s matches ..-1 run scoreboard players operation #b bt_s *= #-1 bt_s','scoreboard players operation #a bt_s += #b bt_s',f'execute if score #a bt_s matches 0 run scoreboard players set {c.CORE} bt_m{j} 99','scoreboard players operation #d bt_s < #a bt_s')],f'scoreboard players remove {c.CORE} bt_b 1','execute if score #d bt_s matches 0 run return run '+c.f(f'hit{k}'),*[f'execute if score #d bt_s matches {v} as @e[type=minecraft:text_display,tag=nt,distance=..2,limit=1,sort=nearest] run data merge entity @s {{text:{c.tx(str(v),"yellow" if v<3 else "white")}}}' for v in range(1,W+H)],'playsound minecraft:block.decorated_pot.insert block @a[distance=..16] ~ ~ ~ 1 1',f'execute as {c.CORE} at @s run '+c.f(f'left{k}'))
        js=json.dumps([{'text':'남은 횟수 ','color':'gold'},{'score':{'name':c.CORE,'objective':'bt_b'},'color':'white'},{'text':f'   찾은 스위치 ','color':'aqua'},{'score':{'name':c.CORE,'objective':'bt_n'},'color':'white'},{'text':f' / {S_}','color':'gray'}],ensure_ascii=False); c.w(f'say/j{k}','title @s actionbar '+js)
        c.W(f'left{k}',f'execute as {c.near} at @s run '+c.fn(f'say/j{k}'),c.IF('bt_b','..0',c.f(f'over{k}'))); c.W(f'over{k}',c.f(f'new{k}'),c.say('j_over','다 썼습니다. 스위치가 다른 항아리로 옮겨 갔습니다','red','block.note_block.bass'))
        c.W(f'hit{k}','setblock ~ ~-1 ~ minecraft:sea_lantern',f'execute as @e[type=minecraft:text_display,tag=nt,distance=..2,limit=1,sort=nearest] run data merge entity @s {{text:{c.tx("찾음","green")}}}','playsound minecraft:block.beacon.power_select block @a[distance=..30] ~ ~ ~ 1 1.4',f'execute as {c.CORE} at @s run '+c.f(f'got{k}')); c.W(f'got{k}','scoreboard players add @s bt_n 1',c.IF('bt_n',f'{S_}..','return run '+c.done(k)),c.f(f'left{k}'))
        st.append(c.rule(k,(f'항아리를 누르면 숨은 스위치까지 몇 칸인지 나옵니다\n앞뒤와 양옆으로 센 칸 수입니다. {TRY(d)}번 안에 찾으세요',f'스위치가 둘입니다. 숫자는 가까운 쪽까지의 칸 수\n{TRY(d)}번 안에 모두 찾으세요',f'스위치가 셋입니다. {TRY(d)}번 안에 모두 찾으세요')[k-1],5.8,1.1))
    c.W('click',*[f'execute if entity @s[tag=g{k}] run return run '+c.f(f'cl{k}') for k in(1,2,3)]); c.W('core2',*core); return st
# ───────── 30 대포 섬
KX=[-10,-4,3,9]; KZ=lambda a,r:a+7+6*r
def room30():
    D=J(30); m=chain([(13,10+6*d['R'],15,-9) for d in D]); m.D=D; m.fell=1; m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        for i,r,q,red,sw in d['쪽']:
            x,z=KX[i],KZ(a,r); m.f((np.abs(m.x-x)<=1)&(np.abs(m.z-z)<=1)&(m.y==-1),R('red_terracotta' if red else 'smooth_quartz')); m.f((np.abs(m.x-x)<=1)&(np.abs(m.z-z)<=1)&(m.y==-2),R('polished_andesite')); m.p(x,-1,z,arrow(q)); sw and m.p(x-1,-1,z+1,R('lapis_block'))
        m.p(KX[d['들']],-1,a+1,arrow(0))
    return fin(m,30,6)
def cmd30(c,m):
    st=[]; core=[]; combo={}
    def cb(dx,dz,drop=0): return combo.setdefault((dx,dz,drop),len(combo))
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        I={(i,r) for i,r,*_ in d['쪽']}; mk=[]
        def shot_(i,r,q):          # (dx,dz,빈 곳)
            x,z=KX[i],(a+1 if r<0 else KZ(a,r)); u,v=i,r
            while 1:
                u+=D4[q][0]; v+=D4[q][1]
                if (u,v) in I: return KX[u]-x,KZ(a,v)-1-z,0
                if v==d['R']: return 0,e-1-z,0
                if not(0<=u<4 and 0<=v<d['R']): break
            n=4
            if q==1: n=min(n,12-x)
            if q==3: n=min(n,x+13)
            return D4[q][0]*n,D4[q][1]*n,1
        for n,(i,r,q,red,sw) in enumerate(d['쪽']): st+=c.k(k,n,KX[i]+.5,0,KZ(a,r)+.5,'cn'+(' red' if red else ''),bt_dr=q,**{f'bt_m{j}':cb(*shot_(i,r,j)) for j in range(4)})
        st+=c.k(k,99,KX[d['들']]+.5,0,a+1.5,'cn',bt_dr=0,**{f'bt_m{j}':cb(*shot_(d['들'],-1,0)) for j in range(4)})
        c.W(f'reset{k}',f'execute if score @s bt_ro matches 1..3 run '+c.f(f'turn{k}'),f'execute if score @s bt_ro matches 1..3 run '+c.f(f'reset{k}')); c.W(f'turn{k}','scoreboard players add @s bt_ro 1',c.IF('bt_ro','4..',c.S('bt_ro',0)),f'execute as {c.E(k,"tag=red","k")} at @s run '+c.f('rot')); INIT(c,k,c.S('bt_ro',0)); core+=[init(c,k),c.reach(k,e-1.4)]
        st.append(c.rule(k,('화살판에 1초 서면 그쪽으로 쏘아 올립니다\n푸른 칸을 밟으면 붉은 섬의 화살이 모두 돌아갑니다','아무 섬도 없는 쪽으로 쏘면 떨어집니다\n떨어지면 화살도 처음으로 돌아갑니다')[k-1],8.5))
    c.W('rot','scoreboard players add @s bt_dr 1',c.IF('bt_dr','4..',c.S('bt_dr',0)),*[f'execute if score @s bt_dr matches {q} run setblock ~ ~-1 ~ minecraft:{ARW}[facing={AF[q]}]' for q in range(4)])
    hd=kit(c,'sl30',2); core.append(SL('sl30')+c.f('sled')); L=[]
    for (dx,dz,drop),i in combo.items():
        ds=math.hypot(dx,dz); T=round(11+ds*1.05); Hh=2.2+ds*.22; y=[4*Hh*(t/T)*(1-t/T) for t in range(T+1)]; c.W(f'fly{i}',*[f'execute if score @s bt_v matches {t} run tp @s {n_(dx/T)} {n_(y[t]-y[t-1])} {n_(dz/T)}' for t in range(1,T+1)],f'execute if score @s bt_v matches 1 on passengers run title @s actionbar ""',f'execute if score @s bt_v matches {T+3}.. run '+c.f('rest' if not drop else 'rest')); L.append(f'execute if score @s bt_a matches {i} run return run '+c.f(f'fly{i}'))
    c.W('sled',*hd,'scoreboard players add @s bt_v 1',*L); CN_='@e[type=minecraft:marker,tag=k30,tag=cn,distance=..%s,limit=1,sort=nearest]'
    c.W('feet2',NOJ,'execute if entity @s[tag=bt_sl] run return 0','execute unless block ~ ~-1 ~ minecraft:lapis_block run tag @s remove bt_on','execute if block ~ ~-1 ~ minecraft:lapis_block unless entity @s[tag=bt_on] run '+c.f('sw'),f'execute unless block ~ ~-1 ~ minecraft:{ARW} run return run '+c.S('bt_v',0),'scoreboard players add @s bt_v 1','execute if score @s bt_v matches 1 run playsound minecraft:entity.tnt.primed block @a[distance=..16] ~ ~ ~ .8 1.4','execute if score @s bt_v matches 1 run title @s actionbar '+c.tx('곧 쏩니다…','gold'),'execute if score @s bt_v matches 20.. run '+c.f('fire'))
    c.W('fire',c.S('bt_v',0),*[f'execute as {CN_%"1.2"} if score @s bt_dr matches {j} run scoreboard players operation #a bt_s = @s bt_m{j}' for j in range(4)],'scoreboard players operation @s bt_a = #a bt_s','playsound minecraft:entity.generic.explode block @a[distance=..30] ~ ~ ~ .7 1.3','particle minecraft:campfire_cosy_smoke ~ ~.3 ~ .4 .2 .4 .02 14',f'execute at {CN_%"1.2"} run tp @s ~ ~ ~','execute at @s run '+c.f('ride'))
    c.W('sw','tag @s add bt_on',f'execute as {c.CORE} at @s run '+c.f('swc'),'playsound minecraft:block.piston.contract block @a[distance=..30] ~ ~ ~ 1 1.2'); c.W('swc',*[f'execute if score @s bt_st matches {k} run return run '+c.f(f'turn{k}') for k in(1,2)]); fell(c,2); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_ro 0']
# ───────── 31 바위 다리
def room31():
    D=J(31); m=chain([(9,d['H']+6,8,0) for d in D]); m.D=D; m.fall=-2; m.tf=1; m.keep=np.zeros(m.V.shape,bool)
    for k,(d,(a,e)) in enumerate(zip(D,m.st)):
        W,H=d['W'],d['H']; h=W//2; z0=a+4; g=(m.x>=-h)&(m.x<W-h)&(m.z>=z0)&(m.z<z0+H); m.f((m.z>=z0)&(m.z<z0+H)&m.A&(m.y<3)&~g,R('smooth_basalt')); m.f(g&(m.y==-1),R('smooth_stone')); m.f(g&(m.y==-1)&((m.x+m.z)%2==0),R('light_gray_terracotta')); m.keep|=g
        for r in d['용암']: q=g&(m.z==z0+r); m.f(q&(m.y==-1),AIR); m.f(q&(m.y==-2),B('lava',level='0')); m.f(q&(m.y==-3),R('polished_blackstone')); m.on|=q&(m.y>=-3)
        for i,r in d['벽']: [m.p(i-h,y,z0+r,R('stone_bricks')) for y in(0,1)]
        for i,r in d['바위']: m.p(i-h,0,z0+r,R('mossy_cobblestone'))
        resetpad(m,k)
    return fin(m,31,4)
def cmd31(c,m):
    st=[]; core=[]; bb='mossy_cobblestone'
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        W,H=d['W'],d['H']; h=W//2; z0=a+4; hm=[]
        for i,(x,r) in enumerate(d['바위']): st+=c.q(k,i,x-h+.5,0,z0+.5+r,1.04,1.04); hm+=[f'tp {c.E(k,f"tag=i{i}")} {pos(x-h+.5,0,z0+.5+r)}',f'setblock {pos(x-h,0,z0+r)} minecraft:{bb}']
        c.W(f'reset{k}',fillc(-h,0,z0,W-h-1,0,z0+H-1,'air',bb),*[fillc(-h,-1,z0+r,W-h-1,-1,z0+r,'air') for r in d['용암']],*hm); core.append(c.reach(k,e-1)); st.append(c.rule(k,('바위 바로 뒤에 서서 누르면 한 칸 밀립니다\n용암에 빠뜨리면 디딤돌이 됩니다','당길 수는 없습니다. 막히면 노란 판에서 처음부터','바위 하나도 허투루 쓸 수 없습니다')[k-1],5.8))
    c.W('click',*[f'execute positioned ~{-x} ~ ~{-z} if entity @a[tag=pusher,distance=..0.98] at @s run return run '+c.f(f'go{q}') for q,(x,z) in enumerate(D4)],'title @a[tag=pusher] actionbar '+c.tx('바위 바로 뒤에 서서 누르세요','yellow'))
    for q,(x,z) in enumerate(D4): c.W(f'go{q}',f'execute positioned ~{x} ~ ~{z} if entity {c.A("dx=0,dy=0,dz=0")} run return 0' if 0 else f'execute unless block ~{x} ~ ~{z} minecraft:air run return run playsound minecraft:block.stone.hit block @a[distance=..12] ~ ~ ~ 1 .6',f'execute if block ~{x} ~-1 ~{z} minecraft:air run return run '+c.f(f'sk{q}'),*[f'execute if block ~{x} ~-1 ~{z} minecraft:{b} run return run '+c.f(f'mv{q}') for b in('smooth_stone','light_gray_terracotta','cobblestone')]); c.W(f'mv{q}','setblock ~ ~ ~ minecraft:air',f'setblock ~{x} ~ ~{z} minecraft:{bb}',f'tp @s ~{x} ~ ~{z}','playsound minecraft:block.grindstone.use block @a[distance=..16] ~ ~ ~ .5 .7'); c.W(f'sk{q}','setblock ~ ~ ~ minecraft:air',f'setblock ~{x} ~-1 ~{z} minecraft:cobblestone','playsound minecraft:block.lava.extinguish block @a[distance=..24] ~ ~ ~ 1 .8',f'particle minecraft:lava ~{x} ~ ~{z} .3 .1 .3 0 12','tp @s ~ ~-40 ~')
    c.W('feet2',NOJ,'effect give @s minecraft:fire_resistance 3 0 true','# 달려서 용암을 넘지 못하게','execute if block ~ ~-1 ~ minecraft:air if block ~ ~-2 ~ minecraft:lava run '+FALL,'execute if block ~ ~-1 ~ minecraft:lava run '+FALL); c.W('core2',*core); return st
# ───────── 32 파수꾼의 눈길
CX=lambda i:-8+2*i
def room32():
    D=J(32); m=chain([(8,2*d['H']+6,8,0) for d in D]); m.D=D; m.tf=1; m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        g=(m.ax<8)&(m.z>=a+3)&(m.z<a+3+2*d['H']); m.f(g&(m.y==-1),R('polished_deepslate')); m.f(g&(m.y==-1)&(((m.x//2)+((m.z-a-3)//2))%2==0),R('deepslate_tiles')); m.f(g&(m.y==-2),R('sea_lantern')); m.keep|=g; q=lambda c:(m.x>=CX(c[0]))&(m.x<=CX(c[0])+1)&(m.z>=a+3+2*c[1])&(m.z<=a+4+2*c[1])
        for c in d['기둥']: m.f(q(c)&(m.y>=0)&(m.y<3),R('smooth_sandstone'))
        for i,r,ks in d['파수꾼']: m.f(q((i,r))&(m.y==0),R('chiseled_sandstone')); m.f(q((i,r))&(m.y==1),B('jack_o_lantern',facing=['south','east','north','west'][ks[0]]))
        for c,b in((d['들'],'gold_block'),(d['날'],'gold_block')): m.f(q(c)&(m.y==-1),R(b))
    return fin(m,32,4)
def cmd32(c,m):
    st=[]; core=['scoreboard players add @s bt_t 1',c.IF('bt_t','144..',c.S('bt_t',0))]; FC=['south','east','north','west']
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        L=[set(map(tuple,x)) for x in d['빛']]; f=lambda cs,b:[fillc(CX(i),-1,a+3+2*r,CX(i)+1,-1,a+4+2*r,b) for i,r in sorted(cs)]; gold={tuple(d['날']),tuple(d['들'])}; base=lambda cs:[s for q in cs for s in f([q],'gold_block' if q in gold else 'deepslate_tiles' if ((CX(q[0])//2)+q[1])%2==0 else 'polished_deepslate')]
        for p in range(4):
            c.W(f'ph{k}_{p}',*base(L[p-1]-L[p]),*f(L[p],'red_stained_glass'),*[s for i,r,ks in d['파수꾼'] for s in(fillc(CX(i),1,a+3+2*r,CX(i)+1,1,a+4+2*r,f'jack_o_lantern[facing={FC[ks[p]]}]'),)],c.snd('block.note_block.hat',.8,.5)); c.W(f'wn{k}_{p}',*f(L[(p+1)%4]-L[p],'orange_stained_glass'))
            core+=[f'execute if score @s bt_st matches {k} if score @s bt_t matches {36*p} run '+c.f(f'ph{k}_{p}'),f'execute if score @s bt_st matches {k} if score @s bt_t matches {36*p+22} run '+c.f(f'wn{k}_{p}')]
        INIT(c,k,c.f(f'ph{k}_0'),c.S('bt_t',0)); core+=[init(c,k),c.reach(k,e-1)]; st.append(c.rule(k,('붉은 바닥은 파수꾼이 보고 있는 자리입니다\n주황으로 바뀌면 곧 그곳을 봅니다','기둥 뒤에 숨어 박자를 기다리세요','네 박자가 되풀이됩니다. 먼저 지켜보세요')[k-1],5.8))
    c.W('feet2',NOJ,'execute if block ~ ~-1 ~ minecraft:red_stained_glass run '+c.f('seen')); c.W('seen',FALL,'title @s actionbar '+c.tx('파수꾼에게 들켰습니다','red'),'playsound minecraft:block.bell.use block @s ~ ~ ~ 1 .6'); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_t 0']
# ───────── 33 양 떼 몰기
PEN={0:('lime_wool',5,11),1:('gray_wool',-12,-6)}          # 흰 양 우리(왼쪽), 검은 양 우리(오른쪽)
def pens(d,a,e): return [(q,*PEN[q],e-6,e-2) for q in range(2 if d['검'] else 1)]
def room33():
    D=J(33); m=chain([(13,d['깊이'],9,0) for d in D]); m.D=D; fn_=lambda **k:B('oak_fence',**{**dict(north='false',south='false',east='false',west='false',waterlogged='false'),**k})
    for k,(d,(a,e)) in enumerate(zip(D,m.st)):
        m.f((m.ax<13)&(m.z>=a+3)&(m.z<=e-1)&(m.y==-1),B('grass_block',snowy='false'))
        for q,b,x0,x1,z0,z1 in pens(d,a,e):
            m.f((m.x>=x0)&(m.x<=x1)&(m.z>=z0)&(m.z<=z1)&(m.y==-1),R(b))
            for x in range(x0-1,x1+2):
                if -13<=x<=12:
                    if not x0+1<=x<=x1-1: m.p(x,0,z0-1,fn_(east='true',west='true'))
                    m.p(x,0,z1+1,fn_(east='true',west='true'))
            for z in range(z0-1,z1+2):
                for x in(x0-1,x1+1):
                    if -13<=x<=12: m.p(x,0,z,fn_(north='true',south='true'))
        for x,z in FEN[k]: m.p(x,0,a+z,R('hay_block'))
        resetpad(m,k)
    return fin(m,33,4)
FEN=[[(-7,9),(-6,9),(2,9),(3,9),(4,9)],[(-1,8),(0,8),(-8,13),(-7,13),(6,12),(7,12),(-2,17),(1,17)]]
def cmd33(c,m):
    st=[]; core=[]; GR=['grass_block','lime_wool','gray_wool']; SX_=[(-8,7),(6,7),(-1,11),(7,10),(-9,11)]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        kinds=[0]*d['흰']+[1]*d['검']; hm=[]
        for i,b in enumerate(kinds): x,z=SX_[i]; st.append(f'summon minecraft:sheep {pos(x+.5,0,a+z+.5)} {{Tags:["sh","sh{k}","n{i}","kd{b}"],NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Color:{15*b}b,DeathLootTable:"minecraft:empty"}}'); hm.append(f'tp @e[type=minecraft:sheep,tag=sh{k},tag=n{i},distance=..115] {pos(x+.5,0,a+z+.5)}')
        c.W(f'reset{k}',*hm,f'tag @e[type=minecraft:sheep,tag=sh{k},distance=..115] remove in'); core+=[f'execute if score @s bt_st matches {k} as @e[type=minecraft:sheep,tag=sh{k},tag=!in,distance=..115] at @s run '+c.f('sheep'),f'execute if score @s bt_st matches {k} unless entity @e[type=minecraft:sheep,tag=sh{k},tag=!in,distance=..115] run '+c.done(k)]
        st.append(c.rule(k,('다가가면 양이 반대쪽으로 달아납니다\n양 셋을 왼쪽 연두 우리에 넣으세요','흰 양은 왼쪽 연두 우리, 검은 양은 오른쪽 잿빛 우리')[k-1],5.8))
    A_=(0,45,-45,80,-80)
    c.W('sheep',*[f'execute if entity @s[tag=kd{q}] if block ~ ~-1 ~ minecraft:{PEN[q][0]} run return run '+c.f('in') for q in(0,1)],'execute facing entity '+c.A('distance=..4.6,limit=1,sort=nearest')+' feet rotated ~180 0 if entity '+c.A('distance=..4.6')+' run '+c.f('flee'))
    c.W('flee',*[f'execute rotated ~{q} 0 if block ^ ^ ^.75 minecraft:air if block ^.35 ^ ^.6 minecraft:air if block ^-.35 ^ ^.6 minecraft:air if block ^ ^-1 ^.75 minecraft:{b} run return run tp @s ^ ^ ^.15 ~ 0' for q in A_ for b in GR])
    c.W('in','tag @s add in','tp @s ~ ~ ~1.2','playsound minecraft:entity.sheep.ambient neutral @a[distance=..30] ~ ~ ~ 1 1.3','particle minecraft:happy_villager ~ ~1 ~ .5 .5 .5 0 10',c.snd('entity.experience_orb.pickup',1.2)); c.W('core2',*core); return st
# ───────── 34 색 자물쇠
KC=['orange','lime','light_blue','purple','white','pink']; SLX=lambda n,s:(n-1)-2*s
def room34():
    D=J(34); m=chain([(12,13,12,0)]*3); m.D=D
    for d,(a,e) in zip(D,m.st):
        for s in range(d['칸']): x=SLX(d['칸'],s); m.p(x,0,a+6,R('chiseled_sandstone')); m.p(x,1,a+6,R(KC[0]+'_concrete'))
        m.p(-6,0,a+6,R('chiseled_sandstone')); m.p(-6,1,a+6,R('gold_block')); m.f((m.z==e)&(m.x>=2)&(m.x<=12)&(m.y>=0)&(m.y<=9),R('polished_deepslate')); m.f((m.z==e)&(m.x>=3)&(m.x<=11)&(m.y>=1)&(m.y<=8),R('black_concrete'))
        lights(m,[(x,y,e-2) for x in(5,9) for y in(2,6)],12)
    return fin(m,34,4)
def cmd34(c,m):
    st=[]; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        n,K_=d['칸'],d['색']; rw=c.E(k,'tag=rw','k').replace('distance','limit=1,distance')
        st+=c.k(k,50,0,1,e+.5,'rw')
        for s in range(n): st+=c.q(k,s,SLX(n,s)+.5,0,a+6.5,1.05,2.05,'sl',bt_v=0)
        st+=c.q(k,20,-5.5,0,a+6.5,1.1,2.1,'chk'); st.append(c.label('맞춰 보기',-5.5,2.4,a+6.5,'gold',1.)); st.append(c.label('초록 = 색과 자리가 모두 맞음\n노랑 = 색은 있지만 자리가 다름',7.5,10.2,e-.4,'white',.9))
        c.W(f'new{k}',*[f'execute store result score @s bt_m{s} run random value 0..{K_-1}' for s in range(n)],fillc(3,1,e,11,8,e,'black_concrete'),f'tp {rw} {pos(0,1,e+.5)}',c.S('bt_n',0)); INIT(c,k,c.f(f'new{k}')); core.append(init(c,k))
        c.W(f'cy{k}','scoreboard players add @s bt_v 1',c.IF('bt_v',f'{K_}..',c.S('bt_v',0)),*[f'execute if score @s bt_v matches {v} run setblock ~ ~1 ~ minecraft:{KC[v]}_concrete' for v in range(K_)],'playsound minecraft:block.wooden_button.click_on block @a[distance=..16] ~ ~ ~ .7 1.4')
        T=[f'scoreboard players operation #g{s} bt_s = {c.E(k,f"tag=sl,tag=i{s}").replace("distance","limit=1,distance")} bt_v' for s in range(n)]+['scoreboard players set #e bt_s 0','scoreboard players set #t bt_s 0']+[f'execute if score #g{s} bt_s = @s bt_m{s} run scoreboard players add #e bt_s 1' for s in range(n)]
        for v in range(K_): T+=['scoreboard players set #p bt_s 0','scoreboard players set #q bt_s 0']+[f'execute if score #g{s} bt_s matches {v} run scoreboard players add #p bt_s 1' for s in range(n)]+[f'execute if score @s bt_m{s} matches {v} run scoreboard players add #q bt_s 1' for s in range(n)]+['scoreboard players operation #p bt_s < #q bt_s','scoreboard players operation #t bt_s += #p bt_s']
        T+=[f'execute as {rw} at @s run '+c.f(f'row{k}'),'scoreboard players add @s bt_n 1',f'execute if score #e bt_s matches {n} run return run '+c.done(k),c.IF('bt_n','8..','return run '+c.f(f'over{k}')),c.snd('block.note_block.pling',1.)]; c.W(f'ck{k}',*T); c.W(f'over{k}',c.f(f'new{k}'),c.say('m_over','여덟 번을 다 썼습니다. 색 조합이 바뀌었습니다','red','block.note_block.bass'))
        c.W(f'row{k}',*[f'execute if score #g{s} bt_s matches {v} run setblock ~{11-s} ~ ~-.5 minecraft:{KC[v]}_concrete' for s in range(n) for v in range(K_)],*[f'execute if score #t bt_s matches {j+1}.. run {PG(n,j,"ochre_froglight")}' for j in range(n)],*[f'execute if score #e bt_s matches {j+1}.. run {PG(n,j,"verdant_froglight")}' for j in range(n)],'tp @s ~ ~1 ~')
        st.append(c.rule(k,(f'색 기둥을 눌러 셋을 고르고 금빛 기둥을 누르세요\n같은 색이 여러 번 나올 수 있습니다. 여덟 번 안에','이번에는 네 자리, 다섯 색입니다','네 자리, 여섯 색입니다')[k-1],7,1.15))
    c.W('click',*[f'execute if entity @s[tag=chk,tag=g{k}] as {c.CORE} at @s run return run '+c.f(f'ck{k}') for k in(1,2,3)],*[f'execute if entity @s[tag=g{k}] run return run '+c.f(f'cy{k}') for k in(1,2,3)]); c.W('core2',*core); return st
def PG(n,j,b): return f'setblock ~{10-n-j} ~ ~-.5 minecraft:{b}'          # 고른 색 11.., 한 칸 띄고 불빛
# ───────── 35 보이지 않는 벽
def lines35(d,flip=0):          # 벽 칸 (x,z 상대) 목록: 칸 n×n, 간격 3
    n=d['n']; op={tuple(map(tuple,q)) for q in d['뚫림']}; W=set(); F=(lambda i,r:(i,r)) if flip==0 else (lambda i,r:(n-1-i,r)) if flip==1 else (lambda i,r:(n-1-i,n-1-r)); S=3*n+1
    G=np.ones((S,S),bool)
    for i in range(n):
        for r in range(n):
            u,v=F(i,r); G[3*u+1:3*u+3,3*v+1:3*v+3]=False
    for p,q in op:
        (a,b),(c,e)=F(*p),F(*q); G[3*min(a,c)+1:3*max(a,c)+3,3*min(b,e)+1:3*max(b,e)+3]=False
    e0=(0 if flip<2 else S-1); u=F(d['들'],0); G[3*u[0]+1:3*u[0]+3,e0]=False; u=F(d['날'],n-1); G[3*u[0]+1:3*u[0]+3,S-1-e0]=False
    return G
def room35():
    D=J(35); m=chain([(8,21,8,-7)]*3,pre=3,post=2); m.D=D; bar=R('barrier'); m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        z0=a+3; m.f((m.y==-1)&(m.z>=z0)&(m.z<=z0+15)&(m.ax<8),R('glass')); m.f((m.y==-8)&(m.z>=z0)&(m.z<=z0+15)&(m.ax<8),R('black_concrete')); up,dn=lines35(d),lines35(d,d['뒤집힘'])
        for x in range(16):
            for z in range(16):
                if up[x,z]: [m.p(x-8,y,z0+z,bar) for y in(0,1,2)]
                if dn[x,z]: [m.p(x-8,y,z0+z,R('white_concrete')) for y in(-7,-6)]
        n=d['n']; F=(lambda i,r:(i,r)) if d['뒤집힘']==0 else (lambda i,r:(n-1-i,r)) if d['뒤집힘']==1 else (lambda i,r:(n-1-i,n-1-r))
        for (i,r),b in(((d['들'],0),'lime_concrete'),((d['날'],n-1),'gold_block')): u,v=F(i,r); m.f((m.y==-8)&(m.x>=3*u-7)&(m.x<=3*u-6)&(m.z>=z0+3*v+1)&(m.z<=z0+3*v+2),R(b))
        m.f((m.y==-1)&(m.z==a+2)&(m.x>=3*d['들']-7)&(m.x<=3*d['들']-6),R('lime_concrete')); m.f((m.y==-1)&(m.z==z0+16)&(m.x>=3*d['날']-7)&(m.x<=3*d['날']-6),R('gold_block')); lights(m,[(x,-3,z0+z) for x in(-6,-2,1,5) for z in(2,6,9,13)])
    return fin(m,35,4)
def cmd35(c,m):
    st=[c.rule(k,('보이지 않는 벽이 있습니다\n유리 바닥 아래 그림이 벽 자리를 그대로 보여 줍니다','이번 그림은 왼쪽과 오른쪽이 뒤집혀 있습니다\n연두가 들어가는 곳, 금빛이 나가는 곳','이번 그림은 반 바퀴 돌아가 있습니다')[k-1],5.8) for k in(1,2,3)]; c.W('core2',*[c.reach(k,e-1) for k,(a,e) in enumerate(m.st,1)]); c.W('feet2',NOJ); return st
for _k in range(21,36): setattr(Q,f'room{_k}',globals()[f'room{_k}']); setattr(Q,f'cmd{_k}',globals()[f'cmd{_k}'])
