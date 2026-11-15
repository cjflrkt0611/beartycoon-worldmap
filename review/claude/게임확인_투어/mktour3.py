"""취합본 게임 확인 안내 투어 데이터팩 생성: datapacks/bt_tour"""
import os, json, sys, shutil
D = sys.argv[1]  # output datapack folder
# id, 번호, x, y, z, yaw, pitch, 볼 것(제목), 자세히, ★, 서바이벌 권장
P = [
 ('q1', '엘프1', 1400, 66, 2950, 287, 10, '엘프 숲 안', '짙은 숲 색, 바닥의 회백토·이끼 섞임과 낙엽 깔개·고사리가 자연스러운지, 지저분하지 않은지', 1, 0),
 ('q2', '엘프2', 615, 76, 2655, 259, 10, '엘프 숲 가장자리', '보통 숲에서 짙은 숲으로 풀·잎 색이 바뀌는 곳. 바닥 식물이 갑자기 끊기지 않는지', 0, 0),
 ('q3', '엘프3', 1200, 150, 1980, 0, 35, '엘프 숲 위에서', '남쪽 숲을 내려다보기. 짙은 숲(진한 색)이 네모난 판처럼 보이는지 — 나무가 네모로 심겨 있어 바닥·색이 그 모양을 따름', 1, 0),
 ('q4', '산1', 1585, 74, 3632, 8, 10, '쌍둥이산 산록 ①', '절벽 아래 바위 섞임(돌·안산암·응회암·자갈)과 발치 풀밭', 0, 0),
 ('q5', '산2', 1923, 133, 3689, 104, 10, '쌍둥이산 산록 ② 바위 비탈', '풀 비탈이 회색 바위로 바뀜. 너무 회색인지 — 별로면 "풀 더 남기기" 등 한 줄', 1, 0),
 ('q6', '산3', 1723, 172, 3743, 321, 10, '쌍둥이산 정상부', '높은 곳이 회색 바위산이 됐는지. [비 켜기]로 눈 대신 비가 오는지', 0, 0),
 ('q7', '산4', 1503, 77, 3901, 107, 10, '쌍둥이산 초원', '큰 풀·꽃밭, 초원 음악. 풀이 모자라 보이는지(목표보다 조금 낮음)', 1, 0),
 ('q8', '늪1', 874, 65, 3572, 180, 10, '늪 가장자리(늪→숲)', '예전 곧은 경계 자리. 늪에서 숲으로 바뀌는 게 자연스러운지', 1, 0),
 ('q9', '늪2', 1521, 70, 4492, 281, 10, '늪 안', '둔덕 풀·고사리. 진흙+잔디 바닥이 지저분해 보이는지(진흙을 예외로 둘지 정함)', 1, 0),
 ('q10', '늪3', 1948, 80, 4062, 0, 40, '늪 파란 난초 꽃밭', '꽃밭이 자연스러운 덩어리인지', 0, 0),
 ('q11', '연1', 1685, 66, 3020, 343, 10, '연결지대 초지', '풀·꽃, 예전 흙 판 자리가 깨끗한지', 1, 0),
 ('q12', '연2', 1175, 67, 2300, 90, 10, '시험 구역 경계', '확정된 시험 구역과 새로 칠한 곳이 이음매 없이 이어지는지', 0, 0),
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
MENU = J([{'text': '\n━━ 확인 투어 3 (05-0B1 서남: 엘프·쌍둥이산·늪) ━━\n', 'color': 'gold', 'bold': True},
          btn(f'★ {len(STAR)}곳만', 11, 'yellow', '결정이 필요한 곳만 (약 10분)'), SP,
          btn(f'전체 {len(ALL)}곳', 10, 'aqua', '모든 확인 지점 (약 20분)'), SP,
          btn('이어서', 5, 'green', '마지막으로 보던 곳으로'), SP, btn('결과 보기', 6, 'gray', '좋음/별로 개수'),
          {'text': '\n버튼이 안 보이면 채팅에 /trigger bt_t set 11 (★만) 또는 10 (전체)', 'color': 'gray'}])
w('load.mcfunction', ['scoreboard objectives add bt_t trigger', 'scoreboard objectives add bt_i dummy', 'scoreboard objectives add bt_m dummy',
                      'scoreboard objectives add bt_c dummy', 'scoreboard objectives add bt_v dummy', 'scoreboard objectives add bt_n dummy',
                      f'scoreboard players set #all bt_n {len(ALL)}', f'scoreboard players set #star bt_n {len(STAR)}'])
w('tick.mcfunction', ['scoreboard players enable @a bt_t', f'execute as @a[scores={{bt_t=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt_seen3] run function {NS}:hello'])
w('hello.mcfunction', ['tag @s add bt_seen3', f'tellraw @s {MENU}'])
w('menu.mcfunction', [f'tellraw @s {MENU}'])
w('act.mcfunction', [f'execute if score @s bt_t matches 10 run function {NS}:start_all', f'execute if score @s bt_t matches 11 run function {NS}:start_star',
                     f'execute if score @s bt_t matches 1 run function {NS}:next', f'execute if score @s bt_t matches 2 run function {NS}:prev',
                     f'execute if score @s bt_t matches 3 run function {NS}:ok', f'execute if score @s bt_t matches 4 run function {NS}:bad',
                     f'execute if score @s bt_t matches 5 run function {NS}:show', f'execute if score @s bt_t matches 6 run function {NS}:result',
                     'execute if score @s bt_t matches 7 run gamemode survival @s', 'execute if score @s bt_t matches 8 run gamemode creative @s',
                     'execute if score @s bt_t matches 9 run weather rain', 'execute if score @s bt_t matches 12 run weather clear',
                     f'execute if score @s bt_t matches 13 run function {NS}:menu', 'scoreboard players set @s bt_t 0'])
w('start_all.mcfunction', ['scoreboard players set @s bt_m 1', 'scoreboard players set @s bt_i 1', 'gamemode creative @s', 'time set day', f'function {NS}:show'])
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
  ['tellraw @s ' + J({'text': '✘ 별로로 기록. 어디가 왜 별로인지 채팅에 한 줄 적어 주시면 검토 세션이 기록에서 읽어 갑니다(예: 서1 회색이 너무 진함). 다 적었으면 [다음▶]', 'color': 'red'}),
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
    if pid == 'q6': extra += [btn('비 켜기', 9, 'blue', '/weather rain'), SP, btn('비 끄기', 12, 'gray', '/weather clear'), SP]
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
json.dump([[p[0], p[1], p[7], p[9]] for p in P], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tour3_points.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('points', len(P), 'star', len(STAR))
