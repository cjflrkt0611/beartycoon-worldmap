"""사당 개인 던전(칸 나누기) 데이터팩 만들기. 사당 하나에 던전 칸 N개, 들어올 때마다 새로 지음.
만들기(폴더, 입구={번호:(x,y,z)}, 칸=8, 누구='@a' | '@e[type=minecraft:mannequin]')"""
import json, pathlib, shutil
NS='bt_shrine'; DIM=NS+':room'; GAP=256          # 칸 사이 256칸: 옆 던전은 보이지도 들리지도 않음
def sel(who,extra):
    b,a=(who[:-1].split('[',1)+[''])[:2] if '[' in who else (who,''); q=','.join(t for t in(a,extra) if t); return f'{b}[{q}]' if q else b
def 만들기(out,doors,slots=8,who='@a',grace=1200):
    out=pathlib.Path(out); shutil.rmtree(out,ignore_errors=True); F=out/f'data/{NS}/function'
    def w(n,L): p=F/(n+'.mcfunction'); p.parent.mkdir(parents=True,exist_ok=True); p.write_text('\n'.join(L)+'\n',encoding='utf8')
    def j(p,o): p=out/p; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
    j('pack.mcmeta',{'pack':{'description':'BearTycoon 사당: 사람마다 따로 열리는 던전','min_format':[107,1],'max_format':[107,1]}})
    j(f'data/{NS}/dimension_type/room.json',{'ambient_light':.0,'attributes':{'minecraft:gameplay/bed_rule':{'can_set_spawn':'never','can_sleep':'never','explodes':False},'minecraft:gameplay/respawn_anchor_works':False,'minecraft:visual/fog_color':'#0b2a33','minecraft:visual/sky_color':'#000000','minecraft:visual/sky_light_factor':0.0},'coordinate_scale':1.0,'has_ceiling':False,'has_ender_dragon_fight':False,'has_fixed_time':True,'has_skylight':False,'height':128,'infiniburn':'#minecraft:infiniburn_overworld','logical_height':128,'min_y':0,'monster_spawn_block_light_limit':0,'monster_spawn_light_level':0,'skybox':'none'})
    j(f'data/{NS}/dimension/room.json',{'type':f'{NS}:room','generator':{'type':'minecraft:flat','settings':{'biome':'minecraft:the_void','features':False,'lakes':False,'layers':[{'block':'minecraft:air','height':1}],'structure_overrides':[]}}})
    j('data/minecraft/tags/function/load.json',{'values':[NS+':load']}); j('data/minecraft/tags/function/tick.json',{'values':[NS+':tick']})
    A=lambda e: sel(who,e); tick=[]
    w('load',['scoreboard objectives add bt_s dummy','scoreboard objectives add bt_run dummy','scoreboard objectives add bt_room dummy','scoreboard objectives add bt_quit trigger',f'scoreboard players set #grace bt_s {grace}','scoreboard players add #runs bt_s 0',
        *[f'scoreboard players add #st_{s}_{n} bt_s 0' for s in doors for n in range(1,slots+1)],*[f'scoreboard objectives add bt_done{s} dummy' for s in doors]])
    for s,(ex,ey,ez) in doors.items():
        here=f'x={ex},y={ey},z={ez},distance=..3'
        # 입장: 원판에 함께 서 있던 사람들이 한 무리로 같은 던전에 들어감
        w(f's{s}/enter',['# 빈 칸 하나를 골라 이 무리에게 줌','scoreboard players set #pick bt_s 0',*[f'execute if score #pick bt_s matches 0 if score #st_{s}_{n} bt_s matches 0 run scoreboard players set #pick bt_s {n}' for n in range(1,slots+1)],
            f'execute if score #pick bt_s matches 0 run return run execute as {A(here)} run function {NS}:full' ,'scoreboard players add #runs bt_s 1',
            *[f'execute if score #pick bt_s matches {n} run function {NS}:s{s}/r{n}/open' for n in range(1,slots+1)]])
        w(f's{s}/home',['# 사당 입구로 돌아옴(@s)','scoreboard players reset @s bt_run','scoreboard players reset @s bt_room',f'execute in minecraft:overworld run tp @s {ex} {ey} {ez+5} 180 0'])
        w(f's{s}/solve',['# 해결(@s): 한 사람당 한 번 증표, 그리고 입구로',f'execute unless score @s bt_done{s} matches 1.. run function {NS}:s{s}/reward',f'function {NS}:s{s}/home'])
        w(f's{s}/reward',[f'scoreboard players set @s bt_done{s} 1',f'give @s minecraft:echo_shard[minecraft:item_name="사당 {s}의 증표",minecraft:custom_data={{bt_seal:{s}}}] 1'])
        for n in range(1,slots+1):
            X,Y,Z=n*GAP,64,s*GAP; st,run,idle=f'#st_{s}_{n}',f'#run_{s}_{n}',f'#idle_{s}_{n}'; D=f's{s}/r{n}'; ID=s*100+n
            area=f'{X-24} {Z-24} {X+24} {Z+24}'
            w(D+'/open',[f'scoreboard players set {st} bt_s 1',f'scoreboard players operation {run} bt_s = #runs bt_s',f'scoreboard players set {idle} bt_s 0',f'execute as {A(here)} unless score @s bt_room matches 1.. run function {NS}:{D}/join',f'execute in {DIM} run forceload add {area}'])
            w(D+'/join',[f'scoreboard players set @s bt_room {ID}',f'scoreboard players operation @s bt_run = {run} bt_s'])
            # 준비(1): 청크가 열리면 새로 짓고 넘김
            w(D+'/ready',[f'scoreboard players set {st} bt_s 2',f'function {NS}:s{s}/build_{n}',f'execute as {A(f"scores={{bt_room={ID}}}")} if score @s bt_run = {run} bt_s run tp @s {X+.5} {Y} {Z+.5} 0 0'])
            w(f's{s}/build_{n}',[f'kill @e[type=!player,type=!mannequin,x={X-24},y=0,z={Z-24},dx=48,dy=127,dz=48]',f'fill {X-9} {Y-1} {Z-9} {X+9} {Y+7} {Z+9} minecraft:deepslate_tiles hollow',f'setblock {X} {Y-1} {Z} minecraft:sea_lantern'])
            # 진행(2): 안에 있는 사람을 셈. 접속이 끊기면 grace 틱 동안 자리를 지킴
            w(D+'/run',['scoreboard players set #c bt_s 0',f'execute as {A(f"scores={{bt_room={ID}}}")} if score @s bt_run = {run} bt_s run function {NS}:{D}/one',
                f'execute if score #c bt_s matches 1.. run return run scoreboard players set {idle} bt_s 0',f'scoreboard players add {idle} bt_s 1',f'execute if score {idle} bt_s >= #grace bt_s run function {NS}:{D}/free'])
            w(D+'/one',['scoreboard players add #c bt_s 1',f'execute at @s unless dimension {DIM} run return run function {NS}:drop',f'execute at @s if entity @s[y=-64,dy=110] run function {NS}:s{s}/home',f'execute if score @s bt_quit matches 1.. run function {NS}:s{s}/home','scoreboard players set @s bt_quit 0','scoreboard players enable @s bt_quit'])
            w(D+'/free',[f'scoreboard players set {st} bt_s 0',f'execute in {DIM} run forceload remove {area}'])
            tick+=[f'execute if score {st} bt_s matches 1 in {DIM} if loaded {X-24} {Y} {Z-24} if loaded {X+24} {Y} {Z-24} if loaded {X-24} {Y} {Z+24} if loaded {X+24} {Y} {Z+24} run function {NS}:{D}/ready',f'execute if score {st} bt_s matches 2 run function {NS}:{D}/run',
                f'execute as {A(f"scores={{bt_room={ID}}}")} unless score @s bt_run = {run} bt_s run function {NS}:s{s}/home']      # 자리가 이미 넘어간 뒤 돌아온 사람 → 입구
    w('drop',['# 죽거나 다른 곳으로 이동해 던전 밖에 있는 사람: 기록만 지움','scoreboard players reset @s bt_run','scoreboard players reset @s bt_room'])
    w('full',['title @s actionbar {"text":"던전이 모두 차 있습니다. 잠시만 기다려 주세요","color":"yellow"}'])
    w('tick',tick)
if __name__=='__main__': import sys; 만들기(sys.argv[1],{1:(0,-60,0),2:(100,-60,0)},8,'@e[type=minecraft:mannequin]',40)
