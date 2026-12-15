r"""16-0 던전길찾기 7호 밀수굴: 퍼즐 장치를 걷고 늘 열린 길로. 정본은 읽기만(판독.npz = 정본 r.5.8·r.6.8 복사본).
python -I -X utf8 설계7길.py  → 칸_7.json(전 = 지금 정본, 후), d7/*.mcfunction(정본 function/d7 을 바꿀 것), 공용줄_7.md 는 손으로."""
import sys, json, shutil, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from q7 import S
MC = lambda s: 'minecraft:' + s
C = []
def put(x, y, z, after, what):
    before = S(x, y, z)
    if before == after: return
    C.append(dict(x=x, y=y, z=z, 전=MC(before), 후=MC(after), 무엇=what))
def openst(s): return s.replace('open=false', 'open=true')
# 1) 철문 여섯: 늘 열림
DOORS = {'DS 창고 종점': (3066, 6, 4309), 'DL 망루 종점': (3071, 12, 4289), 'D1 열쇠 방': (3023, 6, 4307), 'D2 숨은 창고': (3053, 16, 4337), 'D3 금고': (3036, -5, 4325), 'S1 창고→갈래 굴': (3061, 6, 4317)}
for n, (x, y, z) in DOORS.items():
    for k in (0, 1):
        s = S(x, y + k, z); assert s.startswith('iron_door'), (n, s); put(x, y + k, z, openst(s), f'문 {n} 열림')
# 2) 단추(철문 안쪽 다섯·S1·주점 신호등 셋) → 걷음(눌렀다 떼면 열린 철문이 닫히므로)
BUT = {(3037, -4, 4326): 'D3 안쪽 단추', (3024, 7, 4308): 'D1 안쪽 단추', (3067, 7, 4310): 'DS 안쪽 단추', (3062, 7, 4318): 'S1 단추', (3072, 13, 4290): 'DL 안쪽 단추',
       (3054, 17, 4338): 'D2 안쪽 단추', (3052, 17, 4332): '주점 신호등 단추1', (3052, 17, 4333): '주점 신호등 단추2', (3052, 17, 4334): '주점 신호등 단추3'}
for (x, y, z), n in BUT.items(): assert S(x, y, z).startswith('stone_button'), n; put(x, y, z, 'air', n + ' 걷음')
# 3) 레버: 선로 갈림 셋·술통 문·밧줄 뚜껑 → 걷음. 돌음 계단 다락문 레버(3046 14 4316)는 남김(밑에서 여는 바닐라 지름길)
LEV = {(3021, 17, 4304): '붉은 갈림 레버', (3028, 17, 4304): '노란 갈림 레버', (3036, 17, 4304): '푸른 갈림 레버', (3034, 17, 4334): '술통 문 레버', (3068, 14, 4349): '밧줄 뚜껑 레버'}
for (x, y, z), n in LEV.items(): assert S(x, y, z).startswith('lever'), n; put(x, y, z, 'air', n + ' 걷음')
# 4) 술통 문 술통 둘 → 빈칸(열쇠 방 ↔ 주점 늘 열림)
for y in (16, 17): assert S(3035, y, 4335).startswith('barrel'); put(3035, y, 4335, 'air', '술통 문 술통 걷음')
# 5) 밧줄 사다리 뚜껑 늘 열림(부두 ↔ 숨은 창고)
put(3069, 15, 4349, openst(S(3069, 15, 4349)), '밧줄 뚜껑 열림')
# 6) 낙하 방 다락문 셋 층 늘 열림 + 등 여섯 켬
for y in (4, 1, -2):
    for x in (3013, 3014):
        for z in (4297, 4298):
            s = S(x, y, z); assert s.startswith('iron_trapdoor'); put(x, y, z, openst(s), f'낙하 굴 다락문 Y{y} 열림')
for y in (7, 8, 9):
    for z in (4297, 4298): put(3009, y, z, 'waxed_copper_bulb[lit=true,powered=false]', '낙하 방 등 켬')
# 7) 물속 덮개 넷 → 물(부두 ↔ 가라앉은 배 늘 지나감)
for x in (3075, 3076):
    for y in (-8, -7): assert S(x, y, 4331).startswith('iron_trapdoor'); put(x, y, 4331, 'water[level=0]', '물속 덮개 걷음')
