r"""16-0 던전3 되돌림 함수 만들기. 공용 던전반복/bt_dungeon·만들기.py 는 고치지 않는다.
python -I -X utf8 만들기3.py            → d3/function/{d3/*.mcfunction, now3.mcfunction}, d3/더할줄.json(load·loop·off 에 더할 줄)
python -I -X utf8 만들기3.py 합치기 <대상>  → 공용 bt_dungeon 을 <대상> 으로 복사하고 d3 를 더함(대상은 던전3 폴더 안만: 시험 서버용)
켬 표시 #d3_built 가 1 일 때만 돈다. 칸을 쓰기 전에는 now3 을 눌러도 땅을 건드리지 않는다."""
import json, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; F = HERE / 'd3/function'; (F / 'd3').mkdir(parents=True, exist_ok=True)
C = json.load(open(HERE / '던전3_칸.json', encoding='utf8')); DV = json.load(open(HERE / '던전3_장치.json', encoding='utf8'))
CELL = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in C['칸']}
def W(n, L): (F / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')
def P(p): return ' '.join(map(str, p))
# 굴 안 범위 둘(땅 위를 걷는 사람이 안에 있는 것으로 세이지 않게: 상자 위 땅은 Y107 이상) / 묘실
V1 = 'x=4507,y=82,z=896,dx=42,dy=22,dz=31'      # Y82–104, z896–927: 1·2층과 입구 계단 2
V2 = 'x=4529,y=104,z=921,dx=4,dy=15,dz=14'      # 계단참·입구 계단 1(z921–935)
LAST = 'x=4528,y=86,z=917,dx=10,dy=5,dz=10'
CH = ' '.join(f'if loaded {cx * 16} 0 {cz * 16}' for cx in range(4507 >> 4, (4549 >> 4) + 1) for cz in range(896 >> 4, (937 >> 4) + 1))
def item(it): return f'{it[1]}' + ('[' + comp(it[3]) + ']' if it[3] else '')
def comp(s):                                            # "minecraft:a":v → minecraft:a=v (맨 위 단계만)
    out = []; depth = 0; q = False; cur = ''
    for ch in s:
        if ch == '"': q = not q
        if not q: depth += (ch in '[{') - (ch in ']}')
        if ch == ',' and depth == 0 and not q: out.append(cur); cur = ''
        else: cur += ch
    out.append(cur); res = []
    for o in out:
        k, v = o.split('":', 1); res.append(k.strip('"') + '=' + v)
    return ','.join(res)
BOX = {c['키']: c for c in C['상자']}
def slot(c, i): it = next(t for t in c['Items'] if t[0] == i); return f"item replace block {c['x']} {c['y']} {c['z']} container.{i} with {item(it)} {it[2]}"
def refill(c, i, iid): return f"execute if score #d3_in bt_dg matches 1 unless items block {c['x']} {c['y']} {c['z']} container.* {iid} run {slot(c, i)}"
LEV, TRAP = DV['레버'], DV['다락문']
W('d3/check', [
    '# 3호: 안에 사람 → 손댄 표시·시간 0 / 비면 시간 +1초 / 다 지나고 청크가 불러와져 있으면 되돌림 (20틱마다)',
    'scoreboard players set #d3_in bt_dg 0',
    f'execute if entity @a[{V1},gamemode=!spectator] run scoreboard players set #d3_in bt_dg 1',
    f'execute if entity @a[{V2},gamemode=!spectator] run scoreboard players set #d3_in bt_dg 1',
    f'tag @a[{V1},gamemode=!spectator] add bt_d3_in', f'tag @a[{V2},gamemode=!spectator] add bt_d3_in',
    'execute if score #d3_in bt_dg matches 1 run scoreboard players set #d3_dirty bt_dg 1',
    'execute if score #d3_in bt_dg matches 1 run scoreboard players set #d3_idle bt_dg 0',
    'execute if score #d3_in bt_dg matches 1 run scoreboard players set #d3_fresh bt_dg 0',
    f'execute if score #d3_in bt_dg matches 1 as @a[{LAST},gamemode=!spectator] unless score @s bt_shard3 matches 1.. run function bt_dungeon:d3/shard',
    '# 굴을 나간 사람: 굴의 장화·활·화살만 사라짐(다른 물건은 그대로)',
    f'execute as @a[tag=bt_d3_in] unless entity @s[{V1}] unless entity @s[{V2}] run function bt_dungeon:d3/leave',
    '# 안에 여러 사람이 있어도 막히지 않게: 상자에 장화·활·화살이 떨어지면 바로 다시 채움',
    refill(BOX['boots'], 11, 'minecraft:leather_boots'), refill(BOX['bow'], 11, 'minecraft:bow'), refill(BOX['bow'], 15, 'minecraft:arrow'),
    '# 지름길 다락문: 레버를 당긴 뒤 10초면 저절로 닫힘(들머리에서 내려가는 샛길이 되지 않게)',
    f'execute if block {P(LEV)} minecraft:lever[powered=true] run scoreboard players add #d3_trap bt_dg 1',
    'execute if score #d3_trap bt_dg matches 10.. run function bt_dungeon:d3/trap_close',
    'execute if score #d3_in bt_dg matches 0 if score #d3_dirty bt_dg matches 1 run scoreboard players add #d3_idle bt_dg 1',
    f'execute if score #d3_dirty bt_dg matches 1 if score #d3_idle bt_dg >= #reset_sec bt_dg {CH} run function bt_dungeon:d3/reset',
    '# 되돌린 뒤 늦게 불러와진 떨어진 물건·박힌 화살을 사람이 들어올 때까지 치움',
    f'execute if score #d3_fresh bt_dg matches 1 if loaded 4529 95 912 run kill @e[type=item,{V1}]', f'execute if score #d3_fresh bt_dg matches 1 if loaded 4529 95 912 run kill @e[type=arrow,{V1}]'])
W('d3/leave', ['# 굴을 나감: 굴의 물건(custom_data bt_d3)만 지움. 신고 있던 장화도 포함', 'tag @s remove bt_d3_in',
               'execute store result score #d3_c bt_dg run clear @s *[minecraft:custom_data~{bt_d3:1b}]',
               'execute if score #d3_c bt_dg matches 1.. run tellraw @s {"text":"굴에서 가져온 장화·활·화살이 눈처럼 녹아 사라졌다","color":"aqua"}'])
trap = [f'setblock {P(LEV)} minecraft:air', f'setblock {P(LEV)} minecraft:{CELL[tuple(LEV)]}', f'setblock {P(TRAP)} minecraft:{CELL[tuple(TRAP)]}', 'scoreboard players set #d3_trap bt_dg 0']
W('d3/trap_close', ['# 지름길 레버 끄고 다락문 닫음'] + trap)
W('d3/shard', [
    '# 3호 조각: 한 사람에 한 번(점수 bt_shard3 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="얼음 굴의 조각",minecraft:lore=["셋째 조각 · 툰드라","일곱 조각을 영묘 밑 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:3b,bt_dungeon:"얼음 굴"}] 1',
    'scoreboard players set @s bt_shard3 1', 'title @s times 10 60 20',
    'title @s title {"text":"얼음 굴의 조각","color":"light_purple","bold":true}', 'title @s subtitle {"text":"셋째 조각을 얻었다","color":"gray"}',
    'tellraw @s [{"text":"돌무덤 밑 얼음 굴의 조각을 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
# ---------------- 되돌림(칸을 처음 쓴 뒤 붙임 함수도 겸함)
R = ['# 3호 되돌림(= 칸을 쓴 뒤 첫 붙임). 켬 표시가 1이 아니면 아무것도 안 함',
     'execute unless score #d3_built bt_dg matches 1 run return run tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 3호는 아직 켜지 않음(#d3_built)","color":"gray"}', '# 지름길'] + trap
R += ['# ② 과녁 끄고 중계기·줄을 떼고 10틱 뒤 다시 놓음(기억 지움 → 문 닫힘)']
for p in DV['과녁']: R.append(f'setblock {P(p)} minecraft:target[power=0]')
reps = [tuple(p) for p in DV['중계기']]; mem = [p for p in reps if p[1] == 97]; main = [p for p in reps if p[1] != 97]
dust = [tuple(p) for p in DV['가루']]; mdust = [p for p in dust if p[1] == 97]; ldust = [p for p in dust if p[1] != 97]
tor = [tuple(p) for p in DV['횃불'] if p[1] == 96]
R += [f'setblock {P(p)} minecraft:air' for p in mem + main + dust] + [f'setblock {P(p)} minecraft:{CELL[tuple(p)]}' for p in DV['등']]
R += ['# 중계기를 떼자마자 다시 놓으면 예약된 동작이 남아 기억줄에 짧은 신호가 돌며 등이 깜박임(서버 시험에서 확인) → 10틱 뒤에 놓음', 'schedule function bt_dungeon:d3/wire 10t replace']
W('d3/wire', ['# ② 줄 → 중계기 → 반전 횃불 차례로 다시 놓음(실제 힘으로 깨어남). 청크가 내려가 못 놓았으면 다음에 다시 되돌림']
  + [f'setblock {P(p)} minecraft:{CELL[p]}' for p in mdust + mem] + [f'setblock {P(p)} minecraft:{CELL[p]}' for p in ldust + main]
  + [x for p in tor for x in (f'setblock {P(p)} minecraft:air', f'setblock {P(p)} minecraft:{CELL[p]}')]
  + ['scoreboard players set #d3_ok bt_dg 0', f'execute if block {P(mem[-1])} minecraft:repeater if block {P(main[-1])} minecraft:repeater if block {P(ldust[0])} minecraft:redstone_wire run scoreboard players set #d3_ok bt_dg 1',
     'execute if score #d3_ok bt_dg matches 0 run scoreboard players set #d3_dirty bt_dg 1', 'execute if score #d3_ok bt_dg matches 0 run scoreboard players operation #d3_idle bt_dg = #reset_sec bt_dg'])
R.append('# 상자 다시 채움')
for c in C['상자']:
    its = ','.join(f'{{Slot:{i}b,id:"{iid}",count:{n}' + (f',components:{{{cp}}}' if cp else '') + '}' for i, iid, n, cp in c['Items'])
    R += [f"setblock {c['x']} {c['y']} {c['z']} minecraft:air", f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{Items:[{its}]}}"]
R.append('# 표지')
for s in C['표지']:
    R += [f"setblock {s['x']} {s['y']} {s['z']} minecraft:air", f"setblock {s['x']} {s['y']} {s['z']} minecraft:{s['상태']}{{front_text:{{messages:[" + ','.join(f'"{t}"' for t in s['글']) + ']},is_waxed:1b}']
R.append('# 촛불 다시 켬, 떨어진 물건·박힌 화살 치움')
R += [f'setblock {P(p)} minecraft:{CELL[tuple(p)]}' for p in DV['촛불']]
R += [f'kill @e[type=item,{V1}]', f'kill @e[type=item,{V2}]', f'kill @e[type=arrow,{V1}]', 'scoreboard players set #d3_dirty bt_dg 0', 'scoreboard players set #d3_idle bt_dg 0', 'scoreboard players set #d3_fresh bt_dg 1',
      'scoreboard players add #d3_count bt_dg 1', 'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 3호 얼음 굴을 처음 상태로 되돌림","color":"gray"}']
W('d3/reset', R)
W('now3', ['# 관리자: 3호를 바로 되돌림(굴 안이나 입구에서, 안에 사람이 있어도 함). 칸을 처음 쓴 뒤에도 이것 한 번', 'function bt_dungeon:d3/reset'])
ADD = dict(load=['scoreboard objectives add bt_shard3 dummy', 'scoreboard players add #d3_dirty bt_dg 0', 'scoreboard players add #d3_idle bt_dg 0', 'scoreboard players add #d3_count bt_dg 0', 'scoreboard players add #d3_trap bt_dg 0'],
           off=['schedule clear bt_dungeon:d3/wire'],
           loop=['# 3호는 칸을 정본에 쓴 뒤 /scoreboard players set #d3_built bt_dg 1 로 켬', 'execute if score #d3_built bt_dg matches 1 run function bt_dungeon:d3/check'])
json.dump(ADD, open(HERE / 'd3/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('되돌림 줄', len(R), '검사 함수 청크', CH.count('if loaded'))
if len(sys.argv) > 2 and sys.argv[1] == '합치기':
    T = Path(sys.argv[2]).resolve(); assert HERE in T.parents, '던전3 폴더 안에만 합침'
    shutil.copytree(HERE.parent / '던전반복/bt_dungeon', T, dirs_exist_ok=True); TF = T / 'data/bt_dungeon/function'
    shutil.copytree(F, TF, dirs_exist_ok=True)
    for n, L in ADD.items():
        t = (TF / f'{n}.mcfunction').read_text(encoding='utf8'); assert 'd3_' not in t
        (TF / f'{n}.mcfunction').write_text(t.rstrip('\n') + '\n' + '\n'.join(L) + '\n', encoding='utf8')
    print('합침', T)
