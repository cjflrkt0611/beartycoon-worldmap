"""12/24 사용자 수정: 13·21·22·24·30·35호 고침, 31·32·34호 새 퍼즐(구르는 주사위, 메아리 분신, 광차 갈림길). 판은 퍼즐판3.py"""
from 사당퍼즐2 import *; import 사당퍼즐 as Q, 사당퍼즐2 as Q2, numpy as np, math, json
Q.NAME.update({24:'화살 물결',31:'구르는 주사위',32:'메아리 분신',34:'광차 갈림길'})
Q.HOW.update({13:'손잡이로 물을 올리고 내려 주황 띠에 맞추세요',21:'앞이 보이지 않는 바닥에서 진짜 길을 찾아 건너세요',22:'색 기둥으로 같은 색 수문을 여닫아 물길을 이으세요',24:'흐르는 화살 길을 갈아타며 출구로 가세요',30:'대포를 골라 타고 먼 섬으로 날아가세요',31:'주사위를 굴려 윗면 색을 자리의 색과 맞추세요',32:'지나간 내 움직임을 메아리로 남겨 문을 여세요',34:'갈림길을 미리 맞추고 광차로 보석을 모두 모으세요',35:'보이지 않는 벽을 더듬어 나가는 길을 찾으세요'})
Q.THEME.update({31:('orange','polished_granite','chiseled_tuff_bricks','tuff_bricks'),32:('cyan','smooth_quartz','chiseled_quartz_block','deepslate_tiles'),34:('yellow','stripped_spruce_wood','chiseled_tuff_bricks','cobbled_deepslate')})
def view(m,a):          # 들어서는 쪽 옆의 전망 턱: 계단 넷 위 높이 4, 판 쪽은 보이지 않는 난간
    q=(m.z>=a)&(m.z<=a+1)
    for i in range(4): m.f(q&(m.x==2+i)&(m.y>=0)&(m.y<i),R('polished_tuff')); [m.p(2+i,i,z,B('polished_tuff_stairs',facing='east',half='bottom',shape='straight',waterlogged='false')) for z in(a,a+1)]
    m.f(q&(m.x>=6)&(m.x<=8)&(m.y>=0)&(m.y<4),R('polished_tuff')); m.f((m.z==a+2)&(m.x>=2)&(m.x<=8)&(m.y>=0)&(m.y<8)&m.A,R('barrier'))
def here(c,n): return ['scoreboard players set #in bt_s 0',*[f'execute if score {c.CORE} bt_st matches {k} at {c.CORE} positioned {pos(-15,-15,a)} if entity @s[dx=30,dy=40,dz={e-a+1}] run scoreboard players set #in bt_s 1' for k,(a,e) in enumerate(c.m.st[:n],1)]]          # 지금 단계 방 안인지
# ───────── 13 물 높이: 손잡이마다 정해진 만큼만 오르내림
TN={2:['왼쪽 통','오른쪽 통'],3:['왼쪽 통','가운데 통','오른쪽 통']}; TX={2:[4,-4],3:[7,0,-7]}; bx=lambda j:10-4*j-(1 if j>2 else 0); WT=['bt_l','bt_r','bt_g']; WS=['bt_hl','bt_hr','bt_ht']
def room13():
    D=J(13); m=chain([(12,14,13,0)]*3); m.D=D
    for d,(a,e) in zip(D,m.st):
        n=len(d['통'])
        for i,cap in enumerate(d['통']):
            X=TX[n][i]; q=(m.x>=X-2)&(m.x<=X+1)&(m.z>=a+8)&(m.z<=a+11)&(m.y>=0); inn=(m.x>=X-1)&(m.x<=X)&(m.z>=a+9)&(m.z<=a+10)&(m.y>=0); m.f(q&~inn&(m.y<=cap),R('glass')); m.f(q&~inn&(m.y==cap),R('polished_tuff')); m.f(q&~inn&(m.y==d['목표'][i]-1),R('orange_stained_glass')); m.f(inn&(m.y<d['처음'][i]),B('water',level='0'))
        for j in [*range(len(d['손잡이'])),5]: m.p(bx(j),0,a+3,R('yellow_terracotta' if j==5 else 'chiseled_tuff'))
    return fin(m,13,5)
def cmd13(c,m):
    st=[]; core=['scoreboard players add @s bt_t 1',c.IF('bt_t','4..',c.S('bt_t',0))]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        n=len(d['통']); nm=TN[n]; put=lambda v:[c.S(WT[i],q) for i,q in enumerate(v)]; step=[]
        for i,cap in enumerate(d['통']):
            X=TX[n][i]; st.append(disp('spruce_planks',X,d['처음'][i]+.02,a+10,1.7,.15,1.7,f'rf{k}_{i}')); st.append(c.label(nm[i],X,cap+1.7,a+10,'aqua',1.1))
            c.W(f'draw{k}_{i}',*[f'execute if score @s {WS[i]} matches {y+1}.. run '+fillc(X-1,y,a+9,X,y,a+10,'water') for y in range(cap)],*[f'execute unless score @s {WS[i]} matches {y+1}.. run '+fillc(X-1,y,a+9,X,y,a+10,'air') for y in range(cap)],*[f'execute if score @s {WS[i]} matches {y} run tp @e[type=minecraft:block_display,tag=rf{k}_{i},distance=..115] {pos(X,y+.02,a+10)}' for y in range(cap+1)])
            step+=['scoreboard players set #c bt_s 0',f'execute if score @s {WS[i]} < @s {WT[i]} run scoreboard players set #c bt_s 1',f'execute if score @s {WS[i]} > @s {WT[i]} run scoreboard players set #c bt_s -1',f'scoreboard players operation @s {WS[i]} += #c bt_s','execute unless score #c bt_s matches 0 run scoreboard players set #m bt_s 1','execute unless score #c bt_s matches 0 run '+c.f(f'draw{k}_{i}')]
        nxt=[q for o_ in(WT,WS) for q in [c.S(o_[i],v) for i,v in enumerate(m.D[k]['처음'])]] if k<3 else []
        c.W(f'step{k}','scoreboard players set #m bt_s 0',*step,'execute if score #m bt_s matches 1 run '+c.snd('item.bucket.fill',.8,.35),'execute '+' '.join(f'if score @s {o_[i]} matches {v}' for i,v in enumerate(d['목표']) for o_ in(WT,WS))+' run '+c.done(k,*nxt)); core.append(f'execute if score @s bt_st matches {k} if score @s bt_t matches 0 run '+c.f(f'step{k}'))
        for j,v in enumerate(d['손잡이']):
            st+=c.q(k,j,bx(j)+.5,0,a+3.5,1.1,1.8); st.append(c.label('\n'.join(f'{nm[i]} {"▲" if q>0 else "▼"}{abs(q)}' for i,q in enumerate(v) if q),bx(j)+.5,1.35,a+3.5,'white',.8)); T=[]
            for i,q in enumerate(v): T+=[f'scoreboard players operation #t{i} bt_s = @s {WT[i]}',f'scoreboard players {"add" if q>=0 else "remove"} #t{i} bt_s {abs(q)}'] if q else []
            T+=[f'execute if score #t{i} bt_s matches {r} run return run '+c.f('no') for i,q in enumerate(v) if q for r in(['..-1'] if q<0 else [f'{d["통"][i]+1}..'])]; c.W(f'a{k}_{j}',*T,*[f'scoreboard players operation @s {WT[i]} = #t{i} bt_s' for i,q in enumerate(v) if q],c.snd('block.piston.extend',1.2,.5))
        st+=c.q(k,5,bx(5)+.5,0,a+3.5,1.1,1.8); st.append(c.label('처음으로',bx(5)+.5,1.35,a+3.5,'yellow',.85)); c.W(f'a{k}_5',*put(d['처음']),c.snd('block.lever.click',.7))
        st.append(c.rule(k,('손잡이마다 통의 물이 적힌 만큼 오르내립니다\n물을 모두 주황 띠에 맞추세요','넘치거나 모자라게 되는 손잡이는 움직이지 않습니다','차례를 바꾸면 되는 손잡이도 있습니다')[k-1],9.,1.3))
    c.W('no',c.say('w_no','넘치거나 모자라서 움직이지 않습니다','red','block.note_block.bass')); c.W('click','playsound minecraft:block.lever.click block @a[distance=..20] ~ ~ ~ 1 1',*[f'execute if entity @s[tag=g{k},tag=i{j}] as {c.CORE} at @s run return run '+c.f(f'a{k}_{j}') for k,d in enumerate(m.D,1) for j in [*range(len(d['손잡이'])),5]]); c.W('core2',*core)
    return st+[f'scoreboard players set {c.CORE} {o_} {v}' for O in(WT,WS) for o_,v in zip(O,m.D[0]['처음'])]+[f'scoreboard players set {c.CORE} bt_t 0']
# ───────── 21 눈 감은 외길: 미리 보이는 길·지도 없음
def room21():
    D=J(21); m=chain([(9,2*d['H']+6,8,-9) for d in D]); m.D=D; m.fell=1
    for d,(a,e) in zip(D,m.st): m.f((m.x>=-6)&(m.x<6)&(m.z>=a+3)&(m.z<a+3+2*d['H'])&(m.y==-1),R('cobbled_deepslate')); X=P2(a,d['길'][0])[0]; m.f((m.x>=X)&(m.x<=X+1)&(m.z==a+2)&(m.y==-1),R('gold_block'))
    return fin(m,21,4)