# 8) 퍼즐만 설명하던 표지 → 걷음
SIGN_OFF = {(3021, 16, 4305): '붉은 갈림 표지', (3028, 16, 4305): '노란 갈림 표지', (3036, 16, 4305): '푸른 갈림 표지', (3070, 13, 4291): '수레로 와야 표지',
            (3020, 8, 4302): '금고 열쇠 먼저 표지', (3062, 7, 4325): '세 통이 맞으면 표지', (3029, -3, 4320): '열쇠는 2층 표지',
            (3038, -4, 4326): '단추로 나간다 표지(D3)', (3025, 7, 4308): '단추로 나간다 표지(D1)', (3054, 18, 4338): '단추로 나간다 표지(D2)'}
for (x, y, z), n in SIGN_OFF.items(): assert 'sign' in S(x, y, z), n; put(x, y, z, 'air', n + ' 걷음')
json.dump(dict(칸=C), open(HERE / '칸_7.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('칸', len(C))

# ---------------- 데이터팩 d7
F = HERE / 'd7'
if F.exists(): shutil.rmtree(F)
F.mkdir()
def W(n, L): (F / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')
V1 = 'x=3009,y=-9,z=4285,dx=78,dy=29,dz=74'; V2 = 'x=3052,y=16,z=4308,dx=13,dy=14,dz=11'; NS = 'gamemode=!spectator'
LOADED = ' '.join(f'if loaded {x} -48 {z}' for x in range(3008, 3073, 16) for z in range(4276, 4357, 16))
W('check', ['# 7호(길찾기형): 20틱마다(바탕 loop 가 부름). 칸이 아직 없으면 아무것도 안 함',
            'execute unless loaded 3068 6 4307 run scoreboard players set #d7_here bt_dg 0',
            'execute if loaded 3068 6 4307 store success score #d7_here bt_dg if block 3068 6 4307 minecraft:powered_rail',
            f'execute if score #d7_here bt_dg matches 1 if score #d7_new bt_dg matches 0 {LOADED} run function bt_dungeon:d7/first',
            'scoreboard players set #d7_in bt_dg 0',
            f'execute if entity @a[{V1},{NS}] run scoreboard players set #d7_in bt_dg 1',
            f'execute if entity @a[{V2},{NS}] run scoreboard players set #d7_in bt_dg 1',
            'execute if score #d7_here bt_dg matches 0 run scoreboard players set #d7_in bt_dg 0',
            f'execute if score #d7_here bt_dg matches 1 run tag @a[{V1},{NS}] add bt_d7_in',
            f'execute if score #d7_here bt_dg matches 1 run tag @a[{V2},{NS}] add bt_d7_in',
            'execute if score #d7_in bt_dg matches 1 run function bt_dungeon:d7/inside',
            f'execute as @a[tag=bt_d7_in] unless entity @s[{V1}] unless entity @s[{V2}] run function bt_dungeon:d7/leave',
            'execute if score #d7_in bt_dg matches 0 if score #d7_dirty bt_dg matches 1 run scoreboard players add #d7_idle bt_dg 1',
            f'execute if score #d7_dirty bt_dg matches 1 if score #d7_idle bt_dg >= #reset_sec bt_dg {LOADED} run function bt_dungeon:d7/reset',
            '# 옛 퍼즐 판의 수레가 늦게 불러와지면 치움',
            f'execute if score #d7_here bt_dg matches 1 run kill @e[type=minecart,tag=bt_d7cart,{V1}]'])
W('inside', ['# 안에 사람이 있을 때 1초마다: 되돌림 시계·증표·부두 물숨',
             'scoreboard players set #d7_dirty bt_dg 1', 'scoreboard players set #d7_idle bt_dg 0', 'scoreboard players set #d7_fresh bt_dg 0',
             f'execute as @a[x=3029,y=-5,z=4326,dx=14,dy=3,dz=12,{NS}] unless score @s bt_shard7 matches 1.. run function bt_dungeon:d7/shard',
             '# 부두 물: 숨이 길어짐(가라앉은 배로 잠수하는 곁길)',
             f'effect give @a[x=3068,y=-9,z=4326,dx=16,dy=15,dz=20,{NS}] minecraft:water_breathing 15 0 true'])
W('leave', ['# 굴을 나감: 옛 퍼즐 판의 물건(화물·열쇠·인장)·낙하 보호가 남아 있으면 치움',
            'tag @s remove bt_d7_in', 'tag @s remove bt_d7_fall', 'attribute @s minecraft:fall_damage_multiplier modifier remove bt_dungeon:d7_fall',
            'clear @s *[minecraft:custom_data~{bt_d7:1b}]'])
W('first', ['# 7호 첫 채우기(한 번만)', 'scoreboard players set #d7_new bt_dg 1', 'function bt_dungeon:d7/reset'])
W('fast', ['# 옛 퍼즐 판의 틱 예약이 남아 있을 때를 위한 빈 함수(길찾기형은 틱 함수 없음)'])
old = (pathlib.Path.home() / r'AppData\Roaming\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_dungeon\data\bt_dungeon\function\d7')
shutil.copyfile(old / 'shard.mcfunction', F / 'shard.mcfunction')      # 증표 그대로
def door(x, y, z, f): return [f'setblock {x} {y} {z} minecraft:iron_door[facing={f},half=lower,hinge=left,open=true,powered=false]', f'setblock {x} {y+1} {z} minecraft:iron_door[facing={f},half=upper,hinge=left,open=true,powered=false]']
R = ['# 7호 되돌림(첫 채우기도 이것): 곁방 상자 다시 채움·표지 글·꾸밈 통·떨어진 물건. 길은 늘 열린 채(문을 닫지 않음)',
     '# 늘 열린 길 다짐(칸을 쓴 세계와 같음. 혹시 바뀌었으면 다시 엶)']
R += door(3066, 6, 4309, 'south') + door(3071, 12, 4289, 'east') + door(3023, 6, 4307, 'south') + door(3053, 16, 4337, 'east') + door(3036, -5, 4325, 'south') + door(3061, 6, 4317, 'west')
for y in (4, 1, -2):
    for z in (4297, 4298): R += [f'setblock 3013 {y} {z} minecraft:iron_trapdoor[facing=east,half=bottom,open=true,powered=false,waterlogged=false]', f'setblock 3014 {y} {z} minecraft:iron_trapdoor[facing=west,half=bottom,open=true,powered=false,waterlogged=false]']
R += ['setblock 3069 15 4349 minecraft:iron_trapdoor[facing=north,half=top,open=true,powered=false,waterlogged=false]',
      'execute if block 3035 16 4335 minecraft:barrel run setblock 3035 16 4335 minecraft:air', 'execute if block 3035 17 4335 minecraft:barrel run setblock 3035 17 4335 minecraft:air']
for x in (3075, 3076):
    for y in (-8, -7): R.append(f'execute if block {x} {y} 4331 minecraft:iron_trapdoor run setblock {x} {y} 4331 minecraft:water')
R += ['# 돌음 계단 다락문(금고 앞방 → 들머리): 밑의 레버로 여는 지름길. 아무도 없을 때 닫아 둠(위에서는 안 열림)',
      'setblock 3046 14 4316 minecraft:air', 'setblock 3046 14 4316 minecraft:lever[face=ceiling,facing=east,powered=false]',
      'setblock 3045 15 4316 minecraft:iron_trapdoor[facing=east,half=top,open=false,powered=false,waterlogged=false]']
# 꾸밈 통(옛 reset 그대로, 이름 붙은 창고 통 셋 포함)
for x, y, z, f in [(3036, 16, 4334, 'east'), (3036, 16, 4336, 'east'), (3036, 17, 4334, 'east'), (3036, 17, 4336, 'east'), (3036, 18, 4335, 'east'), (3037, 16, 4341, 'up'), (3037, 16, 4342, 'up'), (3038, 16, 4342, 'up'), (3041, 16, 4334, 'up'), (3048, 16, 4334, 'up'), (3050, 16, 4342, 'up'), (3051, 16, 4341, 'up'), (3051, 16, 4342, 'up'), (3058, 17, 4357, 'up'), (3058, 17, 4358, 'up'), (3071, 16, 4358, 'up'), (3072, 17, 4358, 'up'), (3072, 18, 4358, 'up')]:
    R += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:barrel[facing={f},open=false]']
for z, c in ((4315, '붉은'), (4318, '노란'), (4321, '푸른')): R += [f'setblock 3080 6 {z} minecraft:air', f'setblock 3080 6 {z} minecraft:barrel[facing=west,open=false]{{CustomName:"{c} 배의 통"}}']
# 곁방 상자(옛 보물 그대로 + 열쇠·화물·인장을 주던 상자는 보통 보물로)
CH = [(3065, 16, 4358, 'north', '{Slot:11b,id:"minecraft:gold_nugget",count:9},{Slot:15b,id:"minecraft:cooked_cod",count:4}', '', '숨은 창고'),
      (3010, 6, 4333, 'east', '{Slot:11b,id:"minecraft:iron_ingot",count:4},{Slot:15b,id:"minecraft:torch",count:8}', '', '열쇠 방(옛 열쇠 상자)'),
      (3062, 6, 4323, 'east', '{Slot:11b,id:"minecraft:gunpowder",count:3},{Slot:13b,id:"minecraft:leather",count:4},{Slot:15b,id:"minecraft:sugar",count:3}', '', '화물 창고(옛 화물 상자)'),
      (3029, -5, 4318, 'east', '{Slot:11b,id:"minecraft:gold_nugget",count:6},{Slot:15b,id:"minecraft:emerald",count:1}', ',CustomName:"밀수꾼 상자"', '금고 앞방(옛 잠긴 상자)'),
      (3035, -5, 4338, 'north', '{Slot:11b,id:"minecraft:gold_ingot",count:6},{Slot:15b,id:"minecraft:bread",count:6}', '', '금고')]
for x, y, z, f, it, ex, n in CH: R += [f'# {n}', f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:chest[facing={f},type=single,waterlogged=false]{{Items:[{it}]{ex}}}']
for x, y, z, f, n in ((3037, -5, 4338, 'north', '금고'), (3077, -5, 4317, 'west', '가라앉은 배')):
    R += [f'# {n}', f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:chest[facing={f},type=single,waterlogged=false]{{LootTable:"minecraft:chests/simple_dungeon"}}']
# 표지(남기는 것 = 옛 글 그대로 또는 길 안내로 고친 글)
SG = [(3056, 34, 4311, 'west', ["버려진 섬", "밀수굴", "↓ 내려가는 길", ""]),
      (3052, 17, 4321, 'west', ["밀수굴 지도", "북: 선로 마당", "남: 밀수꾼 주점", "맨 끝 금고에 증표"]),
      (3041, 17, 4315, 'south', ["↑ 선로 마당", "선로 굴을 걸어", "창고와 망루로", ""]),
      (3048, 17, 4325, 'north', ["↓ 밀수꾼 주점", "지하실 계단은", "갈래 굴로", ""]),
      (3028, 12, 4300, 'east', ["막힌 길", "되돌아가라", "", ""]),
      (3035, 12, 4293, 'east', ["막힌 길", "되돌아가라", "", ""]),
      (3040, 17, 4307, 'north', ["선로 지도", "푸른 등: 화물 창고", "초록 테: 망루", "다른 길은 막혔다"]),
      (3032, 17, 4307, 'north', ["수레는 멈췄다", "선로 굴을", "걸어서 가라", ""]),
      (3012, 13, 4301, 'east', ["옛 수레 승강장", "선로를 따라", "굴이 갈린다", ""]),
      (3069, 7, 4308, 'north', ["창고 종점", "↓ 화물 창고", "", ""]),
      (3084, 13, 4292, 'west', ["막다른 망루", "온 길로", "돌아가라", ""]),
      (3084, 13, 4291, 'west', ["밀수꾼 망루", "배가 오면", "깃발로 알렸다", ""]),
      (3052, 17, 4331, 'west', ["밀수꾼 주점", "동쪽 문 너머", "숨은 창고", ""]),
      (3052, 17, 4339, 'west', ["→ 숨은 창고", "", "", ""]),
      (3040, 17, 4330, 'south', ["지하실 계단", "↓ 갈래 굴", "(2층)", ""]),
      (3066, 17, 4358, 'north', ["밀수꾼 몫", "나눠 가져라", "바닥 사다리는", "부두로 간다"]),
      (3029, 7, 4294, 'south', ["갈래 굴", "서: 낙하 방", "남: 열쇠 방", "동: 화물 창고"]),
      (3022, 7, 4306, 'north', ["↓ 열쇠 방", "술통 오르막은", "주점으로", ""]),
      (3010, 8, 4296, 'east', ["낙하 방", "밑은 깊은 물", "뛰어내리면", "3층 물웅덩이"]),
      (3010, 8, 4299, 'east', ["올라올 때는", "금고 앞방의", "돌음 계단으로", ""]),
      (3020, 8, 4295, 'west', ["밑은 깊은 물", "다치지 않는다", "", ""]),
      (3010, 7, 4332, 'east', ["열쇠 방", "녹슨 열쇠는", "이제 쓸 데 없다", ""]),
      (3010, 7, 4334, 'east', ["금고는", "맨 아래층", "갈래 굴 서쪽", "낙하 방으로"]),
      (3024, 7, 4333, 'west', ["→ 술통 오르막", "끝은 주점", "", ""]),
      (3079, 7, 4315, 'west', ["붉은 배의 통", "", "", ""]),
      (3079, 7, 4318, 'west', ["노란 배의 통", "", "", ""]),
      (3079, 7, 4321, 'west', ["푸른 배의 통", "", "", ""]),
      (3062, 8, 4321, 'east', ["화물 장부", "배마다 짐을", "나눠 실었다", ""]),
      (3062, 8, 4322, 'east', ["붉은 배", "화약 3", "가죽 2", ""]),
      (3062, 8, 4324, 'east', ["노란 배", "설탕 4", "화약 1", ""]),
      (3062, 8, 4325, 'east', ["푸른 배", "나머지 화물", "모두", ""]),
      (3062, 8, 4316, 'east', ["← 갈래 굴", "", "", ""]),
      (3040, 7, 4304, 'north', ["→ 화물 창고", "", "", ""]),
      (3066, 7, 4334, 'east', ["바다 동굴 부두", "물 밑 북쪽 굴로", "잠수하면 가라앉은", "배에 닿는다"]),
      (3066, 7, 4342, 'east', ["부두에서는", "숨이 길어진다", "", ""]),
      (3071, 7, 4328, 'south', ["↑ 화물 창고", "", "", ""]),
      (3068, 8, 4348, 'north', ["↑ 밧줄 사다리", "숨은 창고로", "", ""]),
      (3017, -4, 4306, 'north', ["→ 금고 앞방", "", "", ""]),
      (3029, -3, 4318, 'east', ["밀수꾼 상자", "", "", ""]),
      (3035, -3, 4324, 'north', ["밀수꾼 금고", "증표는", "이 안에", ""]),
      (3043, -3, 4316, 'west', ["→ 돌음 계단", "맨 위 레버로", "들머리 바닥이", "열린다"]),
      (3043, -3, 4320, 'west', ["→ 가라앉은 배", "", "", ""]),
      (3034, -4, 4338, 'north', ["보물은", "나눠 가져라", "증표는 저절로", "들어온다"]),
      (3041, 17, 4317, 'east', ["바닥 다락문", "밑에서만", "열린다", ""]),
      (3064, -3, 4320, 'east', ["← 금고 앞방", "", "", ""]),
      (3078, -4, 4328, 'north', ["솟는 물", "부두에서 잠수해", "여기로 나온다", ""])]
for x, y, z, f, m in SG:
    assert S(x, y, z).startswith('spruce_wall_sign') and f'facing={f}' in S(x, y, z), (x, y, z, S(x, y, z))
    R += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:spruce_wall_sign[facing={f},waterlogged=false]{{front_text:{{messages:{json.dumps(m, ensure_ascii=False)}}},is_waxed:1b}}']
R += ['# 옛 퍼즐 판 수레·떨어진 물건 치움',
      f'execute as @e[type=minecart,tag=bt_d7cart] on passengers run ride @s dismount', f'kill @e[type=minecart,tag=bt_d7cart]',
      f'kill @e[type=item,{V1}]', f'kill @e[type=item,{V2}]',
      'scoreboard players set #d7_dirty bt_dg 0', 'scoreboard players set #d7_idle bt_dg 0', 'scoreboard players set #d7_fresh bt_dg 1', 'scoreboard players add #d7_count bt_dg 1',
      'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 7호 밀수굴을 처음 상태로 되돌림(길찾기형)","color":"gray"}']
W('reset', R)
print('함수', sorted(p.name for p in F.iterdir()), '표지', len(SG), '되돌림 줄', len(R))
json.dump(dict(표지=[[x, y, z] for x, y, z, f, m in SG], 상자=[[c[0], c[1], c[2]] for c in CH] + [[3037, -5, 4338], [3077, -5, 4317]]), open(HERE / '남김.json', 'w', encoding='utf8'), ensure_ascii=False)
