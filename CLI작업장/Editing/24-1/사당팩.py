"""사당 데이터팩: 입구 원판 → 개인 던전(차원 bt_shrine:room) → 해결·포기하면 그 입구로. 1호 별조각 쌓기(테트리스), 2호 이어지는 촛불.
만들기(폴더, 입구={번호:(x,y,z,돌아올x,y,z,돌아볼방향)}, 칸, 누구, 끊김기다림틱)   x·z 는 원판 한가운데 좌표"""
import json,pathlib,shutil,struct,gzip,sys,functools; HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); import 사당방 as B; from 개인던전팩 import sel
NS='bt_shrine'; DIM=NS+':room'; GAP=256; Y0=64; NAME={1:'별조각 쌓기',2:'이어지는 촛불'}; HOW={1:'떨어지는 조각을 쌓아 가로줄 열둘을 지우세요',2:'정해진 수의 초로 불씨와 촛대를 모두 이으세요'}
AIM=12; COL=['light_blue','yellow','magenta','lime','red','blue','orange']
SH=[[(-1,0),(0,0),(1,0),(2,0)],[(0,0),(1,0),(0,1),(1,1)],[(-1,0),(0,0),(1,0),(0,1)],[(-1,0),(0,0),(0,1),(1,1)],[(-1,1),(0,1),(0,0),(1,0)],[(-1,1),(-1,0),(0,0),(1,0)],[(1,1),(-1,0),(0,0),(1,0)]]
def rots(t):
    if t==1: return [SH[1]]*4
    if t==0: return [[(-1,0),(0,0),(1,0),(2,0)],[(1,1),(1,0),(1,-1),(1,-2)],[(-1,-1),(0,-1),(1,-1),(2,-1)],[(0,1),(0,0),(0,-1),(0,-2)]]
    o=[SH[t]]; [o.append([(y,-x) for x,y in o[-1]]) for _ in range(3)]; return o
ROT=[rots(t) for t in range(7)]
def nbt(v):
    if isinstance(v,int): return 3,struct.pack('>i',v)
    if isinstance(v,str): b=v.encode(); return 8,struct.pack('>H',len(b))+b
    if isinstance(v,list): q=[nbt(e) for e in v]; return 9,bytes([q[0][0] if q else 0])+struct.pack('>i',len(q))+b''.join(e[1] for e in q)
    if isinstance(v,dict):
        o=b''
        for k,e in v.items(): t,b=nbt(e); n=k.encode(); o+=bytes([t])+struct.pack('>H',len(n))+n+b
        return 10,o+b'\0'
def structure(m,p):
    V=m.V; pal={}; bl=[]; import numpy as np
    for y,z,x in np.argwhere(m.on): i=int(V[y,z,x]); bl.append({'pos':[int(x),int(y),int(z)],'state':pal.setdefault(i,len(pal))})
    P=[]
    for i in pal: n=B.io.REG.keys[i].split('[')[0]; pr=B.io.REG.props[i]; P.append({'Name':n,**({'Properties':{k:str(v) for k,v in pr.items()}} if pr else {})})
    p.parent.mkdir(parents=True,exist_ok=True); open(p,'wb').write(gzip.compress(b'\x0a\0\0'+nbt({'DataVersion':4903,'size':[V.shape[2],V.shape[0],V.shape[1]],'palette':P,'blocks':bl,'entities':[]})[1])); return len(bl)
