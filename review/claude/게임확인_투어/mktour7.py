"""취합본 게임 확인 안내 투어 데이터팩 생성: datapacks/bt_tour"""
import os, json, sys, shutil
D = sys.argv[1]  # output datapack folder
# id, 번호, x, y, z, yaw, pitch, 볼 것(제목), 자세히, ★, 서바이벌 권장
P = [
 ('w1','굴1',4423,221,1898,-91,0,'유성의 폭포 ① 새 출구 → C 다리','계단을 올라 나오면 정면이 동쪽 C 다리인지(고원 위 숲이 가리는 것은 나무 단계에서 걷음)',1,0),
 ('w2','굴2',5484,223,2153,105,0,'유성의 폭포 ② 새 출구 → 다리 3','정면이 다리 3인지',1,0),
 ('w3','설A',4723,190,985,-41,0,'설산 A 오르막 (턱 계단 시작)','1칸 턱 계단을 따라 위(Y229)까지 걸어 올라 보기. 오르기 편한지',1,0),
 ('w4','설B',4753,214,1125,-17,0,'설산 B 능선 마루 턱 계단','두 길 사이 능선 마루를 따라 턱 계단',0,0),
 ('w5','설B2',4723,215,1212,90,20,'(짚으신 자리) 4723 201 1212 둘레','여기는 서쪽 절벽 면이고 남쪽은 보존한 빙벽이라 손대지 않고 위 능선 마루(설B)를 고쳤음. 원하신 곳이 이 절벽 쪽 오르막이면 ✘ + 채팅',1,0),
 ('w6','쌍1',1768,68,3852,0,-60,'보스 바닥 가운데 (위 보기)','해자 밖에서 솟은 암벽이 둘러쌈',0,0),
 ('w7','쌍2',1748,249,3792,-18,45,'서봉 정상에서 보스 바닥 쪽','여기서 보스 바닥이 보이지 않는지(정상 바위 끝 몇 칸은 남음). 보이면 ✘',1,0),
 ('w8','쌍3',1776,69,4152,180,-5,'남쪽 300블록 실루엣','두 산이 바닥까지 갈라져 있으나 V자보다 좁은 세로 틈. 괜찮은지',1,0),
 ('w9','선1',5205,73,3247,122,-15,'선인장 조형 (높이 22, 팔 2)','초록 테라코타 사와로, 세로 골 줄무늬',1,0),
 ('w10','선2',4593,67,3832,122,-15,'선인장 조형 (마른 것)','갈색 마른 선인장',0,0),
 ('w11','선3',4580,80,3453,122,10,'선인장 조형 (쓰러진 것)','',0,0),
 ('w12','악',1518,69,982,90,10,'악지 비 — 셰이더 끄고 (투어 5·6 남은 것)','[비 켜기] 뒤 K로 셰이더를 끄고 빗방울이 떨어지는지, F3의 Biome 줄이 badlands인지. 빗방울 없으면 ✔',1,0),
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
MENU = J([{'text': '\n━━ 확인 투어 7 (동굴 출구 다리 쪽·설산 턱 계단·쌍둥이산 딜각·선인장 조형) ━━\n', 'color': 'gold', 'bold': True},
          btn(f'★ {len(STAR)}곳만', 11, 'yellow', '결정이 필요한 곳만 (약 10분)'), SP,
          btn(f'전체 {len(ALL)}곳', 10, 'aqua', '모든 확인 지점 (약 15분)'), SP,
          btn('이어서', 5, 'green', '마지막으로 보던 곳으로'), SP, btn('결과 보기', 6, 'gray', '좋음/별로 개수'),
          {'text': '\n버튼이 안 보이면 채팅에 /trigger bt_t set 11 (★만) 또는 10 (전체)', 'color': 'gray'}])
w('load.mcfunction', ['scoreboard objectives add bt_t trigger', 'scoreboard objectives add bt_i dummy', 'scoreboard objectives add bt_m dummy',
                      'scoreboard objectives add bt_c dummy', 'scoreboard objectives add bt_v dummy', 'scoreboard objectives add bt_n dummy',
                      f'scoreboard players set #all bt_n {len(ALL)}', f'scoreboard players set #star bt_n {len(STAR)}'])
w('tick.mcfunction', ['scoreboard players enable @a bt_t', f'execute as @a[scores={{bt_t=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt_seen7] run function {NS}:hello'])
w('hello.mcfunction', ['tag @s add bt_seen7', f'tellraw @s {MENU}'])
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
    if pid in ('w12',): extra += [btn('비 켜기', 9, 'blue', '/weather rain'), SP, btn('비 끄기', 12, 'gray', '/weather clear'), SP]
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
json.dump([[p[0], p[1], p[7], p[9]] for p in P], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tour7_points.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('points', len(P), 'star', len(STAR))