def cmd21(c,m):
    D=m.D; st=[]; core=['scoreboard players add @s bt_t 1',c.IF('bt_t','28..',c.S('bt_t',0))]; zone=[]
    for k,(d,(a,e)) in enumerate(zip(D,m.st),1):
        zone.append(f'execute if score {c.CORE} bt_st matches {k} at {c.CORE} positioned {pos(-15,-12,a+3.3)} if entity @s[dx=30,dy=26,dz={e-a-6.3:.1f}] run return run execute at @s run '+c.f('dark')); core.append(c.reach(k,e-2)); H=d['H']
        for i in range(-1,7):
            for r in range(H):
                X,Z=P2(a,(i,r)); g=[i,r] in d['길']; st+=c.k(k,d['길'].index([i,r]) if g else 100+(i+1)*H+r,X+1,0,Z+1,'ok' if g else 'bad' if 0<=i<6 else 'edge')
        c.W(f'reset{k}',fillc(-6,-1,a+3,5,-1,a+2+2*H,'cobbled_deepslate') if k<3 else '# 셋째 방은 무너진 자리가 그대로 남음')
    c.W('dark','execute unless entity @s[tag=bt_on] run playsound minecraft:block.sculk_shrieker.shriek block @s ~ ~ ~ .3 1.6','tag @s add bt_on','effect give @s minecraft:blindness 3 0 true','# 몸 너비(±0.3)에 닿은 거짓 칸은 모두 무너짐','execute if entity @s[y=63.9,dy=0] positioned ~-1.3 ~-.5 ~-1.3 as @e[type=minecraft:marker,tag=k21,tag=bad,dx=1.6,dy=0,dz=1.6] at @s run '+c.f('crumble'))
    c.W('crumble','execute if block ~ ~-1 ~ minecraft:air run return 0','fill ~-1 ~-1 ~-1 ~ ~-1 ~ minecraft:air','playsound minecraft:block.deepslate.break block @a[distance=..16] ~ ~ ~ 1 .7','particle minecraft:large_smoke ~ ~-.5 ~ .5 .1 .5 .02 12')
    c.W('feet2',NOJ,*zone,'execute if entity @s[tag=bt_on] run '+c.f('light')); c.W('light','tag @s remove bt_on','effect clear @s minecraft:blindness')
    a,e=m.st[0]; n=len(D[0]['길']); core.append(f'execute if score @s bt_st matches 1 if score @s bt_t matches 0 as {c.A("distance=..110")} at @s run '+c.f('hint'))
    c.W('hint','# 첫째 방: 다음에 디딜 판에서 종소리(그 사람에게만)','tag @s add me',c.f('hint2'),'tag @s remove me'); c.W('hint2','scoreboard players set #n bt_s 0','execute as @e[type=minecraft:marker,tag=k21,tag=g1,tag=ok,distance=..1.5,limit=1,sort=nearest] store result score #n bt_s run scoreboard players add @s bt_i 1','execute if score #n bt_s matches 1.. as @e[type=minecraft:marker,tag=k21,tag=g1,tag=ok,distance=..1.5,limit=1,sort=nearest] run scoreboard players remove @s bt_i 1',f'execute if score #n bt_s matches {n} at {c.CORE} positioned {pos(P2(a,D[0]["길"][-1])[0]+1,1,a+4+2*D[0]["H"])} run return run playsound minecraft:block.note_block.bell block @s ~ ~ ~ 1 1.6',f'execute as @e[type=minecraft:marker,tag=k21,tag=g1,tag=ok,distance=..30] if score @s bt_i = #n bt_s at @s run playsound minecraft:block.note_block.bell block @a[tag=me,distance=..16] ~ ~1 ~ 1 1.2')
    # 둘째 방: 앞 → 왼쪽 → 오른쪽 → 뒤 차례로, 그쪽 바닥이 거짓이면 삐걱
    for q,(x,z,p) in enumerate(((0,2,.8),(2,0,.8),(-2,0,.8),(0,-2,.8))):
        core.append(f'execute if score @s bt_st matches 2 if score @s bt_t matches {q*7} as {c.A("distance=..110,tag=bt_on")} at @s run '+c.f(f'cr{q}')); c.W(f'cr{q}','tag @s add me',f'execute as @e[type=minecraft:marker,tag=k21,tag=g2,distance=..1.45,limit=1,sort=nearest] at @s positioned ~{x} ~ ~{z} if entity @e[type=minecraft:marker,tag=k21,tag=g2,tag=!ok,distance=..0.5] run playsound minecraft:block.wooden_door.open block @a[tag=me,distance=..6] ~ ~ ~ 1 {p-.3:.1f}','tag @s remove me')
    fell(c,3); c.W('core2',*core)
    return st+[f'scoreboard players set {c.CORE} bt_t 0']+[c.rule(k,t,6.2) for k,t in((1,'들어서면 앞이 보이지 않고, 거짓 바닥은 디디면 무너집니다\n종소리가 나는 쪽이 다음 자리입니다'),(2,'이번에는 거짓 바닥이 있는 쪽에서 삐걱 소리가 납니다\n앞 · 왼쪽 · 오른쪽 · 뒤 차례로 들립니다'),(3,'아무 소리도 나지 않습니다\n대신 무너진 자리는 다시 메워지지 않습니다'))]
# ───────── 22 물길 열기: 기둥 하나 = 색 하나, 수문이 위로 들리고 내려옴
def room22():
    D=J(22); m=chain([(12,20,9,-5),(12,24,9,-5),(12,24,9,-5)],pre=4,post=3); m.D=D; m.fall=-4
    for d,(a,e) in zip(D,m.st):
        pit=(m.z>=a+4)&(m.z<=e-3)&(m.y<0); m.f(pit&(m.ax>=10)&m.A,R('smooth_sandstone')); m.A&=~(pit&(m.ax>=10)); f=(m.y==-6)&(m.z>=a+4)&(m.z<=e-3)&(m.ax<10); m.f(f,R('stone_bricks')); m.f((m.y==-7)&(m.z>=a+4)&(m.z<=e-3)&(m.ax<10),R('dark_prismarine')); P=G22(d,a)
        for u,v,g,inv in d['이음']: (x0,z0),(x1,z1)=P(u),P(v); m.f((m.x>=min(x0,x1))&(m.x<=max(x0,x1))&(m.z>=min(z0,z1))&(m.z<=max(z0,z1))&(m.y==-6),AIR)
        for u,v,g,inv in d['이음']:
            if g is None: continue
            (x0,z0),(x1,z1)=P(u),P(v); xm,zm=(x0+x1)//2,(z0+z1)//2; [m.p(xm+(z0!=z1)*s,y,zm+(x0!=x1)*s,R(CL[g]+'_terracotta')) for s in(-1,1) for y in(-6,-5,-4)]
        for c,b in [(d['샘'],'sea_lantern')]+[(g,'gold_block') for g in d['그릇']]+[(g,'red_nether_bricks') for g in d['구멍']]: x,z=P(c); m.p(x,-7,z,R('sea_lantern' if b!='red_nether_bricks' else 'shroomlight')); [m.p(x+s,-6,z+t,R(b)) for s in(-1,1) for t in(-1,1)]
        for x in(-9,-3,2,8):
            for z in range(a+5,e-3,5): m.p(x,-2,z,B('light',level='14',waterlogged='false'))
        for j in range(d['색수']): [m.p(LVX(j,d['색수']),y,a+3,R(CL[j]+'_concrete')) for y in range(3)]
    m.keep=np.zeros(m.V.shape,bool); return fin(m,22,5)
