r"""16-0 던전새 3호 얼음 굴(새 자리) 함수 만들기. 바탕 팩(던전새/바탕/bt_dungeon)은 고치지 않는다.
python -I -X utf8 만들기3.py               → d3/function/{d3/*.mcfunction, now3.mcfunction}, d3/더할줄.json
python -I -X utf8 만들기3.py 합치기 <대상>  → 바탕 팩을 <대상>으로 복사하고 d3 를 더함(대상은 3 폴더 안만: 시험 서버용)
자리 표식(과녁 3823 75 706)이 없으면 아무것도 안 함. 처음 한 번 #d3_new 가 2 아래(옛 3호가 1 을 남김)이고 청크가 다 불러와지면 d3/first."""
import json, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; F = HERE / 'd3/function'; (F / 'd3').mkdir(parents=True, exist_ok=True)
C = json.load(open(HERE / '던전새3_칸.json', encoding='utf8')); DV = json.load(open(HERE / '던전새3_장치.json', encoding='utf8'))
CELL = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in C['칸']}
def W(n, L): (F / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')
def P(p): return ' '.join(map(str, p))
def put(p): return f'setblock {P(p)} minecraft:{CELL[tuple(p)]}'
# 굴 안: 땅(가장 낮은 곳 Y99, 서는 자리 Y100) 밑 Y54–96 만. 입구 틈 위쪽(Y97–102)은 바깥으로 셈
IN = 'x=3754,y=54,z=693,dx=84,dy=42,dz=76'
FINB = 'x=3819,y=58,z=693,dx=9,dy=7,dz=9'          # 얼음 왕관 방(들어서면 증표)
LOOTB = 'x=3829,y=85,z=705,dx=8,dy=6,dz=6'         # 짐 썰매 방
BOOTB = 'x=3809,y=72,z=742,dx=10,dy=5,dz=8'        # 썰매꾼 방(얇은 얼음)
MK = 'block 3823 75 706 minecraft:target'          # 자리 표식
CH = ' '.join(f'if loaded {cx * 16} 0 {cz * 16}' for cx in range(3754 >> 4, (3838 >> 4) + 1) for cz in range(693 >> 4, (769 >> 4) + 1))
def comp(s):                                            # "minecraft:a":v,... → minecraft:a=v,... (맨 위 단계만)
    out = []; depth = 0; q = False; cur = ''
    for ch in s:
        if ch == '"': q = not q
        if not q: depth += (ch in '[{') - (ch in ']}')
        if ch == ',' and depth == 0 and not q: out.append(cur); cur = ''
        else: cur += ch
    out.append(cur); return ','.join(k.strip('"') + '=' + v for k, v in (o.split('":', 1) for o in out))
def item(it): return it[1] + ('[' + comp(it[3]) + ']' if it[3] else '')
BOX = {c['키']: c for c in C['상자']}
def refill(k, i, iid):
    c = BOX[k]; it = next(t for t in c['Items'] if t[0] == i)
    return f"execute if score #d3_in bt_dg matches 1 unless items block {c['x']} {c['y']} {c['z']} container.* {iid} run item replace block {c['x']} {c['y']} {c['z']} container.{i} with {item(it)} {it[2]}"
TG, IND = DV['과녁'], DV['표시']
W('d3/check', [
    '# 3호 얼음 굴(20틱마다). 자리 표식이 없으면(칸을 아직 안 씀) 아무것도 안 함',
    f'execute unless {MK} run return 0',
    '# #d3_new: 옛 3호(돌무덤 밑) 팩이 정본 점수판에 1 을 남겨 두었으므로 새 굴은 2 = 첫 채우기 끝',
    f'execute unless score #d3_new bt_dg matches 2.. {CH} run function bt_dungeon:d3/first',
    'execute unless score #d3_new bt_dg matches 2.. run return 0',
    'scoreboard players set #d3_in bt_dg 0',
    f'execute if entity @a[{IN},gamemode=!spectator] run scoreboard players set #d3_in bt_dg 1',
    f'tag @a[{IN},gamemode=!spectator] add bt_d3_in',
    'execute if score #d3_in bt_dg matches 1 run scoreboard players set #d3_dirty bt_dg 1',
    'execute if score #d3_in bt_dg matches 1 run scoreboard players set #d3_idle bt_dg 0',
    'execute if score #d3_in bt_dg matches 1 run scoreboard players set #d3_fresh bt_dg 0',
    '# 얼음 왕관 방에 들어서면 증표(한 사람에 한 번)',
    f'execute as @a[{FINB},gamemode=!spectator] unless score @s bt_shard3 matches 1.. run function bt_dungeon:d3/shard',
    '# 굴을 나간 사람: 굴의 장화·활·화살만 사라짐',
    f'execute as @a[tag=bt_d3_in] unless entity @s[{IN}] run function bt_dungeon:d3/leave',
    '# 여러 사람이 있어도 막히지 않게 장화·활·화살을 다시 채움',
    refill('boots', 11, 'minecraft:leather_boots'), refill('bow', 11, 'minecraft:bow'), refill('bow', 15, 'minecraft:arrow'),
    '# 짐 썰매 방에 얼음 벽이 닫힌 채 사람이 있으면(관리자가 되돌린 때 등) 벽을 엶 → 갇히지 않음',
    f'execute if score #d3_loot bt_dg matches 0 if entity @a[{LOOTB},gamemode=!spectator] run function bt_dungeon:d3/open_loot',
    '# 눈보라 복도: 눈송이',
    'execute if entity @a[x=3755,y=82,z=696,dx=20,dy=10,dz=16] run particle minecraft:snowflake 3766 87.5 705 2.5 1.2 2.5 0.03 60 normal',
    '# 안에 사람이 있으면 4틱마다 과녁·얇은 얼음을 봄',
    'execute if score #d3_in bt_dg matches 1 run function bt_dungeon:d3/fast',
    'execute if score #d3_in bt_dg matches 1 run schedule function bt_dungeon:d3/fast 4t append',
    'execute if score #d3_in bt_dg matches 1 run schedule function bt_dungeon:d3/fast 8t append',
    'execute if score #d3_in bt_dg matches 1 run schedule function bt_dungeon:d3/fast 12t append',
    'execute if score #d3_in bt_dg matches 1 run schedule function bt_dungeon:d3/fast 16t append',
    '# 비면 1초씩 셈 → #reset_sec 지나고 청크가 다 있으면 되돌림',
    'execute if score #d3_in bt_dg matches 0 if score #d3_dirty bt_dg matches 1 run scoreboard players add #d3_idle bt_dg 1',
    f'execute if score #d3_dirty bt_dg matches 1 if score #d3_idle bt_dg >= #reset_sec bt_dg {CH} run function bt_dungeon:d3/reset',
    '# 되돌린 뒤 늦게 불러와진 떨어진 물건·박힌 화살을 사람이 들어올 때까지 치움',
    f'execute if score #d3_fresh bt_dg matches 1 if loaded 3800 70 730 run kill @e[type=item,{IN}]',
    f'execute if score #d3_fresh bt_dg matches 1 if loaded 3826 75 712 run kill @e[type=arrow,{IN}]'])
F_ = ['# 4틱마다(안에 사람이 있을 때): 과녁 맞음 → 표시 얼음이 황토빛 개구리불로, 셋 다면 얼음 벽이 무너짐']
for i, (t, d) in enumerate(zip(TG, IND), 1):
    F_.append(f'execute unless score #d3_t{i} bt_dg matches 1 unless block {P(t)} minecraft:target[power=0] run function bt_dungeon:d3/hit{i}')
    W(f'd3/hit{i}', [f'# 과녁 {i} 맞음', f'scoreboard players set #d3_t{i} bt_dg 1', f'setblock {P(d)} minecraft:ochre_froglight',
                     f'playsound minecraft:block.amethyst_block.chime block @a {P(d)} 1 {0.8 + 0.2 * i:.1f}', f'particle minecraft:end_rod {d[0] + .5} {d[1] + .5} {d[2] + 1.2} .2 .2 .2 .02 12 normal',
                     'execute if score #d3_t1 bt_dg matches 1 if score #d3_t2 bt_dg matches 1 if score #d3_t3 bt_dg matches 1 if score #d3_loot bt_dg matches 0 run function bt_dungeon:d3/open_loot'])
TH = DV['얇은얼음']
F_.append(f'execute if score #d3_ice bt_dg matches 0 as @a[{BOOTB},gamemode=!spectator] at @s if block ~ ~-0.2 ~ minecraft:ice run function bt_dungeon:d3/crack')
W('d3/fast', F_)
W('d3/crack', ['# 얇은 얼음이 깨짐 → 아래 호수의 가루눈으로 떨어짐(다치지 않음)', 'scoreboard players set #d3_ice bt_dg 1']
  + [f'setblock {P(p)} minecraft:cave_air' for p in TH]
  + [f'playsound minecraft:block.glass.break block @a {P(TH[0])} 1 0.8', f'particle minecraft:block{{block_state:"minecraft:ice"}} {TH[0][0] + 1} {TH[0][1] + .9} {TH[0][2] + 1} .6 .1 .6 0 40 normal',
     'tellraw @a[x=3800,y=56,z=735,dx=25,dy=24,dz=20] {"text":"발밑의 얇은 얼음이 깨졌다!","color":"aqua"}'])
WALL, PLUG = DV['얼음벽'], DV['마개']; LADW = CELL[(3832, 83, 717)]
W('d3/open_loot', ['# 과녁 셋 → 전망대 동쪽 얼음 벽이 무너지고 과녁 굴 위 틈의 얼음 마개가 사다리로', 'scoreboard players set #d3_loot bt_dg 1', 'scoreboard players set #d3_dirty bt_dg 1']
  + [f'setblock {P(p)} minecraft:cave_air' for p in WALL] + [f'setblock {P(p)} minecraft:{LADW}' for p in PLUG]
  + ['playsound minecraft:block.glass.break block @a 3814 87 716 1.5 0.6', 'playsound minecraft:block.glass.break block @a 3832 84 717 1.5 0.7',
     'particle minecraft:block{block_state:"minecraft:packed_ice"} 3815 87.5 716.5 .8 1 1 0 80 normal',
     'tellraw @a[x=3780,y=60,z=695,dx=60,dy=40,dz=40] {"text":"어딘가에서 얼음 벽이 무너지는 소리가 났다","color":"aqua"}'])
W('d3/leave', ['# 굴을 나감: 굴의 물건(custom_data bt_d3)만 지움. 신고 있던 장화도 포함', 'tag @s remove bt_d3_in',
               'execute store result score #d3_c bt_dg run clear @s *[minecraft:custom_data~{bt_d3:1b}]',
               'execute if score #d3_c bt_dg matches 1.. run tellraw @s {"text":"굴에서 가져온 장화·활·화살이 눈처럼 녹아 사라졌다","color":"aqua"}'])
W('d3/shard', [
    '# 3호 증표: 한 사람에 한 번(점수 bt_shard3 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="얼음 굴의 증표",minecraft:lore=["셋째 증표 · 툰드라","일곱 증표를 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:3b,bt_dungeon:"얼음 굴"}] 1',
    'scoreboard players set @s bt_shard3 1', 'title @s times 10 60 20',
    'title @s title {"text":"얼음 굴의 증표","color":"light_purple","bold":true}', 'title @s subtitle {"text":"셋째 증표를 얻었다","color":"gray"}',
    'tellraw @s [{"text":"얼어붙은 폭포 밑 얼음 왕관 방에서 증표를 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
LEVB, TRAP, LEVD, DOOR = DV['철판레버'], DV['철판'], DV['철문레버'], DV['철문']
R = ['# 3호 되돌림(첫 채우기도 이것). 자리 표식이 없으면 아무것도 안 함', f'execute unless {MK} run return run tellraw @a[tag=bt_dg_log] {{"text":"[bt_dungeon] 3호 칸이 아직 없음","color":"gray"}}',
     '# 지름길 둘: 레버를 끄고 철판·철문을 닫음']
R += [put(LEVB), put(TRAP), put(LEVD), put(DOOR), put((DOOR[0], DOOR[1] + 1, DOOR[2]))]
R += ['# 과녁·표시 얼음, 얼음 벽, 마개, 얇은 얼음'] + [f'setblock {P(t)} minecraft:target[power=0]' for t in TG] + [put(d) for d in IND]
R += [put(p) for p in WALL] + [put(p) for p in PLUG] + [put(p) for p in TH] + [put(DV['모닥불'])]
R.append('# 상자·통 다시 채움')
for c in C['상자']:
    its = ','.join(f'{{Slot:{i}b,id:"{iid}",count:{n}' + (f',components:{{{cp}}}' if cp else '') + '}' for i, iid, n, cp in c['Items'])
    lt = f',LootTable:"{c["보물표"]}"' if c.get('보물표') else ''
    R += [f"setblock {c['x']} {c['y']} {c['z']} minecraft:air", f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{Items:[{its}]{lt}}}"]
R.append('# 표지')
for s in C['표지']:
    R += [f"setblock {s['x']} {s['y']} {s['z']} minecraft:air", f"setblock {s['x']} {s['y']} {s['z']} minecraft:{s['상태']}{{front_text:{{messages:[" + ','.join(json.dumps(t, ensure_ascii=False) for t in s['글']) + ']},is_waxed:1b}']
R += ['# 떨어진 물건·박힌 화살 치움', f'kill @e[type=item,{IN}]', f'kill @e[type=arrow,{IN}]']
R += [f'scoreboard players set #d3_{k} bt_dg 0' for k in ('t1', 't2', 't3', 'loot', 'ice', 'dirty', 'idle')]
R += ['scoreboard players set #d3_fresh bt_dg 1', 'scoreboard players add #d3_count bt_dg 1', 'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 3호 얼음 굴을 처음 상태로 되돌림","color":"gray"}']
W('d3/reset', R)
W('d3/first', ['# 첫 채우기: 옛 자리(x4507–4549 Y83–121 z896–937)의 떨어진 물건·화살을 치우고(불러와져 있으면) 처음 상태로',
               'execute if loaded 4528 100 916 run kill @e[type=item,x=4507,y=83,z=896,dx=42,dy=38,dz=41]',
               'execute if loaded 4528 100 916 run kill @e[type=arrow,x=4507,y=83,z=896,dx=42,dy=38,dz=41]',
               'function bt_dungeon:d3/reset', 'scoreboard players set #d3_new bt_dg 2',
               'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 3호 얼음 굴 첫 채우기","color":"gray"}'])
W('now3', ['# 관리자: 3호를 바로 되돌림(안에 사람이 있어도 함. 짐 썰매 방에 사람이 있으면 다음 초에 벽이 다시 열림)', 'function bt_dungeon:d3/reset'])
ADD = dict(load=['scoreboard objectives add bt_shard3 dummy'] + [f'scoreboard players add #d3_{k} bt_dg 0' for k in ('new', 'in', 'dirty', 'idle', 'fresh', 'count', 't1', 't2', 't3', 'loot', 'ice', 'c')],
           off=['schedule clear bt_dungeon:d3/fast'],
           loop=['function bt_dungeon:d3/check'])
json.dump(ADD, open(HERE / 'd3/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('되돌림 줄', len(R), '청크', CH.count('if loaded'))
if len(sys.argv) > 2 and sys.argv[1] == '합치기':
    T = Path(sys.argv[2]).resolve(); assert HERE in T.parents, '3 폴더 안에만 합침'
    shutil.copytree(HERE.parent / '바탕/bt_dungeon', T, dirs_exist_ok=True); TF = T / 'data/bt_dungeon/function'
    shutil.copytree(F, TF, dirs_exist_ok=True)
    for n, L in ADD.items():
        t = (TF / f'{n}.mcfunction').read_text(encoding='utf8'); assert 'd3' not in t
        (TF / f'{n}.mcfunction').write_text(t.rstrip('\n') + '\n' + '\n'.join(L) + '\n', encoding='utf8')
    print('합침', T)