def 만들기(out,doors,slots=8,who='@a',grace=1200):
    out=pathlib.Path(out); shutil.rmtree(out,ignore_errors=True); F=out/f'data/{NS}/function'; cnt=[0]
    def w(n,*L):
        q=[]; [q.extend(e) if isinstance(e,(list,tuple)) else q.append(e) for e in L]; p=F/(n+'.mcfunction'); p.parent.mkdir(parents=True,exist_ok=True); p.write_text('\n'.join(q)+'\n',encoding='utf8'); cnt[0]+=len(q)
    def j(p,o): p=out/p; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
    fn=lambda n:f'function {NS}:{n}'; A=lambda e='': sel(who,e); tx=lambda t,c='white',**k: json.dumps({'text':t,'color':c,**k},ensure_ascii=False)
    CORE='@e[type=minecraft:marker,tag=bt_core,distance=..110,limit=1,sort=nearest]'; PC='@e[type=minecraft:marker,tag=bt_pc,distance=..70,limit=1]'; near=A('distance=..110')
    def tell(n,main,sub='',c='aqua',snd=None): w('say/'+n,'title @s times 5 45 15',f'title @s subtitle {tx(sub,"white")}',f'title @s title {tx(main,c)}',*( [f'playsound {snd} master @s ~ ~ ~ 1 1'] if snd else [])); return f'execute as {near} at @s run '+fn('say/'+n)
    def bar(n,js): w('say/'+n,'title @s actionbar '+js); return fn('say/'+n)
    j('pack.mcmeta',{'pack':{'description':'BearTycoon 사당: 사람마다 따로 열리는 퍼즐 던전(1호 별조각 쌓기, 2호 이어지는 촛불)','min_format':[107,1],'max_format':[107,1]}})
    j(f'data/{NS}/dimension_type/room.json',{'ambient_light':.06,'attributes':{'minecraft:gameplay/bed_rule':{'can_set_spawn':'never','can_sleep':'never','explodes':False},'minecraft:gameplay/respawn_anchor_works':False,'minecraft:visual/fog_color':'#0b2a33','minecraft:visual/sky_color':'#000000','minecraft:visual/sky_light_factor':0.0},'coordinate_scale':1.0,'has_ceiling':False,'has_ender_dragon_fight':False,'has_fixed_time':True,'has_skylight':False,'height':128,'infiniburn':'#minecraft:infiniburn_overworld','logical_height':128,'min_y':0,'monster_spawn_block_light_limit':0,'monster_spawn_light_level':0,'skybox':'none'})
    j(f'data/{NS}/dimension/room.json',{'type':DIM,'generator':{'type':'minecraft:flat','settings':{'biome':'minecraft:the_void','features':False,'lakes':False,'layers':[{'block':'minecraft:air','height':1}],'structure_overrides':[]}}})
    j('data/minecraft/tags/function/load.json',{'values':[NS+':load']}); j('data/minecraft/tags/function/tick.json',{'values':[NS+':tick']})
    j(f'data/{NS}/advancement/click.json',{'criteria':{'c':{'trigger':'minecraft:player_interacted_with_entity'}},'rewards':{'function':NS+':click'}})
    rooms={1:B.방1(),2:B.방2()}; tick=[]
    for s in doors: print('사당',s,'블록',structure(rooms[s],out/f'data/{NS}/structure/s{s}.nbt'))
    OB='bt_run bt_room bt_gm bt_w bt_x bt_st bt_t bt_k bt_ty bt_ro bt_nx bt_g bt_gi bt_ln bt_ok bt_kr bt_pl bt_pr bt_pt bt_pd bt_pn bt_hl bt_hr bt_ht bt_hd bt_b bt_cl bt_n'.split()
    w('load',['scoreboard objectives add bt_s dummy','scoreboard objectives add bt_quit trigger',*[f'scoreboard objectives add {o} dummy' for o in OB],*[f'scoreboard objectives add bt_done{s} dummy' for s in doors],f'scoreboard players set #grace bt_s {grace}','scoreboard players add #runs bt_s 0','scoreboard players set #4 bt_s 4',*[f'scoreboard players add #st_{s}_{n} bt_s 0' for s in doors for n in range(1,slots+1)]])
    w('gm_save','scoreboard players set @s bt_gm 2','execute if entity @s[gamemode=survival] run scoreboard players set @s bt_gm 0','execute if entity @s[gamemode=creative] run scoreboard players set @s bt_gm 1','gamemode adventure @s')
    w('gm_back','execute if score @s bt_gm matches 0 run gamemode survival @s','execute if score @s bt_gm matches 1 run gamemode creative @s','effect clear @s minecraft:resistance',*[f'scoreboard players reset @s {o}' for o in('bt_gm','bt_run','bt_room','bt_w','bt_x')])
    w('drop','# 던전 밖으로 나간 사람(죽음·순간이동): 기록만 지움',fn('gm_back')); w('full','title @s actionbar '+tx('던전이 모두 차 있습니다. 자리가 나면 들어갑니다','yellow'))
    w('click','advancement revoke @s only '+NS+':click','execute at @s as @e[type=minecraft:interaction,tag=bt_c,distance=..9] if data entity @s interaction at @s run '+fn('can/click'))
    noSpec=',gamemode=!spectator' if who=='@a' else ''
    for s,(ex,ey,ez,bx,by,bz,byaw) in doors.items():
        here=f'x={ex},y={ey},z={ez},distance=..2.7{noSpec}'
        tick+=[f'execute positioned {ex} {ey} {ez} as {A(here)} at @s run '+fn(f's{s}/wait')]
        w(f's{s}/wait','execute if score @s bt_room matches 1.. run return 0','scoreboard players add @s bt_w 2',*[f'execute if score @s bt_w matches {2*q}..{2*q+1} run title @s actionbar '+tx(f'{NAME[s]} — {3-q//10}초 뒤 들어갑니다','aqua') for q in(1,10,20)],*[f'execute if score @s bt_w matches {q}..{q+1} run playsound minecraft:block.amethyst_block.chime block @s ~ ~ ~ 1 {p}' for q,p in((2,.8),(20,1.),(40,1.2))],'execute if score @s bt_w matches 60.. run '+fn(f's{s}/enter'))
        w(f's{s}/enter','# 빈 던전 하나를 골라 원판 위 사람 모두에게 줌',f'scoreboard players set {A(here)} bt_w 1','scoreboard players set #pick bt_s 0',*[f'execute if score #pick bt_s matches 0 if score #st_{s}_{n} bt_s matches 0 run scoreboard players set #pick bt_s {n}' for n in range(1,slots+1)],f'execute if score #pick bt_s matches 0 run return run execute as {A(here)} run '+fn('full'),'scoreboard players add #runs bt_s 1',*[f'execute if score #pick bt_s matches {n} run return run '+fn(f's{s}/r{n}/open') for n in range(1,slots+1)])
        w(f's{s}/home','# 이 사당 입구로(@s)',fn('gm_back'),f'execute in minecraft:overworld run tp @s {bx} {by} {bz} {byaw} 0','execute at @s run playsound minecraft:block.beacon.deactivate master @s ~ ~ ~ .7 1.4')
        w(f's{s}/quit','scoreboard players set #out bt_s 1',fn(f's{s}/home'),'title @s actionbar '+tx('포기하고 입구로 돌아왔습니다','gray'))
        w(f's{s}/solve','# 해결(@s): 증표는 한 사람 한 번','scoreboard players set #out bt_s 1',fn(f's{s}/home'),'# 입구로 온 뒤에 줘야 짐이 가득 차도 발밑에 떨어짐',f'execute unless score @s bt_done{s} matches 1.. at @s run '+fn(f's{s}/reward'),'title @s times 10 60 20',f'title @s subtitle {tx(NAME[s])}',f'title @s title {tx("사당을 풀었습니다","aqua")}','execute at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1')
        w(f's{s}/reward',f'scoreboard players set @s bt_done{s} 1',f'give @s minecraft:echo_shard[minecraft:item_name={tx(NAME[s]+" 사당의 증표","aqua")},minecraft:lore=[{tx("사당 "+str(s)+"호를 푼 이에게","gray")}],minecraft:rarity="rare",minecraft:enchantment_glint_override=true,minecraft:custom_data={{bt_seal:{s}}}] 1')
        w(f's{s}/mark','# 이미 푼 사람에게만 보이는 빛 가루',f'particle minecraft:end_rod {ex} {ey+20} {ez-9} 3 3 3 0.01 6 force @s')
        tick+=[f'execute if score #clock bt_s matches 0 positioned {ex} {ey} {ez} as {A("distance=..90,scores={bt_done%d=1..}"%s)} run '+fn(f's{s}/mark')]
        zmax=rooms[s].V.shape[1]-12
        for n in range(1,slots+1):
            X,Z=n*GAP,s*GAP; st,run,idle=f'#st_{s}_{n}',f'#run_{s}_{n}',f'#idle_{s}_{n}'; D=f's{s}/r{n}'; ID=s*100+n; area=f'{X-16} {Z-16} {X+15} {Z+zmax}'; mine=A(f'scores={{bt_room={ID}}}'); org=f'positioned {X}.0 {Y0} {Z}.0'
            w(D+'/open',f'scoreboard players set {st} bt_s 1',f'scoreboard players operation {run} bt_s = #runs bt_s',f'scoreboard players set {idle} bt_s 0',f'execute as {A(here)} unless score @s bt_room matches 1.. run '+fn(D+'/join'),f'execute in {DIM} run forceload add {area}')
            w(D+'/join',f'scoreboard players set @s bt_room {ID}',f'scoreboard players operation @s bt_run = {run} bt_s','scoreboard players set @s bt_quit 0','scoreboard players enable @s bt_quit')
            wipe=f'execute in {DIM} run kill @e[type=!minecraft:player,type=!minecraft:mannequin,x={X-16},y=0,z={Z-16},dx=32,dy=127,dz={zmax+20}]'
            w(D+'/ready',f'scoreboard players set {st} bt_s 2',wipe,f'place template {NS}:s{s} {X-15} {Y0-rooms[s].Y0} {Z-12}',f'execute {org} run '+fn(f's{s}/start'),f'execute as {mine} if score @s bt_run = {run} bt_s run '+fn(D+'/in'))
            w(D+'/in',fn('gm_save'),f'tp @s {X}.0 {Y0} {Z}.0 0 0','title @s times 10 70 20',f'title @s subtitle {tx(HOW[s])}',f'title @s title {tx(NAME[s],"aqua")}',f'execute in {DIM} positioned {X} {Y0} {Z} run playsound minecraft:block.beacon.activate master @s ~ ~ ~ .8 1.2')
            w(D+'/run','scoreboard players set #c bt_s 0','scoreboard players set #out bt_s 0',f'execute as {mine} if score @s bt_run = {run} bt_s run '+fn(D+'/one'),'# 마지막 사람이 풀거나 포기해 나가면 바로 비움',f'execute if score #out bt_s matches 1 unless entity {mine} run return run '+fn(D+'/free'),'# 안에 사람이 있을 때만 장치가 움직임',f'execute if score #c bt_s matches 1.. in {DIM} {org} as {CORE} at @s run '+fn(f's{s}/core'),f'execute if score #c bt_s matches 1.. run return run scoreboard players set {idle} bt_s 0',f'scoreboard players add {idle} bt_s 1',f'execute if score {idle} bt_s >= #grace bt_s run '+fn(D+'/free'))
            w(D+'/one','scoreboard players add #c bt_s 1',f'execute at @s unless dimension {DIM} run return run '+fn('drop'),'execute if score @s bt_quit matches 1.. run return run '+fn(f's{s}/quit'),f'execute at @s if entity @s[y=0,dy={Y0-6}] run tp @s {X}.0 {Y0} {Z+(17 if s==1 else 0)}.0 0 0','# 닫힌 문을 넘어간 사람은 그 방으로 되돌림',*[f'execute at @s if score {CORE} bt_st matches {st_} if entity @s[x={X-16},dx=32,y=0,dy=127,z={Z+zz},dz=120] run tp @s {X}.0 {Y0} {Z+bk}.5 0 0' for st_,zz,bk in([('0..1',40,17)] if s==1 else [(i+1,rooms[2].ends[i]+3,B.STG[i][0]) for i in range(3)])],'execute at @s run '+fn(f's{s}/feet'))
            w(D+'/free','# 비움: 청크도 놓아 줌',f'scoreboard players set {st} bt_s 0',f'scoreboard players set {run} bt_s 0',wipe,f'execute in {DIM} run forceload remove {area}')
            tick+=[f'execute if score {st} bt_s matches 1 in {DIM} if loaded {X-16} {Y0} {Z-16} if loaded {X+15} {Y0} {Z-16} if loaded {X-16} {Y0} {Z+zmax} if loaded {X+15} {Y0} {Z+zmax} if loaded {X} {Y0} {Z+48} run '+fn(D+'/ready'),f'execute if score {st} bt_s matches 2 run '+fn(D+'/run'),f'execute as {mine} unless score @s bt_run = {run} bt_s run '+fn(f's{s}/home')]
    # 발밑 판 공통: 붉은 판 = 나가기, 빛판 = 증표
    common=lambda s:['effect give @s minecraft:resistance 3 4 true','effect give @s minecraft:saturation 3 0 true','execute if block ~ ~-1 ~ minecraft:pearlescent_froglight run return run '+fn(f's{s}/solve'),'execute if block ~ ~-1 ~ minecraft:red_concrete run '+fn(f's{s}/leave'),'execute unless block ~ ~-1 ~ minecraft:red_concrete unless block ~ ~-1 ~ minecraft:yellow_concrete run scoreboard players set @s bt_x 0']
    for s in doors: w(f's{s}/leave','scoreboard players add @s bt_x 1',*[f'execute if score @s bt_x matches {q} run title @s actionbar '+tx(f'포기하고 나가기 — {3-q//20}초','red') for q in(1,21,41)],'execute if score @s bt_x matches 60.. run '+fn(f's{s}/quit'))
    label=lambda t,x,y,z,c='white',sc=1.: f'summon minecraft:text_display ~{x} ~{y} ~{z} {{Tags:["bt_txt"],billboard:"center",text:{tx(t,c)},background:1073741824,brightness:{{sky:15,block:15}},transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[{sc}f,{sc}f,{sc}f]}}}}'
    intro=lambda s:[f'summon minecraft:marker ~ ~ ~ {{Tags:["bt_core"]}}',label('포기하고 나가기\n(3초 서 있기)',0,1.3,-8,'red',.9),label(NAME[s],0,6.2,10.6,'aqua',2.4),label(HOW[s],0,5.0,10.6,'white',1.2)]
    if 1 in doors: tetris(w,fn,tx,tell,bar,label,intro,common,CORE,PC,near)
    if 2 in doors: candle(w,fn,tx,tell,bar,label,intro,common,CORE,near,rooms[2])
    w('tick','scoreboard players add #clock bt_s 1','execute store result score #now bt_s run time query gametime','execute if score #clock bt_s matches 20.. run scoreboard players set #clock bt_s 0',f'scoreboard players remove {A("scores={bt_w=1..}")} bt_w 1',*tick); print('명령 줄',cnt[0],'쓰는 칸',slots); return rooms