def cmd22(c,m):
    st=[]; core=['scoreboard players add @s bt_t 1']; GU,GD=-3.7,-6
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        P=G22(d,a); src=tuple(d['샘']); nd={}; C_=d['색수']; ga=[]
        for i in range(d['W']):
            for r in range(d['H']): x,z=P((i,r)); nd[(i,r)]=len(nd); st+=c.k(k,nd[(i,r)],x+.5,-6,z+.5,'nd'+(' src' if (i,r)==src else '')+(' goal' if [i,r] in d['그릇'] else '')+(' hole' if [i,r] in d['구멍'] else ''))
        for u,w,g,inv in d['이음']:
            if g is None: continue
            (x0,z0),(x1,z1)=P(u),P(w); xm,zm=(x0+x1)//2,(z0+z1)//2; n=len(ga); ga.append((g,inv,xm,zm)); st.append(disp(CL[g]+'_concrete',xm+.5,GU if inv else GD,zm+.5,.55 if z0==z1 else 1,2.,1 if z0==z1 else .55,f'gt{k}_{n}'))
        for q in range(C_):
            for v in(0,1):
                L=[]
                for n,(g,inv,xm,zm) in enumerate(ga):
                    if g!=q: continue
                    op=bool(v)^bool(inv); L+=[fillc(xm,-6,zm,xm,-5,zm,'air' if op else 'barrier'),f'tp @e[type=minecraft:block_display,tag=gt{k}_{n},distance=..115] {pos(xm+.5,GU if op else GD,zm+.5)}',f'particle minecraft:{"splash" if op else "crit"} {pos(xm+.5,-4.8,zm+.5)} .4 .5 .4 .1 14 force']
                c.W(f'g{k}_{q}_{v}',(f'tag @s add c{q}' if v else f'tag @s remove c{q}'),f'setblock {pos(LVX(q,C_),2,a+3)} minecraft:{"sea_lantern" if v else CL[q]+"_concrete"}',*L)
            c.W(f'tg{k}_{q}',f'execute if entity @s[tag=c{q}] run return run '+c.f(f'g{k}_{q}_0'),c.f(f'g{k}_{q}_1'))
            X=LVX(q,C_); st+=c.q(k,q,X+.5,0,a+3.5,1.05,3.03); st.append(c.label(CN[CL[q]]+' 수문',X+.5,3.3,a+3.5,TC[CL[q]],.9)); c.W(f'lv{k}_{q}',c.f(f'tg{k}_{q}'),c.f(f'dry{k}'),c.snd('block.iron_trapdoor.open',.7,1.))
        sx,sz=P(src); c.W(f'dry{k}',fillc(-10,-6,a+4,9,-6,e-3,'air','water'),f'tag {c.E(k,"","k")} remove wet',f'setblock {pos(sx,-6,sz)} minecraft:water',f'tag {c.E(k,"tag=src","k")} add wet',c.S('bt_t',0))
        INIT(c,k,*[c.f(f'g{k}_{q}_0') for q in range(C_)],c.f(f'dry{k}')); core+=[init(c,k),f'execute if score @s bt_st matches {k} if score @s bt_t matches 8..52 as {c.E(k,"tag=wet","k")} at @s run '+c.f('flow'),f'execute if score @s bt_st matches {k} if score @s bt_t matches 54 run '+c.f(f'chk{k}')]
        c.W(f'chk{k}',f'execute if entity {c.E(k,"tag=hole,tag=wet","k")} run return run '+c.say('w_hole','붉은 구멍으로 물이 샙니다','red'),f'execute unless entity {c.E(k,"tag=goal,tag=!wet","k")} run return run '+c.done(k),c.say('w_dry','물이 닿지 않은 금빛 그릇이 있습니다','yellow'))
        st.append(c.rule(k,('기둥을 누르면 같은 색 수문만 움직입니다. 들려 있으면 열린 것입니다\n금빛 그릇에는 물을, 붉은 구멍에는 물이 가지 않게','같은 색이라도 열린 문은 닫히고 닫힌 문은 열립니다','누르는 차례는 상관없습니다. 어느 색을 움직일지만 정하세요')[k-1])); x,z=P(src); st.append(c.label('샘',x+.5,-3.6,z+.5,'aqua',1.2)); c.W(f'cl{k}',*[f'execute if entity @s[tag=i{j}] as {c.CORE} at @s run return run '+c.f(f'lv{k}_{j}') for j in range(C_)])
    c.W('flow',*[f'execute if block ~{2*x} ~ ~{2*z} minecraft:air if block ~{x} ~ ~{z} #minecraft:replaceable run '+c.f(f'fl{q}') for q,(x,z) in enumerate(D4)],*[f'execute if block ~{2*x} ~ ~{2*z} minecraft:water positioned ~{4*x} ~ ~{4*z} run tag @e[type=minecraft:marker,tag=k22,tag=nd,distance=..0.5] add wet' for x,z in D4])
    for q,(x,z) in enumerate(D4): c.W(f'fl{q}',f'fill ~{x} ~ ~{z} ~{4*x} ~ ~{4*z} minecraft:water',f'execute positioned ~{4*x} ~ ~{4*z} run tag @e[type=minecraft:marker,tag=k22,tag=nd,distance=..0.5] add wet')
    c.W('click',*[f'execute if entity @s[tag=g{k}] run return run '+c.f(f'cl{k}') for k in(1,2,3)]); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_t 0']
# ───────── 24 화살 물결: 서는 곳은 자리뿐, 나머지는 흐르는 길과 도랑
def room24():
    D=J(24); m=chain([(9,d['n']+6,9,0) for d in D]); m.D=D; m.keep=np.zeros(m.V.shape,bool); bar=R('barrier')
    for d,(a,e) in zip(D,m.st):
        n=d['n']; h=n//2; g=(m.x>=-h)&(m.x<n-h)&(m.z>=a+3)&(m.z<a+3+n); q=(m.z>=a+2)&(m.z<=a+3+n)&m.A&(m.y<3)&~g; m.f(q,bar); m.f((m.z>=a+2)&(m.z<=a+3+n)&(m.ax<9)&(m.y==-1)&~g,R('polished_deepslate'))
        for i in range(n):
            for r in range(n):
                v=d['판'][i][r]; X,Z=i-h,a+3+r
                if v==1: m.p(X,-1,Z,AIR); m.p(X,-2,Z,R('blackstone')); m.p(X,0,Z,bar)
                else: m.p(X,-1,Z,arrow(v-4) if v>=4 else R({2:'yellow_terracotta',3:'lapis_block'}[v]))
        view(m,a)
        for i,z in((d['들'],a+2),(d['날'],a+3+n)): [m.p(i-h,y,z,AIR) for y in(0,1,2)]; m.p(i-h,-1,z,R('gold_block'))
        m.keep|=g&(m.y<0)&(m.y>-3)
    m.A&=~(m.V==bar)&True; return fin(m,24,5)
def cmd24(c,m):
    st=[]; core=[]
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1): core.append(c.reach(k,e-1)); st.append(c.rule(k,('화살 길에 발을 들이면 끝까지 떠밀려 갑니다\n설 수 있는 곳은 노란 자리뿐입니다','맞바람으로 들어오는 길로는 나갈 수 없습니다','푸른 자리에 설 때마다 모든 화살이 거꾸로 흐릅니다')[k-1],6.4))
    d=m.D[2]; a=m.st[2][0]; n=d['n']; h=n//2
    for v,G in((0,d['판']),(1,d['거꾸로'])): c.W(f'flip{v}',c.S('bt_ro',v),*[f'setblock {pos(i-h,-1,a+3+r)} minecraft:{ARW}[facing={AF[G[i][r]-4]}]' for i in range(n) for r in range(n) if G[i][r]>=4])
    hd=kit(c,'sl24',2); ar=[f'execute if block ~ ~-1 ~ minecraft:{ARW}[facing={AF[d]}] run '+c.S('bt_dr',d+1) for d in range(4)]; XZ=['execute store result score #x bt_s run data get entity @s Pos[0]','execute store result score #z bt_s run data get entity @s Pos[2]']
    c.W('diag','# 네 칸이 만나는 모서리를 비스듬히 넘으면 앞 칸으로 되돌림','scoreboard players operation #x bt_s -= @s bt_m0','scoreboard players operation #z bt_s -= @s bt_m1',*[f'execute if score #x bt_s matches {x} if score #z bt_s matches {z} if block ~{u} ~-1 ~{v} minecraft:{ARW} align xz run return run tp @s ~{.5-x} ~ ~{.5-z}' for x in(1,-1) for z in(1,-1) for u,v in((-x,0),(0,-z))])
    c.W('feet2',NOJ,*XZ,'scoreboard players set #dg bt_s 0','execute unless entity @s[tag=bt_sl] unless score #x bt_s = @s bt_m0 unless score #z bt_s = @s bt_m1 store success score #dg bt_s run '+c.f('diag'),'execute if score #dg bt_s matches 1 run return 0',*XZ,'scoreboard players operation @s bt_m0 = #x bt_s','scoreboard players operation @s bt_m1 = #z bt_s','execute if entity @s[tag=bt_sl] run return 0','execute unless block ~ ~-1 ~ minecraft:lapis_block run tag @s remove bt_on','execute if block ~ ~-1 ~ minecraft:lapis_block unless entity @s[tag=bt_on] run '+c.f('sw'),f'execute if block ~ ~-1 ~ minecraft:{ARW} run '+c.f('ride'))
    c.W('sw','tag @s add bt_on',f'execute as {c.CORE} at @s run '+c.f('flip'),'playsound minecraft:block.piston.contract block @a[distance=..30] ~ ~ ~ 1 1.2','title @s actionbar '+c.tx('모든 화살이 거꾸로 흐릅니다','aqua')); c.W('flip','execute if score @s bt_ro matches 0 run return run '+c.f('flip1'),c.f('flip0'))
    core.append(SL('sl24')+c.f('sled')); c.W('sled',*hd,'execute if score @s bt_v matches -2 run return run '+c.S('bt_v',-1),'execute if score @s bt_v matches -1 align xz run tp @s ~.5 ~ ~.5','execute if score @s bt_v matches -1 run return run '+c.S('bt_v',0),'execute if score @s bt_v matches 10.. run return run '+c.f('hold'),*[f'execute if score @s bt_v matches 1 if score @s bt_dr matches {d+1} run tp @s {n_(x/2)} ~ {n_(z/2)}' for d,(x,z) in enumerate(D4)],'execute if score @s bt_v matches 1 run return run '+c.S('bt_v',0),*ar,*[f'execute if block ~ ~-1 ~ minecraft:{b} run return run '+c.S('bt_v',10) for b in('yellow_terracotta','lapis_block','gold_block')],*[f'execute if score @s bt_dr matches {d+1} if block ~{x} ~ ~{z} minecraft:air run return run '+c.f(f'go{d}') for d,(x,z) in enumerate(D4)],c.S('bt_v',10))
    for d,(x,z) in enumerate(D4): c.W(f'go{d}',f'tp @s {n_(x/2)} ~ {n_(z/2)}',c.S('bt_v',1))
    c.W('hold','scoreboard players add @s bt_v 1','execute if score @s bt_v matches 13.. run '+c.f('rest')); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_ro 0']
