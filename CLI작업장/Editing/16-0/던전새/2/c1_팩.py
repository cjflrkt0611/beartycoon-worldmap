"""2호 데이터팩 함수 만들기: 설계.json → d2/function/d2/*.mcfunction, d2/function/now2.mcfunction, d2/더할줄.json
그리고 시험용 합친 팩 시험팩/bt_dungeon(바탕 + d2). python -I -X utf8 c1_팩.py [초]  (초를 주면 시험팩의 기다림 기본값만 그 값)"""
import sys, json, shutil; from pathlib import Path
HERE = Path(__file__).resolve().parent; BASE = HERE.parent/'바탕/bt_dungeon'
D = json.load(open(HERE/'설계.json', encoding='utf8'))
OUT = HERE/'d2/function'; (OUT/'d2').mkdir(parents=True, exist_ok=True)
F = {}
def f(name, lines): F[name] = '\n'.join(lines)+'\n'
NS = 'bt_dungeon'
BOX = 'x=4400,y=30,z=3623,dx=76,dy=36,dz=77'
FINBOX = 'x=4426,y=36,z=3626,dx=16,dy=5,dz=12'
ANTE = 'x=4462,y=48,z=3625,dx=6,dy=3,dz=3'
LOADED = ' '.join(f'if loaded {cx*16} 0 {cz*16}' for cx in range(4400//16, 4475//16+1) for cz in range(3624//16, 3705//16+1))
MARK = '{} {} {}'.format(*D['MARK']); MARKB = 'minecraft:waxed_oxidized_chiseled_copper'
def door(k, open_):
    x, y, z, fc = D['DOORS'][k]; o = 'true' if open_ else 'false'
    return [f'setblock {x} {y+1} {z} minecraft:iron_door[facing={fc},half=upper,hinge=left,open={o},powered=false]',
            f'setblock {x} {y} {z} minecraft:iron_door[facing={fc},half=lower,hinge=left,open={o},powered=false]',
            f'playsound minecraft:block.iron_door.{"open" if open_ else "close"} block @a[x={x},y={y},z={z},distance=..24] {x} {y} {z} 1 1']
def arms(k, on):
    out = []
    for x, y, z, s in D['ARMCELLS'][k]: out.append(f'setblock {x} {y} {z} {s if on else "minecraft:air"}')
    return out
def it(id_, name, extra='', cnt=1):
    comp = f'"minecraft:item_name":"{name}"' + (','+extra if extra else '')
    return f'id:"minecraft:{id_}",count:{cnt},components:{{{comp}}}'
POTI = {i+1: (p, sh, iid, nm) for i, (p, sh, iid, nm) in enumerate(D['POTS'])}
def potitem(i, cnt=1):
    p, sh, iid, nm = POTI[i]
    return it(iid, nm, f'"minecraft:max_stack_size":2,"minecraft:custom_data":{{bt_d2_pot:{i}b}},"minecraft:lore":["저울 항아리에 넣는다"]', cnt)
def chest(k, items):
    x, y, z, fc = D['CHESTS'][k]
    inner = ','.join(f'{{Slot:{i}b,{s}}}' for i, s in enumerate(items)) if isinstance(items, list) else None
    nbt = f'{{Items:[{inner}]}}' if inner is not None else f'{{LootTable:"{items}"}}'
    return [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:chest[facing={fc},type=single,waterlogged=false]{nbt}']

# ---------- check (20틱마다, 바탕 loop 끝에서) ----------
f('d2/check', [
    '# 2호 기계 무덤(새 개념): 칸이 아직 없으면(표식 블록 없음) 아무것도 안 함',
    f'execute if loaded {MARK} unless block {MARK} {MARKB} run return 0',
    f'execute if score #d2_new bt_dg matches ..1 {LOADED} run function {NS}:d2/first',
    f'execute store success score #d2_in bt_dg if entity @a[{BOX},gamemode=!spectator]',
    'execute if score #d2_in bt_dg matches 1 run scoreboard players set #d2_dirty bt_dg 1',
    'execute if score #d2_in bt_dg matches 1 run scoreboard players set #d2_idle bt_dg 0',
    'execute if score #d2_in bt_dg matches 1 run scoreboard players set #d2_fresh bt_dg 0',
    f'execute if score #d2_in bt_dg matches 1 run schedule function {NS}:d2/fast 4t replace',
    f'execute if score #d2_in bt_dg matches 1 as @a[{FINBOX},gamemode=!spectator] unless score @s bt_shard2 matches 1.. run function {NS}:d2/shard',
    'execute if score #d2_in bt_dg matches 0 if score #d2_dirty bt_dg matches 1 run scoreboard players add #d2_idle bt_dg 1',
    f'execute if score #d2_dirty bt_dg matches 1 if score #d2_idle bt_dg >= #reset_sec bt_dg {LOADED} if block {MARK} {MARKB} run function {NS}:d2/reset',
    f'execute if score #d2_fresh bt_dg matches 1 if loaded {MARK} run kill @e[type=item,{BOX}]',
])
# ---------- fast (4틱마다, 안에 사람이 있을 때만) ----------
L = [f'execute if score #d2_in bt_dg matches 1 run schedule function {NS}:d2/fast 4t replace',
     '# 회전 다리 단추 여덟(가운데 기둥 넷, 턱 넷): 누른 순간 한 번 돈다',
     'scoreboard players set #d2_bn bt_dg 0']
for x, y, z, _ in D['BTN_BR']: L.append(f'execute if block {x} {y} {z} minecraft:stone_button[powered=true] run scoreboard players set #d2_bn bt_dg 1')
L += [f'execute if score #d2_bn bt_dg matches 1 if score #d2_bp bt_dg matches 0 if score #d2_busy bt_dg matches 0 run function {NS}:d2/br_turn',
      'scoreboard players operation #d2_bp bt_dg = #d2_bn bt_dg',
      '# 저울방: 항아리 넷이 모두 2개(맞는 물건을 하나씩 더 넣음)면 바닥이 열린다']
L.append('execute if score #d2_scale bt_dg matches 0 ' + ' '.join('if block {} {} {} minecraft:decorated_pot{{item:{{count:2}}}}'.format(*POTI[i][0]) for i in POTI) + f' run function {NS}:d2/scale_open')
J = '{} {} {}'.format(*D['JUKE'])
L += ['# 모래시계 방: 소리통에 원반', f'execute if score #d2_sand bt_dg matches 0 if block {J} minecraft:jukebox[has_record=true] run function {NS}:d2/sand_open',
      '# 피스톤 복도: 단추 → 끝 문 열림, 틀린 판 → 닫힘']
for k in ('start', 'north'):
    x, y, z, _ = D['BTN'][k]; L.append(f'execute if score #d2_pp bt_dg matches 0 if block {x} {y} {z} minecraft:stone_button[powered=true] run function {NS}:d2/pp_open')
RIGHT = {tuple(r) for r in D['RIGHT']}
WRONG = [(x, z) for x, z in D['GRID'] if (x-4463, 3639-z) not in RIGHT]
for x, z in WRONG: L.append(f'execute if score #d2_pp bt_dg matches 1 if block {x} 48 {z} minecraft:stone_pressure_plate[powered=true] run function {NS}:d2/pp_wrong')
L += ['# 관리인 열쇠: 앞방에 열쇠를 지닌 사람',
      f'execute if score #d2_key bt_dg matches 0 as @a[{ANTE},gamemode=!spectator] if items entity @s container.* *[minecraft:custom_data~{{bt_d2_key:1b}}] run function {NS}:d2/key_open',
      f'execute if score #d2_key bt_dg matches 0 as @a[{ANTE},gamemode=!spectator] if items entity @s weapon.offhand *[minecraft:custom_data~{{bt_d2_key:1b}}] run function {NS}:d2/key_open']
lx, ly, lz = D['LEVER']
L.append(f'execute if score #d2_lift bt_dg matches 0 if block {lx} {ly} {lz} minecraft:lever[powered=true] run function {NS}:d2/lift_open')
for k, fn in (('se', 'se_open'), ('fin', 'fin_open')):
    x, y, z, _ = D['BTN'][k]; L.append(f'execute if score #d2_{k} bt_dg matches 0 if block {x} {y} {z} minecraft:stone_button[powered=true] run function {NS}:d2/{fn}')
f('d2/fast', L)
# ---------- 회전 다리 ----------
f('d2/br_turn', ['# 다리를 걷고 15틱 뒤 다른 방향으로 놓음(위에 선 사람은 물로 떨어짐)',
                 'scoreboard players set #d2_busy bt_dg 1'] + arms('N', False) + arms('S', False) + arms('E', False) + [
                 'execute if score #d2_br bt_dg matches 0 run scoreboard players set #d2_brn bt_dg 1',
                 'execute if score #d2_br bt_dg matches 1 run scoreboard players set #d2_brn bt_dg 0',
                 'scoreboard players operation #d2_br bt_dg = #d2_brn bt_dg',
                 'playsound minecraft:block.piston.contract block @a[x=4438,y=50,z=3660,distance=..40] 4438 50 3660 2 0.5',
                 'playsound minecraft:block.grindstone.use block @a[x=4438,y=50,z=3660,distance=..40] 4438 50 3660 2 0.6',
                 'particle minecraft:dust_plume 4438 48 3660 4 0.3 4 0.02 60',
                 f'schedule function {NS}:d2/br_put 15t replace'])
f('d2/br_put', [f'execute if score #d2_br bt_dg matches 0 run function {NS}:d2/br_ns', f'execute if score #d2_br bt_dg matches 1 run function {NS}:d2/br_ew',
                'scoreboard players set #d2_busy bt_dg 0',
                'playsound minecraft:block.piston.extend block @a[x=4438,y=50,z=3660,distance=..40] 4438 50 3660 2 0.6',
                'tellraw @a[x=4427,y=44,z=3649,dx=22,dy=19,dz=22] [{"text":"회전 다리가 ","color":"gold"},{"score":{"name":"#d2_br","objective":"bt_dg"},"color":"gray"},{"text":" (0 = 남북, 1 = 동서)","color":"gray"}]'])
f('d2/br_ns', arms('E', False) + arms('N', True) + arms('S', True))
f('d2/br_ew', arms('N', False) + arms('S', False) + arms('E', True))
# ---------- 장치 열기 ----------
sx1, sx2, sz1, sz2 = D['SCALE']
f('d2/scale_open', ['scoreboard players set #d2_scale bt_dg 1', f'fill {sx1} 53 {sz1} {sx2} 57 {sz2} minecraft:air',
                    f'playsound minecraft:block.copper_door.open block @a[x=4468,y=58,z=3681,distance=..24] 4471 57 3681 1 0.5',
                    f'particle minecraft:dust_plume 4471 57.5 3681 1 0.2 1 0.02 40',
                    'tellraw @a[x=4462,y=56,z=3676,dx=12,dy=6,dz=10] {"text":"저울이 기울어 바닥이 열렸다!","color":"gold"}'])
px1, px2, pz1, pz2 = D['PLUG']
f('d2/sand_open', ['scoreboard players set #d2_sand bt_dg 1', f'fill {px1} 46 {pz1} {px2} 47 {pz2} minecraft:air',
                   f'particle minecraft:falling_dust{{block_state:{{Name:"minecraft:sand"}}}} 4408 46 3680 1 3 1 0 120',
                   'playsound minecraft:block.sand.break block @a[x=4408,y=48,z=3680,distance=..24] 4408 47 3680 2 0.6',
                   'tellraw @a[x=4402,y=48,z=3674,dx=12,dy=5,dz=12] {"text":"모래시계의 모래가 아래로 흘러내렸다","color":"gold"}'])
f('d2/pp_open', ['scoreboard players set #d2_pp bt_dg 1'] + door('plate', True))
f('d2/pp_wrong', ['scoreboard players set #d2_pp bt_dg 0'] + door('plate', False) + [
                  'playsound minecraft:block.piston.extend block @a[x=4465,y=49,z=3634,distance=..20] 4465 49 3635 1 0.6',
                  'tellraw @a[x=4462,y=48,z=3630,dx=6,dy=4,dz=12] {"text":"틀린 판! 끝 문이 닫혔다. 단추부터 다시","color":"red"}'])
f('d2/key_open', ['scoreboard players set #d2_key bt_dg 1'] + door('key', True) + ['tellraw @a[x=4462,y=48,z=3625,dx=6,dy=3,dz=3] {"text":"관리인 열쇠로 서쪽 문이 열렸다","color":"gold"}'])
tx, ty, tz = D['TRAP']
f('d2/lift_open', ['scoreboard players set #d2_lift bt_dg 1', f'setblock {tx} {ty} {tz} minecraft:iron_trapdoor[facing=west,half=top,open=true,powered=false,waterlogged=false]',
                   f'playsound minecraft:block.piston.extend block @a[x={tx},y=42,z={tz},distance=..24] {tx} 42 {tz} 1 0.6',
                   f'playsound minecraft:block.iron_trapdoor.open block @a[x={tx},y={ty},z={tz},distance=..24] {tx} {ty} {tz} 1 1'])
f('d2/se_open', ['scoreboard players set #d2_se bt_dg 1'] + door('se', True))
f('d2/fin_open', ['scoreboard players set #d2_fin bt_dg 1'] + door('fin', True))
# ---------- 증표 ----------
f('d2/shard', ['# 2호 증표: 한 사람에 한 번(점수 bt_shard2)',
    'give @s minecraft:echo_shard[minecraft:item_name="기계 무덤의 증표",minecraft:lore=["둘째 증표 · 사막","일곱 증표를 지하 왕묘의 제단에"],minecraft:rarity="epic",minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:2b,bt_dungeon:"기계 무덤"}] 1',
    'scoreboard players set @s bt_shard2 1', 'title @s times 10 60 20',
    'title @s title {"text":"기계 무덤의 증표","color":"light_purple","bold":true}',
    'title @s subtitle {"text":"둘째 증표를 얻었다","color":"gray"}',
    'tellraw @s [{"text":"기계 무덤의 증표를 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 나가는 길: 북서 구석 사다리)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
# ---------- 되돌림 ----------
R = ['# 2호 되돌림: 다리 동서(처음), 저울 바닥·모래시계 막음, 승강기·문 닫음, 상자(원반 상자 포함)·항아리·소리통·표지 다시, 떨어진 물건 치움',
     f'schedule clear {NS}:d2/br_put', f'kill @e[type=falling_block,{BOX}]']
R += arms('N', False) + arms('S', False) + arms('E', True)
R += ['scoreboard players set #d2_br bt_dg 1', 'scoreboard players set #d2_busy bt_dg 0', 'scoreboard players set #d2_bp bt_dg 0']
R += [f'fill {sx1} 53 {sz1} {sx2} 56 {sz2} minecraft:smooth_sandstone', f'fill {sx1} 57 {sz1} {sx2} 57 {sz2} minecraft:waxed_weathered_cut_copper']
R += [f'fill {px1} 46 {pz1} {px2} 46 {pz2} minecraft:cut_sandstone', f'fill {px1} 47 {pz1} {px2} 47 {pz2} minecraft:sand']
R += [f'setblock {lx} {ly} {lz} minecraft:air', f'setblock {lx} {ly} {lz} minecraft:lever[face=wall,facing=north,powered=false]',
      f'setblock {tx} {ty} {tz} minecraft:iron_trapdoor[facing=west,half=top,open=false,powered=false,waterlogged=false]']
for k in D['DOORS']: R += door(k, False)[:2]
for i in POTI:
    (x, y, z), sh, iid, nm = POTI[i]
    R += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:decorated_pot[cracked=false,facing=south,waterlogged=false]{{sherds:["minecraft:{sh}_pottery_sherd","minecraft:{sh}_pottery_sherd","minecraft:{sh}_pottery_sherd","minecraft:{sh}_pottery_sherd"],item:{{{potitem(i)}}}}}']
R += [f'setblock {J} minecraft:air', f'setblock {J} minecraft:jukebox[has_record=false]']
# 솔질 없음: 원반은 모래 더미 사이 상자(disc)에
R += chest('items', [potitem(1), potitem(2), potitem(3), potitem(4), it('copper_ingot', '녹슨 톱니', '"minecraft:max_stack_size":2'), it('glass_bottle', '빈 기름병', '"minecraft:max_stack_size":2'), 'id:"minecraft:bread",count:2'])
R += chest('vent', 'minecraft:chests/simple_dungeon')
R += chest('brush', [it('copper_ingot', '녹슨 톱니', '"minecraft:max_stack_size":2'), 'id:"minecraft:gold_nugget",count:5', 'id:"minecraft:bread",count:4'])
R += chest('disc', [it('music_disc_relic', '기계 무덤의 노래', '"minecraft:lore":["서쪽 소리통에 넣는다"]'), 'id:"minecraft:bread",count:1'])
R += chest('key', [it('tripwire_hook', '관리인 열쇠', '"minecraft:max_stack_size":1,"minecraft:custom_data":{bt_d2_key:1b},"minecraft:lore":["피스톤 복도 끝 서쪽 문"],"minecraft:enchantment_glint_override":true'), 'id:"minecraft:bread",count:2'])
R += chest('fin', ['id:"minecraft:gold_ingot",count:6', 'id:"minecraft:bread",count:6', 'id:"minecraft:cooked_mutton",count:3'])
R += chest('finloot', 'minecraft:chests/simple_dungeon')
for x, y, z, fc, t in D['SIGNS']:
    msg = ','.join(json.dumps(s, ensure_ascii=False) for s in t)
    R += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:acacia_wall_sign[facing={fc},waterlogged=false]{{front_text:{{messages:[{msg}]}},is_waxed:1b}}']
R += [f'kill @e[type=item,{BOX}]']
for k in ('scale', 'sand', 'pp', 'key', 'lift', 'se', 'fin', 'dirty', 'idle'): R.append(f'scoreboard players set #d2_{k} bt_dg 0')
R += ['scoreboard players set #d2_fresh bt_dg 1', 'scoreboard players add #d2_count bt_dg 1',
      'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 2호 기계 무덤을 처음 상태로 되돌림","color":"gray"}']
f('d2/reset', R)
f('d2/first', ['# 2호 첫 채우기(새 칸을 쓴 뒤 청크가 처음 불러와지면 한 번). #d2_new: 0 없음, 1 옛 2호가 쓴 값, 2 새 2호 채움 끝. 옛 2호의 떨어진 물건·떨어지는 모래도 치움', 'scoreboard players set #d2_new bt_dg 2', f'function {NS}:d2/reset'])
f('now2', ['# 관리자: 2호를 바로 되돌림(청크가 불러와져 있어야 함, 안에 사람이 있어도 함)', f'function {NS}:d2/reset'])
for k, v in F.items():
    p = OUT/(k+'.mcfunction'); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(v, encoding='utf8')
ADD = {'load': ['scoreboard objectives add bt_shard2 dummy'] + [f'scoreboard players add #d2_{k} bt_dg 0' for k in ('new', 'dirty', 'idle', 'count', 'br', 'busy', 'bp', 'scale', 'sand', 'pp', 'key', 'lift', 'se', 'fin', 'in', 'fresh')],
       'off': [f'schedule clear {NS}:d2/fast', f'schedule clear {NS}:d2/br_put'],
       'loop': [f'function {NS}:d2/check']}
json.dump(ADD, open(HERE/'d2/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 시험 팩
T = HERE/'시험팩/bt_dungeon'
shutil.copytree(BASE, T, dirs_exist_ok=True)
TF = T/'data/bt_dungeon/function'
shutil.copytree(OUT, TF, dirs_exist_ok=True)
for k, lines in ADD.items():
    p = TF/f'{k}.mcfunction'; p.write_text(p.read_text(encoding='utf8').rstrip('\n')+'\n'+'\n'.join(lines)+'\n', encoding='utf8')
if len(sys.argv) > 1:
    p = TF/'load.mcfunction'; p.write_text(p.read_text(encoding='utf8').replace('players set #reset_sec bt_dg 300', f'players set #reset_sec bt_dg {sys.argv[1]}'), encoding='utf8')
print('함수', len(F), '틀린 판', len(WRONG), 'reset 줄', len(R))