def tetris(w,fn,tx,tell,bar,label,intro,common,CORE,PC,near):
    Z,BY=B.BZ,B.BY; BD=f'~-5 ~{BY} ~{Z} ~4 ~{BY+17} ~{Z}'; S=lambda o,v:f'scoreboard players set @s {o} {v}'; IF=lambda o,v,c:f'execute if score @s {o} matches {v} run {c}'
    pads=[('light_blue_concrete','bt_pl'),('cyan_concrete','bt_pr'),('yellow_concrete','bt_pt'),('orange_concrete','bt_pd'),('white_concrete','bt_pn')]
    w('s1/feet',common(1),*[f'execute if block ~ ~-1 ~ minecraft:{b} run scoreboard players set {CORE} {o} 1' for b,o in pads],*[f'execute if score {CORE} bt_st matches 1 if block ~ ~-1 ~ minecraft:{b} run title @s actionbar '+json.dumps([{'text':t+'   ','color':c},{'text':'지운 줄 ','color':'aqua'},{'score':{'name':CORE,'objective':'bt_ln'},'color':'white'},{'text':f' / {AIM}','color':'gray'}],ensure_ascii=False) for (b,_),t,c in zip(pads,('◀ 왼쪽','오른쪽 ▶','▲ 돌리기','▼ 빨리 내리기','가운데'),('aqua','aqua','yellow','gold','white'))])
    w('s1/start',intro(1),f'summon minecraft:marker ~.5 ~{BY+16}.5 ~{Z}.5 {{Tags:["bt_pc"]}}',*[f'scoreboard players set {CORE} {o} 0' for o in('bt_st','bt_ln','bt_g','bt_hl','bt_hr','bt_ht','bt_hd','bt_pl','bt_pr','bt_pt','bt_pd','bt_pn','bt_k','bt_ty','bt_ro')],
        *[label(t,x,.55,z,c,1.) for t,x,z,c in(('◀ 왼쪽',2,22,'aqua'),('오른쪽 ▶',-2,22,'aqua'),('▲ 돌리기',0,24,'yellow'),('▼ 빨리 내리기',0,20,'gold'))],label('다음 조각',-9,14.6,Z-.6,'white',2.2),label('지운 줄',10,14.6,Z-.6,'white',2.2),label('흰 판 위에 서면 시작합니다',0,9,Z-.8,'white',3.2).replace('"bt_txt"','"bt_txt","bt_go"'))
    w('s1/core',IF('bt_st','0',f'execute if score @s bt_pn matches 1 run '+fn('tet/begin')),IF('bt_st','1',fn('tet/tick')),*[S(o,0) for o in('bt_pl','bt_pr','bt_pt','bt_pd','bt_pn')])
    w('tet/begin',S('bt_st',1),'kill @e[type=minecraft:text_display,tag=bt_go,distance=..70]',fn('tet/pick'),fn('tet/spawn'),tell('t_go','시작','가로줄 열둘을 지우세요','aqua','minecraft:block.note_block.bell'))
    # 조각 뽑기: 일곱 가지가 한 바퀴 다 나온 뒤 다시(가방 방식)
    w('tet/pick',f'execute if entity @s[{",".join(f"tag=bag{t}" for t in range(7))}] run '+fn('tet/bag'),'execute store result score @s bt_nx run random value 0..6',*[f'execute if score @s bt_nx matches {t} if entity @s[tag=bag{t}] run return run '+fn('tet/pick') for t in range(7)],*[IF('bt_nx',t,f'tag @s add bag{t}') for t in range(7)])
    w('tet/bag',*[f'tag @s remove bag{t}' for t in range(7)])
    w('tet/spawn','scoreboard players operation @s bt_ty = @s bt_nx',S('bt_ro',0),fn('tet/pick'),fn('tet/key'),S('bt_g',0),S('bt_hd',-10),f'tp {PC} ~.5 ~{BY+16}.5 ~{Z}.5',fn('tet/next'),fn('tet/test'),'execute if score @s bt_ok matches 0 run return run '+fn('tet/over'),fn('tet/draw'))
    w('tet/key','scoreboard players operation @s bt_k = @s bt_ty','scoreboard players operation @s bt_k *= #4 bt_s','scoreboard players operation @s bt_k += @s bt_ro')
    w('tet/next',f'fill ~-11 ~10 ~{Z} ~-8 ~13 ~{Z} minecraft:air',*[f'execute if score @s bt_nx matches {t} positioned ~-9.5 ~11.5 ~{Z}.5 run '+fn(f'tet/d{t*4}') for t in range(7)])
    cell=lambda c:f'~{-c[0]} ~{c[1]} ~'
    for t in range(7):
        for r in range(4): w(f'tet/d{t*4+r}',*[f'setblock {cell(c)} minecraft:{COL[t]}_concrete' for c in ROT[t][r]]); w(f'tet/e{t*4+r}',*[f'setblock {cell(c)} minecraft:air' for c in ROT[t][r]])
    for n,q in(('draw','d'),('erase','e')): w('tet/'+n,*[f'execute if score @s bt_k matches {k} at {PC} run return run '+fn(f'tet/{q}{k}') for k in range(28)])
    w('tet/test',S('bt_ok',0),*[f'execute if score @s bt_k matches {t*4+r} at {PC} '+' '.join(f'if block {cell(c)} minecraft:air' for c in ROT[t][r])+' run return run '+S('bt_ok',1) for t in range(7) for r in range(4)])
    mv=lambda dx,dy=0:f'execute as {PC} at @s run tp @s ~{dx} ~{dy} ~'; T=fn('tet/test')
    for n,dx in(('left',1),('right',-1)): w('tet/'+n,fn('tet/erase'),mv(dx),T,IF('bt_ok',0,mv(-dx)),fn('tet/draw'),IF('bt_ok',1,f'execute as {near} at @s run playsound minecraft:block.note_block.hat block @s ~ ~ ~ .5 1.4'))
    w('tet/turn',fn('tet/erase'),'scoreboard players operation @s bt_kr = @s bt_ro','scoreboard players add @s bt_ro 1',IF('bt_ro','4..',S('bt_ro',0)),fn('tet/key'),T,IF('bt_ok',0,fn('tet/kick')),fn('tet/draw'),f'execute as {near} at @s run playsound minecraft:block.note_block.hat block @s ~ ~ ~ .5 1.8')
    w('tet/kick','# 벽·블록에 걸리면 옆이나 위로 밀어 봄',*[q for a,b in((1,0),(-2,0),(3,0),(-4,0),(2,1)) for q in(mv(a,b),T,'execute if score @s bt_ok matches 1 run return 0')],mv(0,-1),'scoreboard players operation @s bt_ro = @s bt_kr',fn('tet/key'))
    w('tet/down',S('bt_g',0),fn('tet/erase'),mv(0,-1),T,IF('bt_ok',1,'return run '+fn('tet/draw')),mv(0,1),fn('tet/draw'),fn('tet/lock'))
    w('tet/lock',f'execute as {near} at @s run playsound minecraft:block.deepslate_tiles.place block @s ~ ~ ~ .8 .8','scoreboard players operation @s bt_n = @s bt_ln',*[f'execute '+' '.join(f'unless block ~{x} ~{BY+r} ~{Z} minecraft:air' for x in range(-5,5))+' run '+fn(f'tet/r{r}') for r in range(17,-1,-1)],'execute unless score @s bt_n = @s bt_ln run '+fn('tet/gain'),IF('bt_ln',f'{AIM}..','return run '+fn('tet/win')),fn('tet/spawn'))
    for r in range(18): w(f'tet/r{r}','scoreboard players add @s bt_ln 1',f'particle minecraft:end_rod ~ ~{BY+r}.5 ~{Z-.6} 2.6 .1 .1 .02 30 force',*([f'clone ~-5 ~{BY+r+1} ~{Z} ~4 ~{BY+17} ~{Z} ~-5 ~{BY+r} ~{Z} replace force'] if r<17 else []),f'fill ~-5 ~{BY+17} ~{Z} ~4 ~{BY+17} ~{Z} minecraft:air')
    w('tet/lamps',*[f'execute if score @s bt_ln matches {i}.. run setblock ~9 ~{BY+i} ~{Z} minecraft:sea_lantern' for i in range(1,AIM+1)],*[f'execute unless score @s bt_ln matches {i}.. run setblock ~9 ~{BY+i} ~{Z} minecraft:redstone_lamp' for i in range(1,AIM+1)])
    left=json.dumps([{'text':'지운 줄 ','color':'aqua'},{'score':{'name':CORE,'objective':'bt_ln'},'color':'white'},{'text':f' / {AIM}','color':'gray'}],ensure_ascii=False)
    w('say/t_line','title @s actionbar '+left,'playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ .8 1.2'); w('tet/gain',fn('tet/lamps'),f'execute as {near} at @s run '+fn('say/t_line'))
    w('tet/over','# 꼭대기까지 참: 판을 비우고 넉 줄 단위로 되돌아감',f'fill {BD} minecraft:air','scoreboard players operation @s bt_ln /= #4 bt_s','scoreboard players operation @s bt_ln *= #4 bt_s',fn('tet/lamps'),tell('t_over','판이 가득 찼습니다','넉 줄 단위로 되돌아가 다시 쌓습니다','red','minecraft:block.beacon.deactivate'),fn('tet/spawn'))
    w('tet/win',S('bt_st',2),f'fill {BD} minecraft:air',f'fill ~-11 ~10 ~{Z} ~-8 ~13 ~{Z} minecraft:air',f'fill ~-3 ~0 ~{Z} ~2 ~7 ~{Z+1} minecraft:air',f'fill ~-3 ~-1 ~27 ~2 ~-1 ~{Z+1} minecraft:polished_tuff',f'fill ~-1 ~-1 ~27 ~0 ~-1 ~{Z+1} minecraft:sea_lantern',f'fill ~-3 ~0 ~27 ~2 ~19 ~27 minecraft:air',f'fill ~-4 ~0 ~27 ~-4 ~0 ~{Z-1} minecraft:barrier',f'fill ~3 ~0 ~27 ~3 ~0 ~{Z-1} minecraft:barrier',tell('t_win','길이 열렸습니다','다리를 건너 제단의 빛판에 서세요','green','minecraft:block.end_portal.spawn'))
    hold=lambda p,h,f,a,b:[IF(p,0,S(h,0)),IF(p,1,f'scoreboard players add @s {h} 1'),f'execute if score @s {p} matches 1 if score @s {h} matches 1 run '+fn(f),f'execute if score @s {p} matches 1 if score @s {h} matches {a}.. run '+fn(f),IF(h,f'{a}..',S(h,b))]
    w('tet/tick',hold('bt_pl','bt_hl','tet/left',9,6),hold('bt_pr','bt_hr','tet/right',9,6),hold('bt_pt','bt_ht','tet/turn',15,2),
        'execute if score @s bt_pd matches 0 run '+S('bt_hd',0),IF('bt_pd',1,'scoreboard players add @s bt_hd 1'),'execute if score @s bt_pd matches 1 if score @s bt_hd matches 2.. run return run '+fn('tet/fast'),
        '# 떨어지는 빠르기: 지운 줄이 늘수록 빨라짐(16틱 → 6틱)',S('bt_gi',16),'scoreboard players operation @s bt_gi -= @s bt_ln',IF('bt_gi','..5',S('bt_gi',6)),'scoreboard players add @s bt_g 1','execute if score @s bt_g >= @s bt_gi run '+fn('tet/down'))
    w('tet/fast',S('bt_hd',0),fn('tet/down'))
