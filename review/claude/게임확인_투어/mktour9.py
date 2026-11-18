"""취합본 게임 확인 안내 투어 데이터팩 생성: datapacks/bt_tour"""
import os, json, sys, shutil
D = sys.argv[1]  # output datapack folder
# id, 번호, x, y, z, yaw, pitch, 볼 것(제목), 자세히, ★, 서바이벌 권장
P = [
 ("y1", "이1", 2140, 94, 1300, 90, 10, "황혼 숲 서쪽 테두리 (예전 이음매)", "거친 숲 바닥이 서쪽 매끈한 땅으로 갑자기 바뀌던 곧은 선 → 서서히 섞임", 1, 0),
 ("y2", "이2", 3560, 100, 1330, 180, 10, "툰드라 남쪽 테두리", "툰드라 거친 땅과 아래 매끈한 땅 사이 곧은 경계가 섞였는지", 1, 0),
 ("y3", "이3", 1330, 72, 3700, -90, 10, "쌍둥이산·늪 서쪽 테두리", "곧은 단차·질감 경계", 0, 0),
 ("y4", "이4", 3900, 83, 2600, 90, 10, "로비 동쪽 테두리", "로비와 동쪽 연결지대 사이", 0, 0),
 ("y5", "온1", 985, 68, 640, 180, 25, "온천1 (6단)", "웅덩이가 위로 3단 더 생김(수면 89·83·77·71·67·64). 단 사이 짧은 폭포", 1, 0),
 ("y6", "온2", 1370, 69, 1390, 180, 25, "온천2 (5–6단)", "기존 3단 + 위 3단, 물 면적 약 4배", 1, 0),
 ("y7", "온3", 860, 71, 1460, 180, 25, "온천3 (5단)", "기존 3단 + 위 2단", 0, 0),
 ("y8", "호1", 3740, 140, 1560, 0, 50, "본류 발원 호수 (하늘에서)", "수면 약 4.9만 칸, 폐허 섬·작은 섬, 윤곽이 자연스러운지", 1, 0),
 ("y9", "호2", 3620, 75, 1620, 60, 5, "호수 서쪽 물가", "물가 모래·자갈, 완만한 비탈", 0, 0),
 ("y10", "호3", 3725, 87, 1545, 0, 5, "폐허 섬 (호수 가운데)", "이끼 석벽 폐허가 섬으로 남음", 0, 0),
 ("y11", "호4", 3760, 77, 1700, -30, 20, "호수 출구 → 본류 여울", "Y76 → 73 → 70 → 67 → 64 → 본류 62로 내려가는 단과 폭포", 1, 0),
 ("y12", "악", 1518, 69, 982, 90, 10, "화산 비 (투어 8 확정 확인용)", "", 0, 0),
]
ALL = list(range(len(P))); STAR = [i for i, p in enumerate(P) if p[9]]
NS = 'bt_tour'
if os.path.exists(D): shutil.rmtree(D)
fn = os.path.join(D, 'data', NS, 'function'); os.makedirs(os.path.join(fn, 'p')); os.makedirs(os.path.join(D, 'data', 'minecraft', 'tags', 'function'))
def w(path, lines):
    p = os.path.join(fn, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
json.dump({'pack': {'description': 'BearTycoon 취합본 게임 확인 안내 투어', 'min_format': [107, 1], 'max_format': [107, 1]}}, open(os.path.join(D, 'pack.mcmeta'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({'values': [f'{NS}:load']}, open(os.path.join(D, 'data', 'minecraft', 'tags', 'function', 'load.json'), 'w'))
json.dump({'values': [f'{NS}:tick']}, open(os.path.join(D, 'data', 'minecraft', 'tags', 'function', 'tick.json'), 'w'))
J = lambda o: json.dumps(o, ensure_ascii=False)
def btn(label, val, color, hover):
    return {'text': f'[{label}]', 'color': color, 'bold': True, 'click_event': {'action': 'run_command', 'command': f'/trigger bt_t set {val}'}, 'hover_event': {'action': 'show_text', 'value': hover}}
SP = {'text': ' '}
MENU = J([{'text': '\n━━ 확인 투어 9 (맵 이음매 정리·화산 온천·본류 발원 호수) ━━\n', 'color': 'gold', 'bold': True},
          btn(f'★ {len(STAR)}곳만', 11, 'yellow', '결정이 필요한 곳만 (약 10분)'), SP,
          btn(f'전체 {len(ALL)}곳', 10, 'aqua', '모든 확인 지점 (약 10분)'), SP,
          btn('이어서', 5, 'green', '마지막으로 보던 곳으로'), SP, btn('결과 보기', 6, 'gray', '좋음/별로 개수'),
          {'text': '\n버튼이 안 보이면 채팅에 /trigger bt_t set 11 (★만) 또는 10 (전체)', 'color': 'gray'}])
w('load.mcfunction', ['scoreboard objectives add bt_t trigger', 'scoreboard objectives add bt_i dummy', 'scoreboard objectives add bt_m dummy',
                      'scoreboard objectives add bt_c dummy', 'scoreboard objectives add bt_v dummy', 'scoreboard objectives add bt_n dummy',
                      f'scoreboard players set #all bt_n {len(ALL)}', f'scoreboard players set #star bt_n {len(STAR)}'])
w('tick.mcfunction', ['scoreboard players enable @a bt_t', f'execute as @a[scores={{bt_t=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt_seen9] run function {NS}:hello'])
w('hello.mcfunction', ['tag @s add bt_seen9', f'tellraw @s {MENU}'])
w('menu.mcfunction', [f'tellraw @s {MENU}'])
w('act.mcfunction', [f'execute if score @s bt_t matches 10 run function {NS}:start_all', f'execute if score @s bt_t matches 11 run function {NS}:start_star',
                     f'execute if score @s bt_t matches 1 run function {NS}:next', f'execute if score @s bt_t matches 2 run function {NS}:prev',
                     f'execute if score @s bt_t matches 3 run function {NS}:ok', f'execute if score @s bt_t matches 4 run function {NS}:bad',
                     f'execute if score @s bt_t matches 5 run function {NS}:show', f'execute if score @s bt_t matches 6 run function {NS}:result',
                     'execute if score @s bt_t matches 7 run gamemode survival @s', 'execute if score @s bt_t matches 8 run gamemode creative @s',
                     'execute if score @s bt_t matches 9 run weather rain', 'execute if score @s bt_t matches 12 run weather clear',
                     f'execute if score @s bt_t matches 13 run function {NS}:menu', f'execute if score @s bt_t matches 14 run function {NS}:start_r15', 'scoreboard players set @s bt_t 0'])
w('start_all.mcfunction', ['scoreboard players set @s bt_m 1', 'scoreboard players set @s bt_i 1', 'gamemode creative @s', 'time set day', f'function {NS}:show'])
w('start_r15.mcfunction', ['scoreboard players set @s bt_m 1', 'scoreboard players set @s bt_i 15', 'gamemode creative @s', 'time set day', f'function {NS}:show'])
w('start_star.mcfunction', ['scoreboard players set @s bt_m 2', 'scoreboard players set @s bt_i 1', 'gamemode creative @s', 'time set day', f'function {NS}:show'])
w('next.mcfunction', ['scoreboard players add @s bt_i 1',
                      f'execute if score @s bt_m matches 1 if score @s bt_i > #all bt_n run return run function {NS}:done',
                      f'execute if score @s bt_m matches 2 if score @s bt_i > #star bt_n run return run function {NS}:done', f'function {NS}:show'])
w('prev.mcfunction', ['scoreboard players remove @s bt_i 1', 'execute if score @s bt_i matches ..0 run scoreboard players set @s bt_i 1', f'function {NS}:show'])
w('done.mcfunction', ['execute if score @s bt_m matches 1 run scoreboard players operation @s bt_i = #all bt_n', 'execute if score @s bt_m matches 2 run scoreboard players operation @s bt_i = #star bt_n',
                      'title @s title {"text":"투어 끝","color":"gold"}',
                      'tellraw @s ' + J([{'text': '\n투어 끝! 결과는 이 세계에 저장됐습니다. 게임을 닫고 검토 세션에 "투어 끝났어"라고 알려 주세요.\n', 'color': 'gold'}, btn('결과 보기', 6, 'gray', '좋음/별로 개수'), SP, btn('처음 메뉴', 13, 'aqua', '메뉴')])])
w('show.mcfunction', ['execute unless score @s bt_m matches 1..2 run return run function ' + f'{NS}:menu',
                      f'execute if score @s bt_m matches 1 run function {NS}:seq_all', f'execute if score @s bt_m matches 2 run function {NS}:seq_star'])
w('seq_all.mcfunction', [f'execute if score @s bt_i matches {k + 1} run function {NS}:p/{P[i][0]}' for k, i in enumerate(ALL)])
w('seq_star.mcfunction', [f'execute if score @s bt_i matches {k + 1} run function {NS}:p/{P[i][0]}' for k, i in enumerate(STAR)])
w('ok.mcfunction', [f'execute if score @s bt_c matches {i + 1} run scoreboard players set {P[i][0]} bt_v 1' for i in range(len(P))] +
  ['playsound minecraft:entity.experience_orb.pickup master @s', f'function {NS}:next'])
w('bad.mcfunction', [f'execute if score @s bt_c matches {i + 1} run scoreboard players set {P[i][0]} bt_v 2' for i in range(len(P))] +
  ['tellraw @s ' + J({'text': '✘ 별로로 기록. 어디가 왜 별로인지 채팅에 한 줄 적어 주시면 검토 세션이 기록에서 읽어 갑니다(예: 동1 너무 휑함). 다 적었으면 [다음▶]', 'color': 'red'}),
   'tellraw @s ' + J([btn('다음 ▶', 1, 'aqua', '다음 지점')])])
res = ['tellraw @s {"text":"── 결과 (✔ 좋음 / ✘ 별로 / · 아직) ──","color":"gold"}']
for i, p in enumerate(P):
    star = '★' if p[9] else ''
    res += [f'execute if score {p[0]} bt_v matches 1 run tellraw @s ' + J({'text': f'✔ {p[1]}{star} {p[7]}', 'color': 'green'}),
            f'execute if score {p[0]} bt_v matches 2 run tellraw @s ' + J({'text': f'✘ {p[1]}{star} {p[7]}', 'color': 'red'})]
w('result.mcfunction', res)
for i, (pid, num, x, y, z, yaw, pitch, title, desc, star, surv) in enumerate(P):
    m = f'{num}{" ★" if star else ""}'
    tp = f'tp @s {x} {y} {z}' + (f' {yaw} {pitch}' if yaw is not None else '')
    extra = []
    if surv: extra += [btn('서바이벌로', 7, 'red', '낙하 피해 확인용'), SP]
    if pid in ('y12',): extra += [btn('비 켜기', 9, 'blue', '/weather rain'), SP, btn('비 끄기', 12, 'gray', '/weather clear'), SP]
    lines = [f'scoreboard players set @s bt_c {i + 1}', tp,
             'title @s times 5 60 15', 'title @s title ' + J({'text': m, 'color': 'gold' if star else 'white', 'bold': True}),
             'title @s subtitle ' + J({'text': title, 'color': 'yellow'}),
             'tellraw @s ' + J([{'text': f'\n▶ {m}  {title}', 'color': 'gold' if star else 'white', 'bold': True},
                                {'text': f'  ({x} {y} {z})\n', 'color': 'gray'}, {'text': desc + '\n', 'color': 'white'},
                                btn('◀ 이전', 2, 'gray', '이전 지점'), SP, btn('다시', 5, 'gray', '이 지점으로 다시 이동'), SP,
                                btn('✔ 좋음', 3, 'green', '좋음으로 기록하고 다음으로'), SP, btn('✘ 별로', 4, 'red', '별로로 기록 (이유는 채팅에)'), SP,
                                btn('다음 ▶', 1, 'aqua', '기록 없이 다음으로'), SP] + extra + [btn('크리에이티브', 8, 'dark_gray', '크리에이티브로')]),
             'execute if score @s bt_m matches 1 run title @s actionbar ' + J([{'text': f'{num}  ', 'color': 'gold'}, {'score': {'name': '@s', 'objective': 'bt_i'}}, {'text': f' / {len(ALL)}  (전체)'}]),
             'execute if score @s bt_m matches 2 run title @s actionbar ' + J([{'text': f'{num}  ', 'color': 'gold'}, {'score': {'name': '@s', 'objective': 'bt_i'}}, {'text': f' / {len(STAR)}  (★만)'}])]
    w(f'p/{pid}.mcfunction', lines)
json.dump([[p[0], p[1], p[7], p[9]] for p in P], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tour9_points.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('points', len(P), 'star', len(STAR))