# ───────── 30 대포 섬: 줄 간격 8칸, 10~11칸 옆줄, 한 번에 서른 칸까지
KX=[-11,-1,10]; KZ=lambda a,r:a+8+8*r
def room30():
    D=J(30); m=chain([(13,10+8*d['R'],18,-12) for d in D]); m.D=D; m.fell=1; m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        for i in range(3):
            for r in range(d['R']): m.p(KX[i],2,KZ(a,r)+3,B('light',level='14',waterlogged='false'))
        for i,r,q,red,sw in d['쪽']:
            x,z=KX[i],KZ(a,r); m.f((np.abs(m.x-x)<=1)&(np.abs(m.z-z)<=1)&(m.y==-1),R('red_terracotta' if red else 'smooth_quartz')); m.f((np.abs(m.x-x)<=1)&(np.abs(m.z-z)<=1)&(m.y==-2),R('polished_andesite')); m.p(x,-1,z,arrow(q)); sw and m.p(x-1,-1,z+1,R('lapis_block'))
        m.p(KX[d['들']],-1,a+1,arrow(0))
    return fin(m,30,6)
def cmd30(c,m):
    st=[]; core=[]; combo={}
    def cb(dx,dz,drop=0): return combo.setdefault((dx,dz,drop),len(combo))
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        I={(i,r) for i,r,*_ in d['쪽']}
        def shot_(i,r,q):          # (dx,dz,빈 곳)
            x,z=KX[i],(a+1 if r<0 else KZ(a,r)); u,v=i,r
            while 1:
                u+=D4[q][0]; v+=D4[q][1]
                if (u,v) in I: return KX[u]-x,KZ(a,v)-1-z,0
                if v==d['R']: return 0,e-1-z,0
                if not(0<=u<3 and 0<=v<d['R']): break
            n=min({1:12-x,3:x+13,2:z-a-3,0:9}[q],9); return D4[q][0]*n,D4[q][1]*n,1
        for n,(i,r,q,red,sw) in enumerate(d['쪽']): st+=c.k(k,n,KX[i]+.5,0,KZ(a,r)+.5,'cn'+(' red' if red else ''),bt_dr=q,**{f'bt_m{j}':cb(*shot_(i,r,j)) for j in range(4)})
        st+=c.k(k,99,KX[d['들']]+.5,0,a+1.5,'cn',bt_dr=0,**{f'bt_m{j}':cb(*shot_(d['들'],-1,0)) for j in range(4)})
        c.W(f'reset{k}',f'execute if score @s bt_ro matches 1..3 run '+c.f(f'turn{k}'),f'execute if score @s bt_ro matches 1..3 run '+c.f(f'reset{k}')); c.W(f'turn{k}','scoreboard players add @s bt_ro 1',c.IF('bt_ro','4..',c.S('bt_ro',0)),f'execute as {c.E(k,"tag=red","k")} at @s run '+c.f('rot')); INIT(c,k,c.S('bt_ro',0)); core+=[init(c,k),c.reach(k,e-1.4)]
        st.append(c.rule(k,('화살판에 서면 곧 그쪽으로 쏘아 올립니다\n푸른 칸을 밟으면 붉은 섬의 화살이 모두 돌아갑니다','아무 섬도 없는 쪽으로 쏘면 떨어집니다\n떨어지면 화살도 처음으로 돌아갑니다')[k-1],10.5,1.6))
    c.W('rot','scoreboard players add @s bt_dr 1',c.IF('bt_dr','4..',c.S('bt_dr',0)),*[f'execute if score @s bt_dr matches {q} run setblock ~ ~-1 ~ minecraft:{ARW}[facing={AF[q]}]' for q in range(4)])
    hd=kit(c,'sl30',2); core.append(SL('sl30')+c.f('sled')); L=[]
    for (dx,dz,drop),i in combo.items():
        ds=math.hypot(dx,dz); T=round(8+ds*.5); Hh=3+ds*.2; y=[4*Hh*(t/T)*(1-t/T) for t in range(T+1)]
        c.W(f'fly{i}',*[f'execute if score @s bt_v matches {t} run tp @s {n_(dx/T)} {n_(y[t]-y[t-1])} {n_(dz/T)}' for t in range(1,T+1)],'execute if score @s bt_v matches 1 on passengers run title @s actionbar ""',f'execute if score @s bt_v matches 1..{T} run particle minecraft:cloud ~ ~ ~ .2 .2 .2 .02 5 force',f'execute if score @s bt_v matches {T+1} run playsound minecraft:entity.breeze.land block @a[distance=..30] ~ ~ ~ 1.2 .9',f'execute if score @s bt_v matches {T+1} run particle minecraft:poof ~ ~-.4 ~ .7 .1 .7 .05 18 force',f'execute if score @s bt_v matches {T+3}.. run '+c.f('rest')); L.append(f'execute if score @s bt_a matches {i} run return run '+c.f(f'fly{i}'))
    c.W('sled',*hd,'scoreboard players add @s bt_v 1',*L); CN_='@e[type=minecraft:marker,tag=k30,tag=cn,distance=..%s,limit=1,sort=nearest]'
    c.W('feet2',NOJ,'execute if entity @s[tag=bt_sl] run return 0','execute unless block ~ ~-1 ~ minecraft:lapis_block run tag @s remove bt_on',*here(c,2),'execute if score #in bt_s matches 1 if block ~ ~-1 ~ minecraft:lapis_block unless entity @s[tag=bt_on] run '+c.f('sw'),f'execute unless block ~ ~-1 ~ minecraft:{ARW} run return run '+c.S('bt_v',0),'scoreboard players add @s bt_v 1','execute if score @s bt_v matches 1 run playsound minecraft:entity.tnt.primed block @a[distance=..16] ~ ~ ~ .8 1.6','execute if score @s bt_v matches 1 run title @s actionbar '+c.tx('발사!','gold'),'execute if score @s bt_v matches 12.. run '+c.f('fire'))
    c.W('fire',c.S('bt_v',0),*[f'execute as {CN_%"1.2"} if score @s bt_dr matches {j} run scoreboard players operation #a bt_s = @s bt_m{j}' for j in range(4)],'scoreboard players operation @s bt_a = #a bt_s','playsound minecraft:entity.generic.explode block @a[distance=..40] ~ ~ ~ .9 1.2','playsound minecraft:item.trident.riptide_3 block @a[distance=..40] ~ ~ ~ .9 1.2','particle minecraft:explosion ~ ~.3 ~ .3 .1 .3 0 3 force','particle minecraft:campfire_cosy_smoke ~ ~.3 ~ .4 .2 .4 .02 14',f'execute at {CN_%"1.2"} run tp @s ~ ~ ~','execute at @s run '+c.f('ride'))
    c.W('sw','tag @s add bt_on',f'execute as {c.CORE} at @s run '+c.f('swc'),'playsound minecraft:block.piston.contract block @a[distance=..30] ~ ~ ~ 1 1.2'); c.W('swc',*[f'execute if score @s bt_st matches {k} run return run '+c.f(f'turn{k}') for k in(1,2)]); fell(c,2); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_ro 0']