def candle(w,fn,tx,tell,bar,label,intro,common,CORE,near,m):
    D=B.판(); S=lambda o,v:f'scoreboard players set @s {o} {v}'; IF=lambda o,v,c:f'execute if score @s {o} matches {v} run {c}'; C=lambda o,v,c:f'execute if score {CORE} {o} matches {v} run {c}'
    w('s2/feet',common(2),'execute if block ~ ~-1 ~ minecraft:yellow_concrete run '+fn('can/again_wait'),'execute if score #clock bt_s matches 0 unless score @s bt_x matches 1.. '+f'if score {CORE} bt_st matches 1..3 run '+fn('say/c_left'))
    js=json.dumps([{'text':'남은 초 ','color':'gold'},{'score':{'name':CORE,'objective':'bt_b'},'color':'white'}],ensure_ascii=False); w('say/c_left','title @s actionbar '+js)
    w('can/again_wait','scoreboard players add @s bt_x 1',*[f'execute if score @s bt_x matches {q} run title @s actionbar '+tx(f'초를 모두 거두기 — {2-q//20}초','yellow') for q in(1,21)],f'execute if score @s bt_x matches 40 as {CORE} at @s run '+fn('can/clear'))
    st=[]
    for s,(b,(a,z0)) in enumerate(zip(D,B.STG),1):
        bad={tuple(c) for c in b['막힘']}; src={tuple(t['샘']) for t in b['나무']}; tg={tuple(c):k for k,t in enumerate(b['나무']) for c in t['목표']}
        for cx in range(b['W']):
            for cy in range(b['H']):
                X,Z=B.cell(b,z0,(cx,cy)); c=(cx,cy)
                if c in tg: st.append(f'summon minecraft:marker ~{X}.5 ~ ~{Z}.5 {{Tags:["bt_w","bt_w{s}","bt_tg","bt_t{"rb"[tg[c]]}"]}}'.replace('~-0.5','~-.5') if X>=0 else f'summon minecraft:marker ~{X+.5} ~ ~{Z}.5 {{Tags:["bt_w","bt_w{s}","bt_tg","bt_t{"rb"[tg[c]]}"]}}')
                elif c not in bad and c not in src: st.append(f'summon minecraft:interaction ~{X+.5} ~ ~{Z+.5} {{width:1f,height:.06f,response:1b,Tags:["bt_c","bt_c{s}"]}}')
        st.append(label('초를 모두 거두기\n(2초 서 있기)',b['W']/2+2.5,1.2,a+1,'yellow',.8))
        st.append(label(('바닥을 눌러 초를 놓고, 다시 눌러 거둡니다\n촛불은 앞뒤·양옆으로만 옮겨붙습니다','초를 나눠 쓰는 길을 찾으세요','붉은 불과 푸른 불은 맞닿으면 꺼집니다\n바닥 색이 같은 촛대에 이으세요')[s-1],0,6.4,m.ends[s-1]+.4,'white',1.3))
    w('s2/start',intro(2),st,f'scoreboard players set {CORE} bt_st 1',f'scoreboard players set {CORE} bt_b {D[0]["초"]}',f'scoreboard players set {CORE} bt_cl 0',f'scoreboard players set {CORE} bt_t 0')
    w('s2/core','scoreboard players add @s bt_t 1','execute unless score @s bt_t matches 3.. run return 0',S('bt_t',0),*[IF('bt_st',s,fn(f'can/s{s}')) for s in(1,2,3)])
    WK=lambda s,e='':f'@e[type=minecraft:marker,tag=bt_w{s}{e},distance=..110]'; N4=('~1 ~ ~','~-1 ~ ~','~ ~ ~1','~ ~ ~-1')
    w('can/click','data remove entity @s interaction','# 누르고 있는 동안(4틱마다 되풀이)은 한 번만 셈','scoreboard players operation #old bt_s = @s bt_hd','scoreboard players operation @s bt_hd = #now bt_s','scoreboard players add @s bt_hd 8','execute if score #old bt_s > #now bt_s run return 0',*[f'execute if entity @s[tag=bt_c{s}] if score {CORE} bt_st matches {s} run return run '+fn(f'can/t{s}') for s in(1,2,3)])
    w('can/take','data modify entity @s height set value 0.06f','setblock ~ ~ ~ minecraft:air','kill @e[type=minecraft:marker,tag=bt_put,distance=..0.6]',f'scoreboard players add {CORE} bt_b 1','playsound minecraft:block.candle.break block @a[distance=..16] ~ ~ ~ 1 1')
    w('can/hot',*[f'execute if block {n} minecraft:orange_candle[lit=true] run tag @s add hr' for n in N4],*[f'execute if block {n} minecraft:campfire run tag @s add hr' for n in N4],*[f'execute if block {n} minecraft:light_blue_candle[lit=true] run tag @s add hb' for n in N4],*[f'execute if block {n} minecraft:soul_campfire run tag @s add hb' for n in N4])
    for c,n in(('orange','r'),('light_blue','b')): w('can/lit_'+n,'tag @s add bt_lit',f'execute if entity @s[tag=bt_tg] run setblock ~ ~ ~ minecraft:{c}_candle[candles=4,lit=true]',f'execute unless entity @s[tag=bt_tg] run setblock ~ ~ ~ minecraft:{c}_candle[candles=1,lit=true]','particle minecraft:small_flame ~ ~.6 ~ .1 .1 .1 .01 4','playsound minecraft:item.flintandsteel.use block @a[distance=..24] ~ ~ ~ .25 1.6')
    w('can/fire','# 한 번에 한 칸씩 옮겨붙음','execute if entity @s[tag=hr,tag=hb] run return run '+fn('can/clash'),'execute if entity @s[tag=hr,tag=bt_tb] run return run '+fn('can/clash'),'execute if entity @s[tag=hb,tag=bt_tr] run return run '+fn('can/clash'),'execute if entity @s[tag=hr] run '+fn('can/lit_r'),'execute if entity @s[tag=hb] run '+fn('can/lit_b'),'tag @s remove hr','tag @s remove hb')
    w('can/clash','tag @s remove hr','tag @s remove hb',f'scoreboard players set {CORE} bt_cl 1','particle minecraft:large_smoke ~ ~.5 ~ .3 .3 .3 .02 30','particle minecraft:soul_fire_flame ~ ~.6 ~ .2 .3 .2 .03 20','playsound minecraft:block.fire.extinguish block @a[distance=..30] ~ ~ ~ 1 .8')
    # 이미 켜진 두 불이 나중에 나란해진 경우
    w('can/side',*[f'execute if block {n} minecraft:light_blue_candle[lit=true] run return run '+fn('can/clash') for n in N4],*[f'execute if block {n} minecraft:soul_campfire run return run '+fn('can/clash') for n in N4])
    w('can/side_b',*[f'execute if block {n} minecraft:campfire run return run '+fn('can/clash') for n in N4])
    w('can/dark','tag @s remove bt_lit','tag @s remove hr','tag @s remove hb','execute if entity @s[tag=bt_tg] run setblock ~ ~ ~ minecraft:white_candle[candles=4,lit=false]','execute unless entity @s[tag=bt_tg] run setblock ~ ~ ~ minecraft:white_candle[candles=1,lit=false]')
    for s in(1,2,3):
        w(f'can/t{s}',f'execute if block ~ ~ ~ #minecraft:candles run return run '+fn(f'can/off{s}'),C('bt_b','..0',f'return run execute as {near} at @s run '+fn('say/c_none')),'setblock ~ ~ ~ minecraft:white_candle[candles=1,lit=false]','data modify entity @s height set value 0.45f',f'summon minecraft:marker ~ ~ ~ {{Tags:["bt_w","bt_w{s}","bt_put"]}}',f'scoreboard players remove {CORE} bt_b 1','playsound minecraft:block.candle.place block @a[distance=..16] ~ ~ ~ 1 1',C('bt_cl','1',fn(f'can/dark{s}')),f'execute as {near} at @s run '+fn('say/c_left'))
        w(f'can/off{s}',fn('can/take'),fn(f'can/dark{s}'),f'execute as {near} at @s run '+fn('say/c_left'))
        w(f'can/dark{s}',f'execute as {WK(s)} at @s run '+fn('can/dark'),f'scoreboard players set {CORE} bt_cl 0')
        w(f'can/s{s}','execute if score @s bt_cl matches 1 run return 0',f'execute as {WK(s,",tag=!bt_lit")} at @s run '+fn('can/hot'),f'execute as {WK(s,",tag=hr")} at @s run '+fn('can/fire'),f'execute as {WK(s,",tag=hb")} at @s run '+fn('can/fire'),
            *([f'execute as {WK(s,",tag=bt_lit")} at @s if block ~ ~ ~ minecraft:orange_candle run '+fn('can/side'),f'execute as {WK(s,",tag=bt_lit")} at @s if block ~ ~ ~ minecraft:light_blue_candle run '+fn('can/side_b')] if s==3 else []),
            f'execute if score @s bt_cl matches 1 run return run '+fn(f'can/burst{s}'),f'execute unless entity {WK(s,",tag=bt_tg,tag=!bt_lit")} run '+fn(f'can/done{s}'),
            '# 눌림 확인(진행 과제가 놓친 것까지)',f'execute as @e[type=minecraft:interaction,tag=bt_c{s},distance=..110] if data entity @s interaction at @s run '+fn('can/click'))
        w(f'can/burst{s}',f'execute as {WK(s)} at @s run '+fn('can/dark'),tell('c_clash','두 불이 맞닿아 꺼졌습니다','초를 옮기면 다시 불이 붙습니다','red'))
        e=m.ends[s-1]; nxt=[S('bt_b',D[s]['초'])] if s<3 else [S('bt_b',0)]
        w(f'can/done{s}',S('bt_st',s+1),nxt,f'kill @e[type=minecraft:interaction,tag=bt_c{s},distance=..110]',f'fill ~-2 ~0 ~{e+2} ~1 ~4 ~{e+2} minecraft:air',tell(f'c_done{s}','불이 이어졌습니다',('푸른 문이 열렸습니다. 다음 방으로','푸른 문이 열렸습니다. 마지막 방으로','제단으로 가 빛판에 서세요')[s-1],'gold','minecraft:block.end_portal_frame.fill'))
    w('say/c_none','title @s actionbar '+tx('초가 없습니다. 놓은 초를 거둬 다른 곳에 쓰세요','red'))
    w('can/clear','# 이 방에 놓은 초를 모두 거둠',*[IF('bt_st',s,'return run '+fn(f'can/clear{s}')) for s in(1,2,3)])
    for s in(1,2,3): w(f'can/clear{s}',f'execute as {WK(s,",tag=bt_put")} at @s run setblock ~ ~ ~ minecraft:air',f'kill {WK(s,",tag=bt_put")}',f'execute as @e[type=minecraft:interaction,tag=bt_c{s},distance=..110] run data modify entity @s height set value 0.06f',S('bt_b',D[s-1]['초']),fn(f'can/dark{s}'),f'execute as {near} at @s run '+fn('say/c_left'))
if __name__=='__main__': 만들기(sys.argv[1],{1:(.5,-60,.5,.5,-60,9.5,0),2:(100.5,-60,.5,100.5,-60,9.5,0)},8,'@e[type=minecraft:mannequin]',40)
