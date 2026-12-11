"""16-0 게임 확인 투어 데이터팩 만들기 (review/claude/게임확인_투어/mktour10.py 꼴을 따름).
입력: points16_판독.json (judge16.py 가 정본을 읽어 설 자리로 고친 값)
출력: bt_tour16/ (데이터팩, 세계 datapacks 에는 넣지 않음 — 주 세션이 넣음), tour16_points.json (readtour16.py 용),
      review/claude/16-0_확인투어.md (목록 표)
실행: python -I -X utf8 mktour16.py"""
import os, json, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import points16 as PT
J0 = json.load(open(HERE/'points16_판독.json', encoding='utf-8'))
P = J0['자리']
# 점수판 이름(id)은 번호에 묶어 둠: 이미 설치한 판의 결과가 새 판에서도 같은 곳을 가리키게(앞 판 tour16_points.json 을 이어 씀)
_old = {}
if (HERE/'tour16_points.json').exists():
    _old = {r[1]: r[0] for r in json.load(open(HERE/'tour16_points.json', encoding='utf-8'))}
_used = set(_old.values()); _nx = max([int(v[1:]) for v in _used] + [0])
for r in P:
    if r['번호'] in _old: r['id'] = _old[r['번호']]
    else: _nx += 1; r['id'] = f'p{_nx:02d}'
D = HERE/'bt_tour16'
NS = 'bt_tour16'
T, I, M, C, V, N = 'bt16_t', 'bt16_i', 'bt16_m', 'bt16_c', 'bt16_v', 'bt16_n'   # bt_place(bt_p·bt_pt·bt_id·bt_use·bt_left)와 겹치지 않는 이름
ALL = list(range(len(P))); STAR = [i for i, p in enumerate(P) if p['별']]
GROUPS = []
for i, p in enumerate(P):
    if not GROUPS or GROUPS[-1][0] != p['묶음']: GROUPS.append([p['묶음'], i, 0])
    GROUPS[-1][2] += 1
_keep = {f.name: f.read_bytes() for f in (D/'data'/NS/'function').glob('fix_*.mcfunction')} if D.exists() else {}   # 붙임 함수는 지킴
if D.exists(): shutil.rmtree(D)   # 이 스크립트가 만든 폴더만 다시 만듦
fn = D/'data'/NS/'function'; (fn/'p').mkdir(parents=True); (D/'data'/'minecraft'/'tags'/'function').mkdir(parents=True)
for _n, _b in _keep.items(): (fn/_n).write_bytes(_b)
def w(path, lines):
    p = fn/path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
