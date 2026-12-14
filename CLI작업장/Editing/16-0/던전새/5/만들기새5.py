r"""16-0 던전새 5호 함수 만들기(퍼즐 판정·잠긴 문·지름길·되돌림·증표). 바탕 팩(던전새/바탕/bt_dungeon)은 고치지 않는다.
python -I -X utf8 만들기새5.py                → d5/function/{d5/*.mcfunction, now5.mcfunction}, d5/더할줄.json(load·loop·off 끝에 붙일 줄)
python -I -X utf8 만들기새5.py 합치기 <대상>   → 바탕 팩을 <대상>으로 복사하고 d5 를 더함(대상은 이 폴더 안만: 시험 서버용)
20틱마다 d5/check(사람·시간·책·되돌림·증표), 안에 사람이 있을 때만 1틱마다 d5/fast(소리·단추·문 지킴·떨어짐 보호).
잠긴 문: 문1(윗테)·문2(가락 방) = ① 메아리 홀 / 문3(별 서고) = ② 전구 방 / 문4(별똥 묘실) = ③ 별 책 + ④ 가락 두 봉인.
지름길 다락문 셋(굴뚝·숨은 길·별빛 사다리)은 바닐라: 사다리 꼭대기 천장 레버가 다락문에 힘을 줌(밑에서만 닿음). 되돌림 때 레버 끄고 다락문 닫음."""
import json, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; F = HERE / 'd5/function'; (F / 'd5').mkdir(parents=True, exist_ok=True)
C = json.load(open(HERE / '던전새5_칸.json', encoding='utf8')); DV = json.load(open(HERE / '던전새5_장치.json', encoding='utf8'))
CELL = {tuple(map(int, k.split(','))): v for k, v in json.load(open(HERE / '던전새5_설계칸.json', encoding='utf8')).items()}   # 새 설계 전체(지금 정본과 같아 칸 목록에 없는 것도)
def W(n, L): (F / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')
def P(p): return ' '.join(map(str, p))
def ST(p): return 'minecraft:' + CELL[tuple(p)]
def SC(s): return f'scoreboard players {s}'
BX = DV['상자']; FN = DV['묘실']
def box(b, y0=None, y1=None): return f"x={b['x0']},y={b['y0'] if y0 is None else y0},z={b['z0']},dx={b['x1'] - b['x0']},dy={(b['y1'] if y1 is None else y1) - (b['y0'] if y0 is None else y0)},dz={b['z1'] - b['z0']}"
V1 = box(BX)                                              # 굴 안(위 땅은 Y73 이상이라 지나는 사람은 안 걸림)
HALL = 'x=2890,y=62,z=1319,dx=19,dy=4,dz=12'              # ① 메아리 홀 바닥
LAST = box(FN)                                            # 별똥 묘실
PIT = 'x=2893,y=39,z=1334,dx=26,dy=31,dz=26'              # 구덩이(떨어짐 보호)
DROP = 'x=2878,y=51,z=1337,dx=2,dy=12,dz=2'               # 수정 틈 떨어지는 구멍
CH = ' '.join(f'if loaded {cx * 16} 0 {cz * 16}' for cx in range(BX['x0'] >> 4, (BX['x1'] >> 4) + 1) for cz in range(BX['z0'] >> 4, (BX['z1'] >> 4) + 1))
B, LP, INIT, NB, KO = DV['단추'], DV['등'], DV['전구처음'], DV['전구이웃'], DV['색이름']; TR = DV['다락문']
ALL = f'@a[{V1}]'
def say(t, c='gold'): return f'title {ALL} actionbar {{"text":"{t}","color":"{c}"}}'
def bulb(k, on): return f'setblock {P(LP[k])} minecraft:waxed_copper_bulb[lit={"true" if on else "false"},powered=false]'
DOOR = {dd['번호']: dd for dd in DV['문']}
def dstate(dd, yy, hf, o): return f"setblock {dd['x']} {yy} {dd['z']} minecraft:iron_door[facing={dd['facing']},half={hf},hinge=left,open={o},powered=false]"
M1 = DOOR[1]
for n, dd in DOOR.items():
    W(f'd5/open{n}', [f'# 문{n} 여는 칸 두 개', dstate(dd, dd['y'], 'lower', 'true'), dstate(dd, dd['y'] + 1, 'upper', 'true'),
                      f"playsound minecraft:block.iron_door.open block @a[{V1}] {dd['x']} {dd['y']} {dd['z']} 1 0.8"])
# 풀림
W('d5/solve1', ['# ① 메아리 홀 풀림: 문1(윗테)·문2(가락 방) 열림', SC('set #d5_s1 bt_dg 1'), 'function bt_dungeon:d5/open1', 'function bt_dungeon:d5/open2', bulb('d2', 1),
                f'playsound minecraft:block.amethyst_block.chime block {ALL} {P([M1["x"], M1["y"], M1["z"]])} 2 1', say('남쪽 문과 아래층 가락 방 문이 열렸다')])
W('d5/solve2', ['# ② 전구 방 풀림: 문3(별 서고) 열림', SC('set #d5_s2 bt_dg 1'), 'function bt_dungeon:d5/open3', bulb('d3', 1),
                f'playsound minecraft:block.amethyst_block.chime block {ALL} {P(LP["b4"])} 2 1', say('아래층 별 서고 문이 열렸다')])
W('d5/solve3', ['# ③ 별 책 풀림: 별자리 봉인', SC('set #d5_s3 bt_dg 1'), bulb('seal3', 1), say('별자리 봉인이 풀렸다 - 별똥 묘실 문의 등 하나'), 'function bt_dungeon:d5/seals'])
W('d5/solve4', ['# ④ 가락 풀림: 가락 봉인', SC('set #d5_s4 bt_dg 1'), bulb('seal4', 1), say('가락 봉인이 풀렸다 - 별똥 묘실 문의 등 하나'), 'function bt_dungeon:d5/seals'])
W('d5/seals', ['# 두 봉인이 다 풀리면 문4(별똥 묘실)', 'execute if score #d5_s3 bt_dg matches 1 if score #d5_s4 bt_dg matches 1 run function bt_dungeon:d5/open4',
               f'execute if score #d5_s3 bt_dg matches 1 if score #d5_s4 bt_dg matches 1 run tellraw {ALL} {{"text":"두 봉인이 풀렸다. 맨 밑 별똥 심장 남쪽, 별똥 묘실 문이 열렸다.","color":"light_purple"}}'])
# ---------------- 책
BOOKF = {}
def run_page(p):
    out = []
    for r in p:
        i = 0; out.append('{text:"     "}')
        while i < 5:
            j = i
            while j < 5 and r[j] == r[i]: j += 1
            out.append('{text:"' + '█' * (j - i) + '",color:"' + ('gold' if r[i] == '#' else 'dark_gray') + '"}'); i = j
        out.append('{text:"\\n"}')
    return out
for k, (x, y, z) in DV['독서대'].items():
    ko = KO[k]; pg = ['{raw:{text:"",extra:[{text:"별지기의 책\\n",bold:true},{text:"(' + ko + ')\\n\\n"},{text:"' + ko + '색 테두리 안의 별자리를 보라.\\n\\n똑같은 그림이 있는 쪽을 찾아 그 쪽을 편 채로 두어라.\\n\\n뒤집힌 것, 돌아간 것, 별 하나만 다른 것이 섞여 있다."}]}}']
    for i, p in enumerate(DV['쪽그림'][k]): pg.append('{raw:{text:"",extra:[{text:"' + f'{ko} 책 - 그림 {i + 1}\\n\\n' + '"},' + ','.join(run_page(p)) + ',{text:"\\n금색 = 별",color:"gray"}]}}')
    BOOKF[k] = f'setblock {x} {y} {z} minecraft:lectern[facing=north,has_book=true,powered=false]{{Book:{{id:"minecraft:written_book",count:1,components:{{"minecraft:written_book_content":{{title:{{raw:"별지기의 책 ({ko})"}},author:"별지기",pages:[{",".join(pg)}]}}}}}},Page:0}}'
W('d5/check', [
    '# 5호: 안에 사람 → 손댄 표시·시간 0 / 비면 시간 +1초 / 다 지나고 청크가 불러와져 있으면 되돌림 (20틱마다)',
    '# 처음 한 번: 칸이 있고(문1 자리에 철문) 청크가 다 불러와지면 처음 상태로',
    f"execute if score #d5_new bt_dg matches 0 {CH} if block {M1['x']} {M1['y']} {M1['z']} minecraft:iron_door run function bt_dungeon:d5/first",
    f'execute store success score #d5_in bt_dg if entity @a[{V1},gamemode=!spectator]',
    'execute if score #d5_in bt_dg matches 1 run scoreboard players set #d5_dirty bt_dg 1',
    'execute if score #d5_in bt_dg matches 1 run scoreboard players set #d5_idle bt_dg 0',
    'execute if score #d5_in bt_dg matches 1 run scoreboard players set #d5_fresh bt_dg 0',
    '# 안에 사람이 있을 때만 1틱 고리',
    'execute if score #d5_in bt_dg matches 1 run schedule function bt_dungeon:d5/fast 1t replace',
    f'execute if score #d5_in bt_dg matches 1 as @a[{LAST},gamemode=!spectator] unless score @s bt_shard5 matches 1.. run function bt_dungeon:d5/shard',
    '# ③ 책 세 권의 펴진 쪽',
    'execute if score #d5_in bt_dg matches 1 if score #d5_s3 bt_dg matches 0 run function bt_dungeon:d5/books',
    'execute if score #d5_in bt_dg matches 0 if score #d5_dirty bt_dg matches 1 run scoreboard players add #d5_idle bt_dg 1',
    f'execute if score #d5_dirty bt_dg matches 1 if score #d5_idle bt_dg >= #reset_sec bt_dg {CH} run function bt_dungeon:d5/reset',
    '# 되돌린 뒤 늦게 불러와진 떨어진 물건을 사람이 들어올 때까지 치움',
    f'execute if score #d5_fresh bt_dg matches 1 if loaded 2906 50 1347 run kill @e[type=item,{V1}]'])
W('d5/books', ['# 책이 없으면 다시 놓고, 세 권 쪽이 모두 맞으면 별자리 봉인']
  + [f'execute unless block {P(p)} minecraft:lectern[has_book=true] run function bt_dungeon:d5/book_{k}' for k, p in DV['독서대'].items()]
  + [f'execute store result score #d5_p_{k} bt_dg run data get block {P(p)} Page' for k, p in DV['독서대'].items()]
  + ['execute ' + ' '.join(f'if score #d5_p_{k} bt_dg matches {v}' for k, v in DV['쪽답'].items()) + ' run function bt_dungeon:d5/solve3'])
for k, p in DV['독서대'].items(): W(f'd5/book_{k}', [f'# {KO[k]} 책 다시 놓음(첫 쪽)', f'setblock {P(p)} minecraft:air', BOOKF[k]])
# ---------------- 1틱 고리
def edge(k, fn, cond=''):
    return [f'execute if block {P(B[k])} minecraft:stone_button[powered=true] unless score #d5_k_{k} bt_dg matches 1 {cond}run function bt_dungeon:d5/{fn}',
            f'execute store success score #d5_k_{k} bt_dg if block {P(B[k])} minecraft:stone_button[powered=true]']
fast = ['# 안에 사람이 있을 때 1틱마다', 'execute if score #d5_in bt_dg matches 1 run schedule function bt_dungeon:d5/fast 1t replace',
        '# 떨어짐 보호: 구덩이·수정 틈 구멍에서 발밑이 비면 천천히 떨어짐(샘물에 내려앉지만 혹시 몰라)',
        f'execute as @a[{PIT},gamemode=!spectator] at @s if block ~ ~-1 ~ #minecraft:air if block ~ ~-2 ~ #minecraft:air unless block ~ ~ ~ minecraft:ladder run effect give @s minecraft:slow_falling 2 0 true',
        f'execute as @a[{DROP},gamemode=!spectator] at @s if block ~ ~-1 ~ #minecraft:air run effect give @s minecraft:slow_falling 2 0 true',
        '# ① 소리: 홀 바닥을 딛고 있는 사람마다', f'execute as @a[{HALL},gamemode=!spectator] at @s run function bt_dungeon:d5/ear']
for k in ('e1', 'e2'): fast += edge(k, k, 'if score #d5_s1 bt_dg matches 0 ')
fast += ['# ② 전구 단추']
for i in range(9): fast += edge(f'b{i}', f'b{i}', 'if score #d5_s2 bt_dg matches 0 ')
fast += edge('br', 'bulb_start', 'if score #d5_s2 bt_dg matches 0 ') + ['# ④ 가락 단추, 소리 블록 음 지킴']
for lv in range(1, 6): fast += edge(f'n{lv}', f'n{lv}')
fast += [f'execute unless block {P(p)} minecraft:note_block[note={DV["음"][lv]}] run setblock {P(p)} {ST(p)}' for lv, p in DV['소리블록'].items()]
COND = {1: 'if score #d5_s1 bt_dg matches 1', 2: 'if score #d5_s1 bt_dg matches 1', 3: 'if score #d5_s2 bt_dg matches 1', 4: 'if score #d5_s3 bt_dg matches 1 if score #d5_s4 bt_dg matches 1'}
fast += ['# 풀린 문은 열린 채로(안쪽 단추를 눌러 닫혀도 다시 엶)'] + [f"execute {COND[n]} unless block {dd['x']} {dd['y']} {dd['z']} minecraft:iron_door[open=true] run function bt_dungeon:d5/open{n}" for n, dd in DOOR.items()]
W('d5/fast', fast)
# ---------------- ① 소리
CN = [('~0.29', '~0.29'), ('~0.29', '~-0.29'), ('~-0.29', '~0.29'), ('~-0.29', '~-0.29')]; CC = CN + [('~', '~')]
W('d5/ear', ['# ① 한 사람의 발밑: 양털·안전한 바닥에 발이 조금이라도 걸치면 조용 / 돌은 웅크리면 조용 / 스컬크는 늘 들킴 / 공중이면 안 봄']
  + [f'execute if block {a} ~-0.1 {b} {t} run return 0' for t in ('minecraft:white_wool', 'minecraft:deepslate_tiles', 'minecraft:orange_terracotta') for a, b in CN]
  + [SC('set #d5_f bt_dg 0')]
  + [f'execute if block {a} ~-0.1 {b} {t} run scoreboard players set #d5_f bt_dg {v}' for t, v in (('minecraft:sculk', 2), ('minecraft:sculk_sensor', 2), ('minecraft:polished_tuff', 1)) for a, b in CC]
  + ['execute if score #d5_f bt_dg matches 1 if predicate {"condition":"minecraft:entity_properties","entity":"this","predicate":{"minecraft:flags":{"is_sneaking":true}}} run return 0',
     'execute if score #d5_f bt_dg matches 1.. run function bt_dungeon:d5/heard'])
W('d5/heard', ['# ① 들킴: 종이 울고 홀 들머리로. 아직 안 풀었으면 켠 등이 꺼짐',
               'playsound minecraft:block.bell.use block @a ~ ~ ~ 1.5 0.7', 'playsound minecraft:block.sculk_sensor.clicking block @a ~ ~ ~ 1 1',
               f"tp @s {P(DV['돌아감'])} -90 0", 'execute if score #d5_s1 bt_dg matches 0 run function bt_dungeon:d5/echo_off', 'playsound minecraft:block.bell.use block @s ~ ~ ~ 0.6 0.7',
               'execute if score #d5_f bt_dg matches 2 run title @s actionbar {"text":"들켰다! 스컬크는 밟으면 안 된다","color":"red"}', 'execute if score #d5_f bt_dg matches 1 run title @s actionbar {"text":"들켰다! 돌 위에서는 웅크려라(Shift)","color":"red"}', SC('add #d5_heard bt_dg 1')])
W('d5/echo_off', ['# ① 등 둘 끔', SC('set #d5_e1 bt_dg 0'), SC('set #d5_e2 bt_dg 0'), bulb('e1', 0), bulb('e2', 0)])
for k, t in (('e1', '북쪽'), ('e2', '남쪽')):
    W(f'd5/{k}', [f'# ① {t} 단추', SC(f'set #d5_{k} bt_dg 1'), bulb(k, 1), f'playsound minecraft:block.copper_bulb.turn_on block {ALL} {P(B[k])} 1.5 1', say(f'{t} 등이 켜졌다'),
                  'execute if score #d5_e1 bt_dg matches 1 if score #d5_e2 bt_dg matches 1 run function bt_dungeon:d5/solve1'])
# ---------------- ② 전구
for i in range(9):
    W(f'd5/b{i}', [f'# ② 단추 {i + 1}: 전구 {"·".join(str(q + 1) for q in sorted(NB[i]))} 뒤집기'] + [x for q in NB[i] for x in (SC(f'add #d5_L{q} bt_dg 1'), f'execute if score #d5_L{q} bt_dg matches 2.. run scoreboard players set #d5_L{q} bt_dg 0')]
      + [SC('add #d5_press bt_dg 1'), 'function bt_dungeon:d5/bulbs'])
W('d5/bulbs', ['# ② 점수대로 전구를 켜고 끔, 모두 켜지면 문3']
  + [f'execute if score #d5_L{i} bt_dg matches {v} unless block {P(LP[f"b{i}"])} minecraft:waxed_copper_bulb[lit={o}] run setblock {P(LP[f"b{i}"])} minecraft:waxed_copper_bulb[lit={o},powered=false]' for i in range(9) for v, o in ((1, 'true'), (0, 'false'))]
  + [f'playsound minecraft:block.copper_bulb.turn_on block {ALL} {P(LP["b4"])} 1 1',
     f'execute if score #d5_press bt_dg matches 24 run tellraw {ALL} {{"text":"귀띔: 처음 모양에서 서로 다른 단추 다섯 개를 한 번씩 누르면 된다. 가운데도 그중 하나다.","color":"yellow"}}',
     f'execute if score #d5_press bt_dg matches 48 run tellraw {ALL} {{"text":"귀띔: 처음 모양으로 돌린 뒤, 윗줄 양 끝 · 가운데 · 가운뎃줄 오른쪽 · 아랫줄 가운데.","color":"yellow"}}',
     'execute ' + ' '.join(f'if score #d5_L{i} bt_dg matches 1' for i in range(9)) + ' run function bt_dungeon:d5/solve2'])
assert DV['전구풀이'] == [0, 2, 4, 5, 7]
W('d5/bulb_start', ['# ② 처음 모양으로'] + [SC(f'set #d5_L{i} bt_dg {v}') for i, v in enumerate(INIT)] + ['function bt_dungeon:d5/bulbs'])
# ---------------- ④ 가락
for lv in range(1, 6): W(f'd5/n{lv}', [f'# ④ 높이 {lv} 단추(소리는 소리 블록이 냄)', SC(f'set #d5_n bt_dg {lv}'), 'execute if score #d5_s4 bt_dg matches 0 run function bt_dungeon:d5/note'])
W('d5/note', ['# ④ 차례 맞으면 악보 밑 등 하나 켜짐, 틀리면 다 꺼짐', SC('set #d5_ok bt_dg 0')]
  + [f'execute if score #d5_m bt_dg matches {i} if score #d5_n bt_dg matches {n} run scoreboard players set #d5_ok bt_dg 1' for i, n in enumerate(DV['가락'])]
  + ['execute if score #d5_ok bt_dg matches 0 run return run function bt_dungeon:d5/note_bad', SC('add #d5_m bt_dg 1')]
  + [f'execute if score #d5_m bt_dg matches {i + 1} run {bulb(f"m{i}", 1)}' for i in range(7)] + ['execute if score #d5_m bt_dg matches 7 run function bt_dungeon:d5/solve4'])
W('d5/note_off', ['# ④ 악보 밑 등 모두 끔', SC('set #d5_m bt_dg 0')] + [bulb(f'm{i}', 0) for i in range(7)])
W('d5/note_bad', ['# ④ 틀림', 'function bt_dungeon:d5/note_off', f'playsound minecraft:block.note_block.bass block {ALL} {P(LP["m3"])} 2 0.5', say('틀렸다 - 왼쪽 첫 소리부터 다시', 'red')])
# ---------------- 증표
W('d5/shard', [
    '# 5호 증표: 한 사람에 한 번(점수 bt_shard5 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="별똥 샘 밑 굴의 증표",minecraft:lore=["다섯째 증표 · 황혼의 숲","일곱 증표를 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:5b,bt_dungeon:"별똥 샘 밑 굴"}] 1',
    'scoreboard players set @s bt_shard5 1', 'title @s times 10 60 20',
    'title @s title {"text":"별똥 샘 밑 굴의 증표","color":"light_purple","bold":true}', 'title @s subtitle {"text":"다섯째 증표를 얻었다","color":"gray"}',
    'tellraw @s [{"text":"별똥 샘 밑 굴의 증표를 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 나가는 길: 동쪽 사다리 꼭대기 레버 → 구덩이 윗테)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
# ---------------- 되돌림
R = ['# 5호 되돌림(= 칸을 쓴 뒤 첫 채우기). 칸이 아직 없으면 아무것도 안 함',
     f"execute unless block {M1['x']} {M1['y']} {M1['z']} minecraft:iron_door run return run tellraw @a[tag=bt_dg_log] {{\"text\":\"[bt_dungeon] 5호 칸이 없거나 청크가 안 불러와짐\",\"color\":\"gray\"}}",
     '# 지름길 셋: 레버 끄고 다락문 닫음']
for k, t in TR.items(): R += [f"setblock {P(t['레버'])} minecraft:air", f"setblock {P(t['레버'])} {ST(t['레버'])}", f"setblock {P(t['다락문'])} {ST(t['다락문'])}"]
R += ['# 문 넷 닫음'] + [SC(f'set #d5_s{n} bt_dg 0') for n in DOOR] + [x for dd in DOOR.values() for x in (dstate(dd, dd['y'], 'lower', 'false'), dstate(dd, dd['y'] + 1, 'upper', 'false'))]
R += ['# 눌린 채 남은 단추'] + [f'execute if block {P(p)} minecraft:stone_button[powered=true] run setblock {P(p)} {ST(p)}' for p in list(B.values()) + [dd['안단추'] for dd in DOOR.values()]] + [SC(f'set #d5_k_{k} bt_dg 0') for k in B]
SENS = [k for k, v in CELL.items() if v.startswith('sculk_sensor')]
R += ['# 꾸밈 감지체: 진동 기록까지 새로'] + [f'setblock {x} {y} {z} minecraft:air' for x, y, z in SENS] + [f'setblock {x} {y} {z} minecraft:sculk_sensor[power=0,sculk_sensor_phase=inactive,waterlogged=false]' for x, y, z in SENS]
R += ['# 등: 문 위 표시·봉인', bulb('d2', 0), bulb('d3', 0), bulb('seal3', 0), bulb('seal4', 0)]
R += ['# ① ② ④', 'function bt_dungeon:d5/echo_off', SC('set #d5_press bt_dg 0')] + [SC(f'set #d5_L{i} bt_dg {v}') for i, v in enumerate(INIT)] + [bulb(f'b{i}', v) for i, v in enumerate(INIT)] + ['function bt_dungeon:d5/note_off']
R += [f'execute unless block {P(p)} {ST(p)} run setblock {P(p)} {ST(p)}' for p in DV['소리블록'].values()]
R += ['# ③ 책 세 권(첫 쪽)'] + [f'function bt_dungeon:d5/book_{k}' for k in DV['독서대']] + ['# 상자 다시 채움']
for c in C['상자']:
    nbt = f'{{LootTable:"{c["보물표"]}"}}' if '보물표' in c else '{Items:[' + ','.join(f'{{Slot:{i}b,id:"{iid}",count:{n}}}' for i, iid, n in c['Items']) + ']}'
    R += [f"setblock {c['x']} {c['y']} {c['z']} minecraft:air", f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{nbt}"]
R.append('# 표지')
for s in C['표지']:
    R += [f"setblock {s['x']} {s['y']} {s['z']} minecraft:air", f"setblock {s['x']} {s['y']} {s['z']} minecraft:{s['상태']}{{front_text:{{messages:[" + ','.join(f'"{t}"' for t in s['글']) + '],color:"white",has_glowing_text:1b},is_waxed:1b}']
R += ['# 촛불 다시 켬, 떨어진 물건 치움'] + [f'setblock {P(p)} {ST(p)}' for p in DV['촛불']]
R += [f'kill @e[type=item,{V1}]', SC('set #d5_dirty bt_dg 0'), SC('set #d5_idle bt_dg 0'), SC('set #d5_fresh bt_dg 1'), SC('add #d5_count bt_dg 1'),
      'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 5호 별똥 샘 밑 굴을 처음 상태로 되돌림","color":"gray"}']
W('d5/reset', R)
W('d5/first', ['# 칸을 쓴 뒤 처음 한 번(청크가 불러와지면 저절로). 옛 5호 개체는 없음(개체보기로 확인)', 'function bt_dungeon:d5/reset', SC('set #d5_new bt_dg 1')])
W('now5', ['# 관리자: 5호를 바로 되돌림(굴 근처에서. 안에 사람이 있어도 함)', 'function bt_dungeon:d5/reset'])
ADD = dict(load=['scoreboard objectives add bt_shard5 dummy', '# 5호(새 개념): 옛 5호 데이터팩에서 바뀌면 첫 채우기를 다시 하게(#d5_ver 2)',
                 'execute unless score #d5_ver bt_dg matches 2 run scoreboard players set #d5_new bt_dg 0', SC('set #d5_ver bt_dg 2'), SC('set #d5_built bt_dg 1')]
                + [SC(f'add #d5_{k} bt_dg 0') for k in ('new', 'dirty', 'idle', 'count', 's1', 's2', 's3', 's4', 'm', 'e1', 'e2')],
           off=['schedule clear bt_dungeon:d5/fast'], loop=['# 5호 별똥 샘 밑 굴', 'execute if score #d5_built bt_dg matches 1 run function bt_dungeon:d5/check'])
json.dump(ADD, open(HERE / 'd5/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('함수', sum(1 for _ in F.rglob('*.mcfunction')), '되돌림 줄', len(R), '1틱 줄', len(fast), '검사 청크', CH.count('if loaded'))
if len(sys.argv) > 2 and sys.argv[1] == '합치기':
    T = Path(sys.argv[2]).resolve(); assert HERE in T.parents, '이 폴더 안에만 합침'
    shutil.copytree(HERE.parent / '바탕/bt_dungeon', T, dirs_exist_ok=True); TF = T / 'data/bt_dungeon/function'
    shutil.copytree(F, TF, dirs_exist_ok=True)
    for n, L in ADD.items():
        t = (TF / f'{n}.mcfunction').read_text(encoding='utf8'); assert 'd5_' not in t
        (TF / f'{n}.mcfunction').write_text(t.rstrip('\n') + '\n' + '\n'.join(L) + '\n', encoding='utf8')
    print('합침', T)