# ───────── 31 구르는 주사위: 칸 2×2, 마주 보는 면은 같은 색(0 빨강 1 파랑 2 노랑)
DC=['red','blue','yellow']; DN=['빨강','파랑','노랑']; DXZ=lambda d,a,c:(-d['W']+2*c[0]+1,a+4+2*c[1]+1); ROLL=lambda u,q:(u[0],u[2],u[1]) if q%2==0 else (u[1],u[0],u[2])
def room31():
    D=J(31); m=chain([(9,2*d['H']+8,8,0) for d in D]); m.D=D; m.keep=np.zeros(m.V.shape,bool)
    for k,(d,(a,e)) in enumerate(zip(D,m.st)):
        W,H=d['W'],d['H']; cell=lambda c:(m.x>=-W+2*c[0])&(m.x<-W+2*c[0]+2)&(m.z>=a+4+2*c[1])&(m.z<a+6+2*c[1]); g=(m.x>=-W)&(m.x<W)&(m.z>=a+4)&(m.z<a+4+2*H)
        m.f((m.x>=-W-2)&(m.x<W+2)&(m.z>=a+2)&(m.z<a+6+2*H)&m.ax.__lt__(9)&(m.y==-1),R('polished_deepslate')); m.f(g&(m.y==-1),R('smooth_stone')); m.f(g&(m.y==-1)&((((m.x+W)//2)+((m.z-a-4)//2))%2==0),R('light_gray_concrete'))
        for i,r,q in d['색칸']: m.f(cell((i,r))&(m.y==-1),R(DC[q]+'_wool'))
        for i,r,q in d['자리']: m.f(cell((i,r))&(m.y==-1),R(DC[q]+'_stained_glass')); m.f(cell((i,r))&(m.y==-2),R('sea_lantern'))
        for c in d['벽']: m.f(cell(c)&(m.y==0),R('chiseled_stone_bricks'))
        for i,r,*_ in d['주사위']: m.f(cell((i,r))&(m.y>=0)&(m.y<2),R('barrier'))
        m.keep|=g&(m.y<0); resetpad(m,k)
    return fin(m,31,4)
def cmd31(c,m):
    st=[]; q0='[0f,0f,0f,1f]'; s_='0.70710677f'; RT=[f'[{s_},0f,0f,{s_}]',f'[0f,0f,-{s_},{s_}]',f'[-{s_},0f,0f,{s_}]',f'[0f,0f,{s_},{s_}]']; DD=lambda e='',r='0.6':f'@e[type=minecraft:item_display,tag=dd{e},distance=..{r}]'
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        W,H=d['W'],d['H']; hm=[fillc(-W,0,a+4,W-1,1,a+3+2*H,'air','barrier')]
        for i,(x,r,*u) in enumerate(d['주사위']):
            X,Z=DXZ(d,a,(x,r)); st+=c.q(k,i,X,0,Z,2.06,2.06,'',bt_m0=u[0],bt_m1=u[1],bt_m2=u[2],bt_v=0,bt_dr=0)
            for t,b,sc in(('dk','black_concrete',(1.94,1.94,1.94)),('d0',DC[u[0]]+'_concrete',(2,1.66,1.66)),('d1',DC[u[1]]+'_concrete',(1.66,2,1.66)),('d2',DC[u[2]]+'_concrete',(1.66,1.66,2))): st.append(f'summon minecraft:item_display {pos(X,1,Z)} {{Tags:["dd","{t}","dg{k}_{i}"],item:{{id:"minecraft:{b}",count:1}},teleport_duration:3,interpolation_duration:0,brightness:{{sky:15,block:13}},transformation:{{left_rotation:{q0},right_rotation:{q0},translation:[0f,0f,0f],scale:[{sc[0]}f,{sc[1]}f,{sc[2]}f]}}}}')
            I=c.E(k,f'tag=i{i}'); hm+=[f'tp {I} {pos(X,0,Z)}',f'tag {I} remove mv',*[f'scoreboard players set {I} {o} {v}' for o,v in(('bt_m0',u[0]),('bt_m1',u[1]),('bt_m2',u[2]),('bt_v',0))],f'tp @e[type=minecraft:item_display,tag=dg{k}_{i},distance=..115] {pos(X,1,Z)}',f'execute as {I} at @s run '+c.f('paint'),fillc(X-1,0,Z-1,X,1,Z,'barrier')]
        c.W(f'reset{k}',*hm); dn=c.done(k); c.W(f'chk{k}','scoreboard players set #n bt_s 0',*[f'execute positioned {pos(DXZ(d,a,g)[0],0,DXZ(d,a,g)[1])} if entity @e[type=minecraft:interaction,tag=q31,tag=g{k},distance=..0.3,scores={{bt_m1={g[2]}}}] run scoreboard players add #n bt_s 1' for g in d['자리']],f'execute if score #n bt_s matches {len(d["자리"])} run return run '+dn,'execute if score #n bt_s matches 1.. run '+c.snd('block.note_block.pling',1.4,.6))
        for g in d['자리']: X,Z=DXZ(d,a,g); st.append(c.label(f'윗면 {DN[g[2]]}',X,2.6,Z,{0:'red',1:'blue',2:'yellow'}[g[2]],1.))
        st.append(c.rule(k,('주사위 뒤에 서서 누르면 앞으로 한 칸 구릅니다\n마주 보는 면은 같은 색입니다. 빛나는 자리의 색을 윗면에','양털 바닥에는 구른 뒤 윗면이 같은 색일 때만 들어갑니다','주사위가 둘입니다. 막히면 노란 판에서 처음부터')[k-1],5.8))
    msg=lambda t:'return run title @a[tag=pusher] actionbar '+c.tx(t,'yellow')
    c.W('click','execute if entity @s[tag=mv] run return 0',*[f'execute positioned ~{-2*x} ~ ~{-2*z} if entity @a[tag=pusher,distance=..1.35] at @s run return run '+c.f(f'go{q}') for q,(x,z) in enumerate(D4)],'title @a[tag=pusher] actionbar '+c.tx('주사위의 한 면 앞에 바로 서서 누르세요','yellow'))
    GF=['smooth_stone','light_gray_concrete']+[t+s for t in DC for s in('_wool','_stained_glass')]
    for q,(x,z) in enumerate(D4):
        T=f'~{2*x} ~ ~{2*z}'; F_=f'~{2*x} ~-1 ~{2*z}'; up='bt_m2' if q%2==0 else 'bt_m0'
        c.W(f'go{q}',f'execute unless block {T} minecraft:air run '+msg('앞이 막혀 있습니다'),'scoreboard players set #ok bt_s 0',*[f'execute if block {F_} minecraft:{b} run scoreboard players set #ok bt_s 1' for b in GF],'execute if score #ok bt_s matches 0 run '+msg('판 밖으로는 구르지 않습니다'),f'execute positioned ~{2*x-1} ~ ~{2*z-1} if entity {c.A("dx=1,dy=1,dz=1")} run '+msg('앞에 사람이 있습니다'),*[f'execute if block {F_} minecraft:{b}_wool unless score @s {up} matches {v} run '+msg(f'{DN[v]} 바닥에는 윗면이 {DN[v]}이 될 때만 들어갑니다') for v,b in enumerate(DC)],
            'tag @s add mv',c.S('bt_v',0),c.S('bt_dr',q),f'scoreboard players operation #s bt_s = @s bt_m1',f'scoreboard players operation @s bt_m1 = @s {up}',f'scoreboard players operation @s {up} = #s bt_s','fill ~-1 ~ ~-1 ~ ~1 ~ minecraft:air',f'fill ~{2*x-1} ~ ~{2*z-1} ~{2*x} ~1 ~{2*z} minecraft:barrier',f'execute positioned ~ ~1 ~ as {DD()} at @s run '+c.f(f'rl{q}'),'playsound minecraft:block.grindstone.use block @a[distance=..16] ~ ~ ~ .5 .6')
        c.W(f'rl{q}',f'data merge entity @s {{start_interpolation:0,interpolation_duration:6,transformation:{{left_rotation:{RT[q]}}}}}',f'tp @s ~{x} ~.38 ~{z}')
        c.W(f'md{q}',f'execute positioned ~{x} ~1.38 ~{z} as {DD()} at @s run tp @s ~{x} ~-.38 ~{z}'); c.W(f'fi{q}',f'tp @s {T}','tag @s remove mv','execute at @s run '+c.f('paint'),'playsound minecraft:block.stone.place block @a[distance=..20] ~ ~ ~ 1 .6',*[f'execute if entity @s[tag=g{k}] as {c.CORE} at @s run return run '+c.f(f'chk{k}') for k in(1,2,3)])
    c.W('paint',*[f'execute if score @s bt_m{t} matches {v} positioned ~ ~1 ~ as {DD(f",tag=d{t}")} run data merge entity @s {{start_interpolation:0,interpolation_duration:0,item:{{id:"minecraft:{b}_concrete",count:1}},transformation:{{left_rotation:{q0}}}}}' for t in range(3) for v,b in enumerate(DC)],f'execute positioned ~ ~1 ~ as {DD(",tag=dk")} run data merge entity @s {{start_interpolation:0,interpolation_duration:0,transformation:{{left_rotation:{q0}}}}}')
    c.W('mv','scoreboard players add @s bt_v 1',*[f'execute if score @s bt_v matches {t} if score @s bt_dr matches {q} run return run '+c.f(f'{n}{q}') for t,n in((3,'md'),(8,'fi')) for q in range(4)])
    c.W('core2','execute as @e[type=minecraft:interaction,tag=q31,tag=mv,distance=..115] at @s run '+c.f('mv')); c.W('feet2',NOJ); return st
# ───────── 32 메아리 분신: 푸른 판에서 15초까지 움직임을 담으면 메아리가 되풀이. 끝난 자리에 4초 서 있다가 함께 처음부터
EC=['orange','magenta','lime']; EN=['주황','분홍','연두']
# 방마다: 깊이, 메아리 수, 담는 판, 발판 [(색,x,z)], 문 [(색,x0,z0,x1,z1)], 벽 [(x0,z0,x1,z1)]
E32=[dict(깊이=20,수=1,판=(-4,3),발판=[(0,-9,5)],문=[(0,-1,12,0,12)],벽=[(-12,12,11,12)]),
     dict(깊이=33,수=1,판=(-4,3),발판=[(0,-9,7),(1,9,7),(2,9,12)],문=[(0,-1,15,0,15),(1,-7,21,-6,21),(2,5,27,6,27)],벽=[(-12,15,11,15),(-12,21,11,21),(-12,27,11,27)]),
     dict(깊이=25,수=2,판=(-4,3),발판=[(0,-9,4),(0,5,11),(1,9,12),(2,-9,12)],문=[(0,2,10,2,11),(1,-3,16,-2,16),(2,-3,17,-2,17)],벽=[(2,7,2,15),(2,7,11,7),(-12,16,11,17)])]
def room32():
    m=chain([(12,d['깊이'],8,0) for d in E32]); m.D=E32; m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(E32,m.st):
        for x0,z0,x1,z1 in d['벽']: q=(m.x>=x0)&(m.x<=x1)&(m.z>=a+z0)&(m.z<=a+z1)&(m.y>=0)&(m.y<8); m.f(q,R('tuff_bricks')); m.f(q&(m.y==3),R('polished_tuff'))
        for q,x0,z0,x1,z1 in d['문']: m.f((m.x>=x0)&(m.x<=x1)&(m.z>=a+z0)&(m.z<=a+z1)&(m.y>=0)&(m.y<3),R(EC[q]+'_stained_glass')); m.f((m.x>=x0-(z0==z1))&(m.x<=x1+(z0==z1))&(m.z>=a+z0-(x0==x1))&(m.z<=a+z1+(x0==x1))&(m.y==3),R(EC[q]+'_concrete'))
        for q,x,z in d['발판']: b=(m.x>=x-1)&(m.x<=x)&(m.z>=a+z-1)&(m.z<=a+z)&(m.y==-1); m.f(b,R(EC[q]+'_concrete')); m.keep|=b
        x,z=d['판']; b=(m.x>=x-1)&(m.x<=x)&(m.z>=a+z-1)&(m.z<=a+z)&(m.y==-1); m.f(b,R('lapis_block'))
    return fin(m,32,4)
def cmd32(c,m):
    st=[]; core=['scoreboard players add @s bt_t 1',c.IF('bt_t','2..',c.S('bt_t',0)),c.IF('bt_t',0,c.f('beat'))]; dy=lambda q:f'{{id:"minecraft:leather_{q}",count:1,components:{{"minecraft:dyed_color":6737151}}}}'; EH=lambda j:f'@e[type=minecraft:marker,tag=eh{j},distance=..115,limit=1]'; ES=lambda j:f'@e[type=minecraft:armor_stand,tag=ec{j},distance=..115,limit=1]'; RP=c.A('tag=bt_rec,distance=..110,limit=1'); NM=150
    for j in(1,2): st+=[f'summon minecraft:marker ~ ~ ~ {{Tags:["eh","eh{j}"],data:{{r:[],p:[]}}}}',f'scoreboard players set {EH(j)} bt_n 0',f'summon minecraft:armor_stand {pos(0,-5,0)} {{Tags:["ec","ec{j}"],NoGravity:1b,Invulnerable:1b,Marker:1b,NoBasePlate:1b,ShowArms:1b,Glowing:1b,DisabledSlots:4144959,equipment:{{head:{{id:"minecraft:light_blue_stained_glass",count:1}},chest:{dy("chestplate")},legs:{dy("leggings")},feet:{dy("boots")}}}}}']
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        cs=sorted({q for q,_,_ in d['발판']})
        for n,(q,x,z) in enumerate(d['발판']): st+=c.k(k,n,x,0,a+z,f'pl c{q}'); st.append(c.label(EN[q]+' 발판',x,1.5,a+z,{0:'gold',1:'light_purple',2:'green'}[q],.8))
        for q in cs:
            dr=[fillc(x0,0,a+z0,x1,2,a+z1,'%s','%s') for p,x0,z0,x1,z1 in d['문'] if p==q]; g=EC[q]+'_stained_glass'; c.W(f'op{k}_{q}',f'tag @s add o{q}',*[s%('air','minecraft:'+g if 0 else g) for s in dr],c.snd('block.iron_door.open',1.1,.7)); c.W(f'cl{k}_{q}',f'tag @s remove o{q}',*[s%(g,'air') for s in dr],c.snd('block.iron_door.close',1.1,.7))
        T=[]
        for q in cs: T+=[f'scoreboard players set #p{q} bt_s 0',f'execute as {c.E(k,f"tag=pl,tag=c{q}","k")} at @s if entity {c.A("distance=..1.35")} run scoreboard players set #p{q} bt_s 1',f'execute as {c.E(k,f"tag=pl,tag=c{q}","k")} at @s if entity @e[type=minecraft:armor_stand,tag=ec,distance=..1.35] run scoreboard players set #p{q} bt_s 1',f'execute if score #p{q} bt_s matches 1 unless entity @s[tag=o{q}] run '+c.f(f'op{k}_{q}'),f'execute if score #p{q} bt_s matches 0 if entity @s[tag=o{q}] run '+c.f(f'cl{k}_{q}')]
        c.W(f'pl{k}',*T); core.append(f'execute if score @s bt_st matches {k} run '+c.f(f'pl{k}')); core.append(c.reach(k,e-1,c.f('clear'),*[fillc(x0,0,a+z0,x1,2,a+z1,'air') for _,x0,z0,x1,z1 in d['문']])); x,z=d['판']; st.append(c.label('메아리 담기',x,1.6,a+z,'aqua',1.)); st.append(c.label(('푸른 판을 밟으면 15초 동안 내 움직임이 담깁니다. 웅크리면 거기서 끝납니다\n메아리가 그대로 되풀이하고, 마지막 자리에 잠시 서 있습니다','메아리는 하나뿐입니다\n세 문이 열릴 때를 맞춰 발판을 차례로 밟아 두세요','메아리를 둘까지 남깁니다. 둘은 늘 함께 처음부터 움직입니다\n먼저 남긴 메아리와 때를 맞춰 다음 메아리를 담으세요')[k-1],0,5.4,a+[11.4,14.4,15.4][k-1],'white',1.1))
    c.W('clear',f'tag {c.A("tag=bt_rec,distance=..110")} remove bt_rec',*[c.S(o,0) for o in('bt_v','bt_n','bt_a','bt_g')],*[q for j in(1,2) for q in(f'data modify entity {EH(j)} data set value {{r:[],p:[]}}',f'scoreboard players set {EH(j)} bt_n 0',f'tp {ES(j)} {pos(0,-5,0)}')],*[f'tag @s remove o{q}' for q in range(3)])
    c.W('restart',c.S('bt_a',0),*[f'data modify entity {EH(j)} data.p set from entity {EH(j)} data.r' for j in(1,2)])
    c.W('begin','tag @s add bt_rec',f'execute as {c.CORE} at @s run '+c.f('begin2'),'title @s actionbar '+c.tx('움직임을 담기 시작합니다','aqua'),'playsound minecraft:block.beacon.activate block @s ~ ~ ~ 1 1.6')
    c.W('begin2',c.S('bt_v',1),c.S('bt_n',0),'execute if score @s bt_st matches 3 run scoreboard players add @s bt_g 1','execute unless score @s bt_st matches 3 run '+c.S('bt_g',1),c.IF('bt_g','3..',c.S('bt_g',1)),*[c.IF('bt_g',j,f'data modify entity {EH(j)} data set value {{r:[],p:[]}}') for j in(1,2)],*[c.IF('bt_g',j,f'scoreboard players set {EH(j)} bt_n 0') for j in(1,2)],*[c.IF('bt_g',j,f'tp {ES(j)} {pos(0,-5,0)}') for j in(1,2)],c.f('restart'))
    ST='storage bt_shrine:echo t'; c.W('rec',f'execute unless entity {RP} run return run '+c.f('finish'),f'data modify {ST} set value {{}}',f'data modify {ST}.p set from entity {RP} Pos',f'data modify {ST}.r set from entity {RP} Rotation',*[c.IF('bt_g',j,f'data modify entity {EH(j)} data.r append from {ST}') for j in(1,2)],'scoreboard players add @s bt_n 1',*[c.IF('bt_n',10*q,f'execute as {RP} run '+c.fn(f'say/e{q}')) for q in range(1,15)],c.IF('bt_n',f'{NM}..',c.f('finish')))
    for q in range(1,15): c.w(f'say/e{q}','title @s actionbar '+c.tx(f'움직임을 담는 중 — {15-q}초 (웅크리면 그 자리에서 끝)','aqua'),f'playsound minecraft:block.note_block.hat block @s ~ ~ ~ .5 {1.6 if q>11 else 1.}')
    c.W('finish',c.S('bt_v',0),*[c.IF('bt_g',j,f'scoreboard players operation {EH(j)} bt_n = @s bt_n') for j in(1,2)],c.S('bt_l',0),*[f'scoreboard players operation @s bt_l > {EH(j)} bt_n' for j in(1,2)],'scoreboard players add @s bt_l 40',c.f('restart'),f'execute as {RP} run title @s actionbar '+c.tx('메아리가 남았습니다','aqua'),c.snd('block.beacon.power_select',1.4),f'tag {c.A("tag=bt_rec,distance=..110")} remove bt_rec')
    c.W('play',*[q for j in(1,2) for q in(f'execute if data entity {EH(j)} data.p[0] run data modify entity {ES(j)} Pos set from entity {EH(j)} data.p[0].p',f'execute if data entity {EH(j)} data.p[0] run data modify entity {ES(j)} Rotation set from entity {EH(j)} data.p[0].r',f'data remove entity {EH(j)} data.p[0]')],'scoreboard players add @s bt_a 1','execute if score @s bt_v matches 0 if score @s bt_a >= @s bt_l run '+c.f('restart'))
    c.W('beat',c.IF('bt_v',1,c.f('rec')),c.IF('bt_v',0,f'tag {c.A("tag=bt_rec,distance=..110")} remove bt_rec'),c.f('play'))
    c.W('feet2',NOJ,f'execute if entity @s[tag=bt_rec] if score {c.CORE} bt_n matches 8.. if predicate {{condition:"minecraft:entity_properties",entity:"this",predicate:{{flags:{{is_sneaking:true}}}}}} as {c.CORE} at @s run return run '+c.f('finish'),'execute if entity @s[tag=bt_rec] run return 0','execute unless block ~ ~-1 ~ minecraft:lapis_block run return run tag @s remove bt_on','execute if entity @s[tag=bt_on] run return 0','tag @s add bt_on',*here(c,3),'execute if score #in bt_s matches 0 run return 0',f'execute if score {c.CORE} bt_v matches 1 run return run title @s actionbar '+c.tx('다른 사람이 담고 있습니다','yellow'),c.f('begin')); c.W('core2',*core); return st+[f'execute as {c.CORE} at @s run '+c.f('clear'),f'scoreboard players set {c.CORE} bt_t 0']
# ───────── 34 광차 갈림길: 큰 칸 간격 3. 갈림길은 줄기(색 꼬리)에서 들어올 때만 갈라지고 저절로 넘어감
RAX=lambda a,c:(-8+3*c[0],a+7+3*c[1]); SN=['south','east','north','west']
def shape(p,q):
    if (p+2)%4==q: return 'north_south' if p%2==0 else 'east_west'
    v,h=(p,q) if p%2==0 else (q,p); return f'{SN[v]}_{SN[h]}'
def rails34(d,a):          # (선로 칸→모양), 갈림길, 출발, 끝, 막다른 곳, 보석 칸
    N={}; RL={}
    for i,r,q in d['이음']: c=(i,r); t=(i+D4[q][0],r+D4[q][1]); N.setdefault(c,[]).append(q); N.setdefault(t,[]).append((q+2)%4); x,z=RAX(a,c); [RL.__setitem__((x+D4[q][0]*s,z+D4[q][1]*s),shape(q,(q+2)%4)) for s in(1,2)]
    JN=[((i,r),s,b0,b1) for i,r,s,b0,b1 in d['갈림']]; js={j[0] for j in JN}
    for c,ds in N.items(): RL[RAX(a,c)]=shape(ds[0],(ds[0]+2)%4) if len(ds)==1 else shape(*ds) if len(ds)==2 else shape(next(j[1] for j in JN if j[0]==c),next(j[2+v] for j,v in zip(JN,d['처음']) if j[0]==c))
    ge=[(lambda x,z,q:(x+D4[q][0],z+D4[q][1]))(*RAX(a,(i,r)),q) for i,r,q in d['보석']]; s=tuple(d['들']); g=tuple(d['날']); return RL,JN,(RAX(a,s),N[s][0]),RAX(a,g),[RAX(a,tuple(c)) for c in d['막다름']],ge
def room34():
    D=J(34); m=chain([(12,3*d['H']+10,9,0) for d in D]); m.D=D; m.tf=1; m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        RL,JN,(s,sd),g,dead,ge=rails34(d,a); m.f((m.x>=-10)&(m.x<=9)&(m.z>=a+6)&(m.z<=a+8+3*d['H'])&(m.y==-1),R('coarse_dirt'))
        for x,z in RL: m.p(x,-1,z,R('spruce_planks'))
        for j,(c,sm,b0,b1) in enumerate(JN):
            x,z=RAX(a,c); m.f((np.abs(m.x-x)<=1)&(np.abs(m.z-z)<=1)&(m.y==-1),R(CL[j]+'_wool'))
            for w_ in(-1,0,1): p=(x+D4[sm][0]*2+(w_ if sm%2==0 else 0),z+D4[sm][1]*2+(w_ if sm%2 else 0)); m.p(p[0],-1,p[1],R(CL[j]+'_wool') if w_==0 else m.V[m.Y0-1,p[1]+m.Z,p[0]+m.X])
        for x,z in dead: m.p(x,-1,z,R('red_nether_bricks'))
        m.p(*[s[0],-1,s[1]],R('smooth_stone')); m.p(g[0],-1,g[1],R('emerald_block')); m.f((m.x>=s[0])&(m.x<=s[0])&(m.z>=a+5)&(m.z<=a+6)&(m.y==-1),R('gold_block'))
        for j in range(len(JN)): [m.p(bx(j),y,a+3,R(CL[j]+'_concrete')) for y in(0,1)]
        view(m,a); m.keep|=(m.y==-1)&(m.z>=a+5)&(m.z<=a+8+3*d['H'])
    return fin(m,34,5)
def cmd34(c,m):
    st=[]; core=[]; GO=[]; SLD='@e[type=minecraft:block_display,tag=sl34,distance=..115]'
    for k,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
        RL,JN,(s,sd),g,dead,ge=rails34(d,a); n=len(JN); lay=[f'setblock {pos(x,0,z)} minecraft:rail[shape={v}] strict' for (x,z),v in sorted(RL.items())]; J_=lambda j:c.E(k,f'tag=jn,tag=i{j}','k')
        for j,(co,sm,b0,b1) in enumerate(JN):
            x,z=RAX(a,co); st+=c.k(k,j,x+.5,.5,z+.5,'jn',bt_v=d['처음'][j],bt_l=d['처음'][j]); c.W(f'sh{k}_{j}',*[f'execute if score @s bt_v matches {v} at @s run setblock ~ ~ ~ minecraft:rail[shape={shape(sm,b)}] strict' for v,b in((0,b0),(1,b1))]); c.W(f'fl{k}_{j}','scoreboard players add @s bt_v 1',c.IF('bt_v','2..',c.S('bt_v',0)),c.f(f'sh{k}_{j}'))
            c.W(f'jn{k}_{j}',f'execute unless score @s bt_dr matches {(sm+2)%4+1} run return run '+c.f(f'go{sm}'),f'scoreboard players operation #v bt_s = {J_(j)[:-1]},limit=1] bt_v',f'execute as {J_(j)} run '+c.f(f'fl{k}_{j}'),'playsound minecraft:block.lever.click block @a[distance=..20] ~ ~ ~ 1 1.3',*[f'execute if score #v bt_s matches {v} run return run '+c.f(f'go{b}') for v,b in((0,b0),(1,b1))]); GO.append(f'execute if entity @e[type=minecraft:marker,tag=k34,tag=jn,tag=g{k},tag=i{j},distance=..0.6] run return run '+c.f(f'jn{k}_{j}'))
            st+=c.q(k,j,bx(j)+.5,0,a+3.5,1.05,2.05); st.append(c.label(CN[CL[j]]+' 갈림길',bx(j)+.5,2.3,a+3.5,TC[CL[j]],.85))
        for i,(x,z) in enumerate(ge): st.append(disp('amethyst_cluster',x+.5,.35,z+.5,.95,.95,.95,f'gm gm{k} gi{i}'))
        st+=c.k(k,90,g[0]+.5,.5,g[1]+.5,'tg'); [st.extend(c.k(k,91+i,x+.5,.5,z+.5,'tb')) for i,(x,z) in enumerate([s]+dead)]; st.append(disp('cauldron',s[0]+.5,.05,s[1]+.5,1.,.95,1.,f'ct ct{k}').replace('teleport_duration:8','teleport_duration:2')); st.append(c.label('타는 곳',s[0]+.5,1.5,a+5.6,'gold',1.)); st.append(c.label('도착',g[0]+.5,2.2,g[1]+.5,'green',1.2))
        c.W(f'home{k}','tag @s remove run',c.S('bt_p',-1),f'tp @e[type=minecraft:block_display,tag=ct{k},distance=..115] {pos(s[0]+.5,.05,s[1]+.5)}',*[f'tp @e[type=minecraft:block_display,tag=gm{k},tag=gi{i},distance=..115] {pos(x+.5,.35,z+.5)}' for i,(x,z) in enumerate(ge)],f'tag @e[type=minecraft:block_display,tag=gm{k},distance=..115] remove got',*[f'scoreboard players operation {J_(j)[:-1]},limit=1] bt_v = {J_(j)[:-1]},limit=1] bt_l' for j in range(n)],*[f'execute as {J_(j)} run '+c.f(f'sh{k}_{j}') for j in range(n)])
        INIT(c,k,*lay,*lay,*[f'execute as {J_(j)} run '+c.f(f'sh{k}_{j}') for j in range(n)]); core+=[init(c,k),f'execute if score @s bt_st matches {k} if entity @s[tag=run] unless entity {SLD} run '+c.f(f'home{k}'),f'execute if score @s bt_st matches {k} as {SLD} at @s run tp @e[type=minecraft:block_display,tag=ct{k},distance=..115] ~ ~-.55 ~']
        c.W(f'ar{k}',f'execute if entity @e[type=minecraft:block_display,tag=gm{k},tag=!got,distance=..115] run return run '+c.f('miss'),c.f('rest'),f'execute as {c.CORE} at @s run tag @s remove run',c.done(k))
        c.W(f'bd{k}',*[f'scoreboard players operation {J_(j)[:-1]},limit=1] bt_l = {J_(j)[:-1]},limit=1] bt_v' for j in range(n)],f'execute at {c.CORE} run tp {c.A("tag=bt_go,distance=..115")} {pos(s[0]+.5,0,s[1]+.5)} {[0,-90,180,90][sd]} 0',f'scoreboard players set {c.A("tag=bt_go,distance=..115")} bt_dr {sd+1}')
        st.append(c.rule(k,('기둥으로 갈림길을 미리 맞추고 금빛 판에서 광차를 타세요\n보석을 모두 모아 초록 도착 자리로 가야 합니다','색 꼬리가 있는 쪽에서 들어온 광차만 갈라지고,\n갈라진 갈림길은 저절로 반대로 넘어갑니다','같은 갈림길을 여러 번 지납니다. 지날 때마다 넘어가는 것까지 셈하세요')[k-1],6.6,1.1))
    hd=kit(c,'sl34',2); RM=[]
    for p,q in((0,2),(1,3),(0,1),(0,3),(2,1),(2,3)): RM+=[f'execute if score @s bt_dr matches {(x+2)%4+1} if block ~ ~ ~ minecraft:rail[shape={shape(p,q)}] run return run '+c.f(f'go{y}') for x,y in((p,q),(q,p))]
    c.W('sled',*hd,'execute if score @s bt_v matches -2 run return run '+c.S('bt_v',-1),'execute if score @s bt_v matches -1 align xz run tp @s ~.5 ~ ~.5','execute if score @s bt_v matches -1 run return run '+c.S('bt_v',2),*[f'execute if score @s bt_v matches 1 if score @s bt_dr matches {d+1} run tp @s {n_(x/2)} ~ {n_(z/2)}' for d,(x,z) in enumerate(D4)],'execute if score @s bt_v matches 1 run return run '+c.S('bt_v',0),*[f'execute if score @s bt_v matches 2 if score @s bt_dr matches {d+1} run return run '+c.f(f'go{d}') for d in range(4)],'execute as @e[type=minecraft:block_display,tag=gm,tag=!got,distance=..0.7] at @s run '+c.f('gem'),*[f'execute if entity @e[type=minecraft:marker,tag=k34,tag=tg,tag=g{k},distance=..0.6] run return run '+c.f(f'ar{k}') for k in(1,2,3)],'execute if entity @e[type=minecraft:marker,tag=k34,tag=tb,distance=..0.6] run return run '+c.f('miss2'),*GO,*RM,c.f('miss2'))
    for d,(x,z) in enumerate(D4): c.W(f'go{d}',c.S('bt_dr',d+1),f'tp @s {n_(x/2)} ~ {n_(z/2)}',c.S('bt_v',1))
    c.W('gem','tag @s add got','tp @s ~ ~-3 ~','particle minecraft:end_rod ~ ~.6 ~ .3 .3 .3 .05 16 force','playsound minecraft:block.amethyst_block.chime block @a[distance=..30] ~ ~ ~ 1.4 1.4')
    c.W('miss','execute on passengers run title @s actionbar '+c.tx('보석이 남아 있습니다. 갈림길을 다시 맞추세요','red'),c.f('ret')); c.W('miss2','execute on passengers run title @s actionbar '+c.tx('선로 끝입니다. 갈림길을 다시 맞추세요','red'),c.f('ret')); c.W('ret','execute on passengers run '+FALL,c.f('rest'))
    core.insert(0,SL('sl34')+c.f('sled')); core.insert(0,f'execute as {SLD} at @s unless score @s bt_p = {c.CORE} bt_p run '+c.f('ret'))          # 끊겼다 온 사람의 지난 광차
    core.append('execute if entity @s[tag=run] if score @s bt_t matches 40.. run '+c.S('bt_t',0)); core.append('scoreboard players add @s bt_t 1'); core.append(f'execute if entity @s[tag=run] if score @s bt_t matches 1 as {SLD} at @s run playsound minecraft:entity.minecart.riding block @a[distance=..30] ~ ~ ~ .5 1.2')
    c.W('feet2',NOJ,'execute if entity @s[tag=bt_sl] run return 0','execute unless block ~ ~-1 ~ minecraft:gold_block run return run '+c.S('bt_v',0),f'execute if entity {c.CORE[:-1]},tag=run] run return run title @s actionbar '+c.tx('광차가 달리고 있습니다','yellow'),'scoreboard players add @s bt_v 1','execute if score @s bt_v matches 1 run title @s actionbar '+c.tx('곧 출발합니다','gold'),'execute if score @s bt_v matches 16.. run '+c.f('board'))
    c.W('board',c.S('bt_v',0),'tag @s add bt_go',f'tag {c.CORE} add run',f'scoreboard players set {c.CORE} bt_t 0',*[f'execute if score {c.CORE} bt_st matches {k} run '+c.f(f'bd{k}') for k in(1,2,3)],'tag @s remove bt_go','execute at @s run '+c.f('ride'),f'scoreboard players operation {c.CORE} bt_p = @s bt_p')
    c.W('click',f'execute if entity {c.CORE[:-1]},tag=run] run return run title @a[tag=pusher] actionbar '+c.tx('광차가 달리는 동안에는 바꿀 수 없습니다','yellow'),'playsound minecraft:block.lever.click block @a[distance=..20] ~ ~ ~ 1 1',*[f'execute if entity @s[tag=g{k},tag=i{j}] as {c.E(k,f"tag=jn,tag=i{j}","k")} run return run '+c.f(f'fl{k}_{j}') for k,d in enumerate(m.D,1) for j in range(len(d['갈림']))]); c.W('core2',*core); return st+[f'scoreboard players set {c.CORE} bt_t 0']
# ───────── 35 보이지 않는 벽: 바닥 표시 없음. 부딪히면 잠깐 반짝
def lines35(d):          # 벽 칸 (x,z) — True 가 벽. 칸 n×n, 간격 sp
    n,sp=d['n'],d['간격']; S=sp*n+1; G=np.ones((S,S),bool); u=lambda v:slice(sp*v+1,sp*v+sp)
    for i in range(n):
        for r in range(n): G[u(i),u(r)]=False
    for (a,b),(c,e) in d['뚫림']: G[sp*min(a,c)+1:sp*max(a,c)+sp,sp*min(b,e)+1:sp*max(b,e)+sp]=False
    G[u(d['들']),0]=False; G[u(d['날']),S-1]=False; return G
def X35(d): return -((d['간격']*d['n']+2)//2)
def room35():
    D=J(35); m=chain([(9 if d['간격']==2 else 8,d['간격']*d['n']+6,8,0) for d in D]); m.D=D; bar=R('barrier'); m.keep=np.zeros(m.V.shape,bool)
    for d,(a,e) in zip(D,m.st):
        G=lines35(d); S=len(G); x0=X35(d); m.f((m.z>=a+3)&(m.z<a+3+S)&m.A&(m.y>=0)&(m.y<4),bar); m.f((m.z>=a+1)&(m.z<a+5+S)&(m.ax<(9 if d['간격']==2 else 8))&(m.y==-1),R('polished_andesite')); m.keep|=(m.z>=a+1)&(m.z<a+5+S)&(m.y==-1)
        for x in range(S):
            for z in range(S):
                if not G[x,z]: [m.p(x0+x,y,a+3+z,AIR) for y in range(4)]
    return fin(m,35,5)
def cmd35(c,m):
    st=[c.rule(k,('보이지 않는 벽이 미로를 이룹니다\n부딪힌 벽은 잠깐 반짝입니다','막다른 길이 더 깊어집니다','길이 좁아지고 훨씬 길어집니다')[k-1],5.8) for k in(1,2,3)]; c.W('core2',*[c.reach(k,e-1) for k,(a,e) in enumerate(m.st,1)])
    c.W('feet2',NOJ,'scoreboard players set #n bt_s 0',*[f'execute if block ~{.36*x:g} ~ ~{.36*z:g} minecraft:barrier run '+c.f(f'bp{q}') for q,(x,z) in enumerate(D4)],'execute if score #n bt_s matches 0 run tag @s remove bt_on','execute if score #n bt_s matches 1 unless entity @s[tag=bt_on] run playsound minecraft:block.amethyst_block.hit block @s ~ ~ ~ .8 1.2','execute if score #n bt_s matches 1 run tag @s add bt_on')
    for q,(x,z) in enumerate(D4): c.W(f'bp{q}','scoreboard players set #n bt_s 1',f'execute unless entity @s[tag=bt_on] run particle minecraft:end_rod ~{.4*x:g} ~1.1 ~{.4*z:g} {.05 if x else .35} .5 {.05 if z else .35} 0 9 normal @s')
    return st
for _k in(13,21,22,24,30,31,32,34,35): setattr(Q,f'room{_k}',globals()[f'room{_k}']); setattr(Q,f'cmd{_k}',globals()[f'cmd{_k}'])