json.dump({'pack': {'description': 'BearTycoon 16-0 게임 확인 투어 (가운데 들 소재·빈터·길·화산·마을길·섬·나무섬흙·고원 밑)', 'min_format': [107, 1], 'max_format': [107, 1]}},
          open(D/'pack.mcmeta', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({'values': [f'{NS}:load']}, open(D/'data'/'minecraft'/'tags'/'function'/'load.json', 'w'))
json.dump({'values': [f'{NS}:tick']}, open(D/'data'/'minecraft'/'tags'/'function'/'tick.json', 'w'))
J = lambda o: json.dumps(o, ensure_ascii=False)
def btn(label, val, color, hover):
    return {'text': f'[{label}]', 'color': color, 'bold': True, 'click_event': {'action': 'run_command', 'command': f'/trigger {T} set {val}'}, 'hover_event': {'action': 'show_text', 'value': hover}}
SP = {'text': ' '}
GB = []
for g, (name, start, cnt) in enumerate(GROUPS):
    GB += [btn(f'{name} {cnt}', 20 + g, 'white', f'{name}의 첫 곳부터 (전체 순서로 이어짐)'), SP]
MENU = J([{'text': f'\n━━ 16-0 확인 투어 ({len(ALL)}곳) ━━\n', 'color': 'gold', 'bold': True},
          btn(f'★ {len(STAR)}곳만', 11, 'yellow', '꼭 볼 곳만'), SP, btn(f'전체 {len(ALL)}곳', 10, 'aqua', '모든 확인 지점'), SP,
          btn('이어서', 5, 'green', '마지막으로 보던 곳으로'), SP, btn('결과 보기', 6, 'gray', '좋음/별로 개수'),
          {'text': '\n묶음부터: ', 'color': 'gray'}] + GB +
         [{'text': f'\n버튼이 안 보이면 채팅에 /trigger {T} set 11 (★만) 또는 10 (전체)', 'color': 'gray'}])
w('load.mcfunction', [f'scoreboard objectives add {T} trigger', f'scoreboard objectives add {I} dummy', f'scoreboard objectives add {M} dummy',
                      f'scoreboard objectives add {C} dummy', f'scoreboard objectives add {V} dummy', f'scoreboard objectives add {N} dummy',
                      f'scoreboard players set #all {N} {len(ALL)}', f'scoreboard players set #star {N} {len(STAR)}',
                      f'scoreboard players add #loot_a {N} 0', f'scoreboard players add #loot_d {N} 0'])
w('tick.mcfunction', [f'scoreboard players enable @a {T}', f'execute as @a[scores={{{T}=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt16_seen] run function {NS}:hello'])
w('hello.mcfunction', ['tag @s add bt16_seen', f'tellraw @s {MENU}'])
w('menu.mcfunction', [f'tellraw @s {MENU}'])
act = [f'execute if score @s {T} matches 10 run function {NS}:start_all', f'execute if score @s {T} matches 11 run function {NS}:start_star',
       f'execute if score @s {T} matches 1 run function {NS}:next', f'execute if score @s {T} matches 2 run function {NS}:prev',
       f'execute if score @s {T} matches 3 run function {NS}:ok', f'execute if score @s {T} matches 4 run function {NS}:bad',
       f'execute if score @s {T} matches 5 run function {NS}:show', f'execute if score @s {T} matches 6 run function {NS}:result',
       f'execute if score @s {T} matches 7 run gamemode survival @s', f'execute if score @s {T} matches 8 run gamemode creative @s',
       f'execute if score @s {T} matches 13 run function {NS}:menu',
       f'execute if score @s {T} matches 15 run time set minecraft:midnight', f'execute if score @s {T} matches 16 run time set minecraft:day',
       f'execute if score @s {T} matches 17 run function {NS}:loot_a_go', f'execute if score @s {T} matches 18 run function {NS}:loot_d_go']
for g, (name, start, cnt) in enumerate(GROUPS):
    act.append(f'execute if score @s {T} matches {20 + g} run function {NS}:start_g{g}')
    w(f'start_g{g}.mcfunction', [f'scoreboard players set @s {M} 1', f'scoreboard players set @s {I} {start + 1}', 'gamemode creative @s', 'time set minecraft:day', f'function {NS}:show'])
act.append(f'scoreboard players set @s {T} 0')
w('act.mcfunction', act)
w('start_all.mcfunction', [f'scoreboard players set @s {M} 1', f'scoreboard players set @s {I} 1', 'gamemode creative @s', 'time set minecraft:day', f'function {NS}:show'])
w('start_star.mcfunction', [f'scoreboard players set @s {M} 2', f'scoreboard players set @s {I} 1', 'gamemode creative @s', 'time set minecraft:day', f'function {NS}:show'])
w('next.mcfunction', [f'scoreboard players add @s {I} 1',
                      f'execute if score @s {M} matches 1 if score @s {I} > #all {N} run return run function {NS}:done',
                      f'execute if score @s {M} matches 2 if score @s {I} > #star {N} run return run function {NS}:done', f'function {NS}:show'])
w('prev.mcfunction', [f'scoreboard players remove @s {I} 1', f'execute if score @s {I} matches ..0 run scoreboard players set @s {I} 1', f'function {NS}:show'])
w('done.mcfunction', [f'execute if score @s {M} matches 1 run scoreboard players operation @s {I} = #all {N}', f'execute if score @s {M} matches 2 run scoreboard players operation @s {I} = #star {N}',
                      'title @s title {"text":"투어 끝","color":"gold"}',
                      'tellraw @s ' + J([{'text': '\n투어 끝! 결과는 이 세계에 저장됐습니다. 게임을 닫고 주 세션에 "투어 끝났어"라고 알려 주세요.\n', 'color': 'gold'}, btn('결과 보기', 6, 'gray', '좋음/별로 개수'), SP, btn('처음 메뉴', 13, 'aqua', '메뉴')])])
w('show.mcfunction', [f'execute unless score @s {M} matches 1..2 run return run function {NS}:menu',
                      f'execute if score @s {M} matches 1 run function {NS}:seq_all', f'execute if score @s {M} matches 2 run function {NS}:seq_star'])
w('seq_all.mcfunction', [f'execute if score @s {I} matches {k + 1} run function {NS}:p/{P[i]["id"]}' for k, i in enumerate(ALL)])
w('seq_star.mcfunction', [f'execute if score @s {I} matches {k + 1} run function {NS}:p/{P[i]["id"]}' for k, i in enumerate(STAR)])
w('ok.mcfunction', [f'execute if score @s {C} matches {i + 1} run scoreboard players set {P[i]["id"]} {V} 1' for i in range(len(P))] +
  ['playsound minecraft:entity.experience_orb.pickup master @s', f'function {NS}:next'])
w('bad.mcfunction', [f'execute if score @s {C} matches {i + 1} run scoreboard players set {P[i]["id"]} {V} 2' for i in range(len(P))] +
  ['tellraw @s ' + J({'text': '✘ 별로로 기록. 어디가 왜 별로인지 채팅에 한 줄 적어 주시면 주 세션이 기록에서 읽어 갑니다(예: 밑B1 울타리가 너무 높음). 다 적었으면 [다음▶]', 'color': 'red'}),
   'tellraw @s ' + J([btn('다음 ▶', 1, 'aqua', '다음 지점')])])
res = ['tellraw @s {"text":"── 결과 (✔ 좋음 / ✘ 별로 / · 아직) ──","color":"gold"}']
for p in P:
    star = '★' if p['별'] else ''
    res += [f'execute if score {p["id"]} {V} matches 1 run tellraw @s ' + J({'text': f'✔ {p["번호"]}{star} {p["볼것"]}', 'color': 'green'}),
            f'execute if score {p["id"]} {V} matches 2 run tellraw @s ' + J({'text': f'✘ {p["번호"]}{star} {p["볼것"]}', 'color': 'red'})]
w('result.mcfunction', res)

# ── 보물 상자 (설계시안/고원밑A_보상.mcfunction · 고원밑D_보상.mcfunction 과 같은 명령. 한 번만, 칸이 읽혀 있을 때만, 상자 블록이 있을 때만)
for k, key in (('a', 'A'), ('d', 'D')):
    x, y, z, st = PT.CHESTS[key]
    flag = f'#loot_{k} {N}'
    w(f'loot_{k}.mcfunction', [
        f'# 고원 밑 {key} 상자에 던전 보물 목록 붙이기 (원본: CLI작업장/Editing/16-0/설계시안/고원밑{key}_보상.mcfunction)',
        f'execute if score {flag} matches 1 run return 0',
        f'scoreboard players add #try_{k} {N} 1',
        f'execute unless loaded {x} {y} {z} if score #try_{k} {N} matches ..30 run return run schedule function {NS}:loot_{k} 20t replace',
        f'execute unless loaded {x} {y} {z} run return 0',
        f'execute unless block {x} {y} {z} minecraft:chest run return run tellraw @a ' + J({'text': f'[투어] 고원 밑 {key} 상자 자리({x} {y} {z})에 상자가 없어 보물을 붙이지 않았습니다. 주 세션에 알려 주세요.', 'color': 'red'}),
        f'setblock {x} {y} {z} air replace',
        f'setblock {x} {y} {z} {st}{{LootTable:"minecraft:chests/simple_dungeon"}} replace',
        f'scoreboard players set {flag} 1',
        'tellraw @a ' + J({'text': f'[투어] 고원 밑 {key} 상자({x} {y} {z})에 던전 보물 목록을 붙였습니다(처음 열 때 채워짐).', 'color': 'gold'})])
    w(f'loot_{k}_go.mcfunction', [f'scoreboard players set #try_{k} {N} 0', f'schedule function {NS}:loot_{k} 40t replace'])
w('loot_all.mcfunction', [f'function {NS}:loot_a', f'function {NS}:loot_d'])

NIGHT = {i for i, p in enumerate(P) if 'night' in p['표식']}
NEAR_NIGHT = set()
for seq in (ALL, STAR):
    for k, i in enumerate(seq):
        if i in NIGHT: NEAR_NIGHT |= {seq[j] for j in (k - 1, k + 1) if 0 <= j < len(seq) and seq[j] not in NIGHT}
for i, p in enumerate(P):
    num, x, y, z, yaw, pitch, title, desc = p['번호'], p['x'], p['y'], p['z'], p['yaw'], p['pitch'], p['볼것'], p['자세히']
    fl = set(p['표식']); star = p['별']
    m = f'{num}{" ★" if star else ""}'
    extra = []
    if 'night' in fl: extra += [btn('밤으로', 15, 'dark_purple', '/time set minecraft:midnight'), SP, btn('낮으로', 16, 'yellow', '/time set minecraft:day'), SP]
    if 'lootA' in fl: extra += [btn('A 보물 다시 확인', 17, 'gold', '상자에 보물 목록이 없으면 붙임(한 번만)'), SP]
    if 'lootD' in fl: extra += [btn('D 보물 다시 확인', 18, 'gold', '상자에 보물 목록이 없으면 붙임(한 번만)'), SP]
    lines = [f'scoreboard players set @s {C} {i + 1}', f'tp @s {x} {y} {z} {yaw} {pitch}']
    if 'night' in fl: lines.append('time set minecraft:midnight')   # 26.2 는 시각 이름이 time_marker(data/minecraft/timeline/day.json)
    elif i in NEAR_NIGHT: lines.append('time set minecraft:day')
    if 'lootA' in fl: lines.append(f'function {NS}:loot_a_go')
    if 'lootD' in fl: lines.append(f'function {NS}:loot_d_go')
    lines += ['title @s times 5 60 15', 'title @s title ' + J({'text': m, 'color': 'gold' if star else 'white', 'bold': True}),
              'title @s subtitle ' + J({'text': title, 'color': 'yellow'}),
              'tellraw @s ' + J([{'text': f'\n▶ {m}  {title}', 'color': 'gold' if star else 'white', 'bold': True},
                                 {'text': f'  ({x} {y} {z})  [{p["묶음"]}]\n', 'color': 'gray'}, {'text': desc + '\n', 'color': 'white'},
                                 btn('◀ 이전', 2, 'gray', '이전 지점'), SP, btn('다시', 5, 'gray', '이 지점으로 다시 이동'), SP,
                                 btn('✔ 좋음', 3, 'green', '좋음으로 기록하고 다음으로'), SP, btn('✘ 별로', 4, 'red', '별로로 기록 (이유는 채팅에)'), SP,
                                 btn('다음 ▶', 1, 'aqua', '기록 없이 다음으로'), SP] + extra + [btn('메뉴', 13, 'dark_gray', '처음 메뉴')]),
              f'execute if score @s {M} matches 1 run title @s actionbar ' + J([{'text': f'{num}  ', 'color': 'gold'}, {'score': {'name': '@s', 'objective': I}}, {'text': f' / {len(ALL)}  (전체)'}]),
              f'execute if score @s {M} matches 2 run title @s actionbar ' + J([{'text': f'{num}  ', 'color': 'gold'}, {'score': {'name': '@s', 'objective': I}}, {'text': f' / {len(STAR)}  (★만)'}])]
    w(f'p/{p["id"]}.mcfunction', lines)
json.dump([[p['id'], p['번호'], p['볼것'], p['별']] for p in P], open(HERE/'tour16_points.json', 'w', encoding='utf-8'), ensure_ascii=False)

# ── 목록 표
MD = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\16-0_확인투어.md')
fixed = [p for p in P if p['판독'] != '그대로']
L_ = [f'# 16-0 게임 확인 투어 ({len(P)}곳, ★ {len(STAR)}곳)', '',
      '아직 게임에서 안 본 곳을 /tp 목록 하나로 묶었습니다. 정본 `BearTycoon_W07_건축배치`를 읽어 모든 자리를 판독했습니다.',
      '- 12/11 오후 추가: 쌍둥이정리(동봉 동사면·화산 15번 균열·흙길 조각)·동쪽정리(계단 줄·북쪽 가지 계단·동해안 만 A·B·C, 곶 A·B)·숲과빈들(고원 밑 숲·빈3·빈4)·늪 장대 마을(16:06 씀)·늪 개선(물길·숲·보정) 묶음. 전체를 늪 개선 쓰기 뒤 정본으로 다시 판독함.',
      '- 점수판 이름(p01…)은 곳 번호에 묶여 있어, 이미 설치한 판에서 누른 ✔/✘가 새 판에서도 같은 곳에 남는다(오후 추가 곳은 p105부터, 늪 개선은 p114부터). 단 보던 순서(이어서)는 묶음에 곳이 끼어 한두 칸 밀릴 수 있다.',
      '- 판독 기준: 발밑 고체(물·용암·거미줄·울타리 위 아님), 발·머리 두 칸이 비었거나 몸이 지나가는 풀·꽃잎 따위, 물·용암·물 잠김 아님.',
      f'- 판독 결과: {len(P)}곳 중 **{len(P) - len(fixed)}곳 그대로, {len(fixed)}곳 가까운 설 자리로 고침**, 못 찾음 {sum(1 for p in P if p["판독"].startswith("설 자리 못"))}.',
      '- 방향은 마인크래프트 기준(F3 yaw: 0=남, 90=서, 180=북, −90=동; pitch 양수=아래).', '',
      '## 쓰는 법', '',
      '1. 데이터팩 `CLI작업장/Editing/16-0/투어/bt_tour16/`을 세계 `BearTycoon_W07_건축배치/datapacks/`에 넣는다(주 세션이 넣음, 게임 꺼진 채로).',
      '2. 세계에 들어가면 채팅에 메뉴가 뜬다. [★ 만] 또는 [전체], 또는 묶음 버튼으로 시작. 시작하면 크리에이티브·낮으로 바뀐다.',
      '3. 곳마다 [✔ 좋음] / [✘ 별로](이유는 채팅에 한 줄) / [다음 ▶]. 결과는 세계 점수판에 남는다.',
      f'4. 버튼이 안 보이면 `/trigger bt16_t set 11`(★만) · `10`(전체) · `5`(이어서) · `6`(결과).',
      '5. 끝나면 게임을 닫고 `python -I -X utf8 "C:\\Users\\처리\\Desktop\\베어타이쿤 월드맵\\CLI작업장\\Editing\\16-0\\투어\\readtour16.py"`로 결과·채팅·보물 상자 상태를 읽는다.', '',
      '**보물 상자**: 고원 밑 A 여왕 상자(5398 78 2561)와 D 고치 방 상자(4751 122 1925)는 그 근처 곳(밑A1·밑A2·밑D2·밑D3)에 도착하면 데이터팩이 2초 뒤 한 번만 던전 보물 목록을 붙인다(칸이 읽혀 있고 상자가 있을 때만, 이미 붙였으면 안 함). 손으로 돌릴 것 없음. 수동: `/function bt_tour16:loot_all`.',
      '**밤 곳**: 나1·나2(고목 조명)·늪7(집 6 안)은 도착하면 밤(`time set minecraft:midnight`)으로 바뀌고, 앞뒤 곳에서 낮(`minecraft:day`)으로 돌아온다. 곳마다 [밤으로]/[낮으로] 버튼도 있다.', '']
for name, start, cnt in GROUPS:
    L_ += [f'## {name} ({cnt}곳)', '', '| 번호 | ★ | 이름(볼 곳) | /tp | 볼 것 | 판독 |', '|---|---|---|---|---|---|']
    for p in P[start:start + cnt]:
        jd = '그대로' if p['판독'] == '그대로' else p['판독'].replace('고침: ', '고침 · ')
        if p.get('경고'): jd += f' · {p["경고"]}'
        L_.append(f'| {p["번호"]} | {"★" if p["별"] else ""} | {p["볼것"]} | `/tp @s {p["x"]} {p["y"]} {p["z"]} {p["yaw"]} {p["pitch"]}` | {p["자세히"]} | {jd} (발밑 {p["발밑"]}) |')
    L_.append('')
L_ += ['## 판독으로 고친 자리', '', '| 번호 | 원래 | 고친 자리 | 까닭 |', '|---|---|---|---|']
for p in fixed:
    o = p['원래']; L_.append(f'| {p["번호"]} | {o[0]} {o[1]} {o[2]} | {p["x"]} {p["y"]} {p["z"]} | {p["판독"].split("→")[0].replace("고침: 원래 ", "").strip()} |')
L_ += ['', '## 보물 명령 문법 확인 (설치된 26.2 게임 jar 를 zip 으로 읽음, 압축 풀지 않음)', '',
       '대상: `CLI작업장/Editing/16-0/설계시안/고원밑A_보상.mcfunction` 3줄, `고원밑D_보상.mcfunction` 3줄 — **고칠 것 없음**(`_보상_26` 판은 만들지 않음).', '',
       '| 확인 | 근거 | 결과 |', '|---|---|---|',
       '| (a) 보물 목록 파일 | `%APPDATA%/.minecraft/versions/26.2/26.2.jar`(Fabric 0.20.1 판 jar 도 같은 크기 39,193,383바이트) 안 `data/minecraft/loot_table/chests/simple_dungeon.json`(7,144바이트). 폴더는 `loot_table/` 1,382개, `loot_tables/` 0개. `version.json`: 26.2, data pack 107.1 | 있음 |',
       '| (b) 상자 NBT 키 | `net/minecraft/world/RandomizableContainer.class`·`RandomizableContainerBlockEntity.class` 상수 문자열에 `LootTable`·`LootTableSeed`, `ChestBlockEntity.class` 가 `tryLoadLootTable` 호출(26.2 jar 는 난독화 없음) | 지금도 `LootTable` |',
       '| (c) setblock 블록 상태 뒤 `{…}` | `commands/arguments/blocks/BlockStateParser.class`: `SYNTAX_START_NBT`·`readNbt`·`allowNbt`, `BlockInput.class`: `loadWithComponents`, `SetBlockCommand.class` 모드 `destroy`·`keep`·`replace`·`strict` | 맞음 |',
       '| 실제로 돈 흔적 | `command_history.txt` 두 곳·로그에 setblock+NBT 없음. 대신 `time set minecraft:day` 꼴은 사용자가 26.2에서 친 기록 있음 | 게임 실행 흔적은 없음(미확인) |',
       '| 지금 정본 | 두 자리 모두 `chest[...]` 블록, 블록 엔티티 없음(readtour16.py 로 읽음) | 공기로 비운 뒤 놓는 순서가 맞음 |', '',
       '참고: 26.2 의 `/time` 은 `day`·`midnight` 같은 이름이 time_marker(`data/minecraft/timeline/day.json`)로 바뀌어 `time query daytime` 이 없다. 이 투어는 `time set minecraft:day`/`minecraft:midnight` 만 쓴다(예전 투어 10의 `time set day` 는 이번엔 쓰지 않음).']
L_ += ['', '## 근거 (곳마다 가져온 보고서)', '', '| 번호 | 근거 |', '|---|---|'] + [f'| {p["번호"]} | `{p["근거"]}` |' for p in P]
MD.write_text('\n'.join(L_) + '\n', encoding='utf-8')
print('곳', len(P), '★', len(STAR), '고침', len(fixed), '묶음', [(g[0], g[2]) for g in GROUPS])
print('함수 파일', sum(1 for _ in fn.rglob('*.mcfunction')))
