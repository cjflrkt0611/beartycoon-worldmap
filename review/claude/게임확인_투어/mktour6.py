"""취합본 게임 확인 안내 투어 데이터팩 생성: datapacks/bt_tour"""
import os, json, sys, shutil
D = sys.argv[1]  # output datapack folder
# id, 번호, x, y, z, yaw, pitch, 볼 것(제목), 자세히, ★, 서바이벌 권장
P = [
 ('u1','용1',1100,210,1950,180,40,'화산 남쪽 하늘에서 (용암 천 전경)','화산 남쪽을 굽이쳐 도는 용암 천이 "천" 느낌인지, 둘러싼 정도(약 2/5)가 괜찮은지',1,0),
 ('u2','용2',1420,79,1368,-18,10,'남동 분출구에서 내려오는 줄기','새 용암 줄기와 짧은 용암 폭포 3단',1,0),
 ('u3','용3',1670,67,1330,169,10,'동쪽 발치 천','폭 3–12 굽이, 현무암·흑암 둑',0,0),
 ('u4','용4',930,65,1560,-27,10,'서쪽 줄기 합류','남남서 분출구 줄기가 천에 합쳐지는 곳',0,0),
 ('u5','용5',1152,64,1780,82,10,'길 건널 자리 (다리는 구조물 단계)','남쪽 주 진입로가 용암 천 사이를 지나는 땅. 나중에 다리',0,0),
 ('u6','굴1',4384,213,1902,135,-15,'유성의 폭포 ① 새 출구 계단 (위로 보기)','사다리 대신 넓은 돌계단, 오를수록 하늘이 열리는지. 몇 칸 올라가 출구에서 고원 경치 보기',1,0),
 ('u7','굴2',5549,222,2176,-24,0,'유성의 폭포 ② 새 출구 (남동 경치)','계단 굴 끝, 열린 협곡에서 보이는 저지대 경치',1,0),
 ('u8','굴3',4362,155,1945,90,-30,'① 동굴 안쪽 사다리 (그대로 둔 곳)','위로 33칸 사다리. 벽 두께 규칙 때문에 계단으로 못 바꿈. 이것도 계단을 원하면 ✘(규칙을 풀어 다시)',1,0),
 ('u9','쌍1',1776,69,4152,180,-5,'쌍둥이산 남쪽 300블록 (두 산 사이 V자 틈)','두 산이 따로 보이는지',1,0),
 ('u10','쌍2',1797,67,3780,0,0,'보스 공간 북쪽 길','고리 벽·아치가 걷힌 보스 공간 둘레',0,0),
 ('u11','사1',5088,73,3078,90,10,'사막 선인장','모래 분지에만 불규칙하게, 모래 1칸 섬 위 선인장 없어짐',0,0),
 ('u12','절1',4880,101,1215,170,-10,'03-1 설산 계단식 턱','턱 간격·높이가 불규칙해져 등고선 띠처럼 안 보이는지',1,0),
 ('u13','절2',4831,113,1161,-27,-10,'툰드라 절벽 발치 (올려다보기)','지층 띠·돌출·낙석',0,0),
 ('u14','절3',2985,77,3680,-166,-10,'로비 고원 남쪽 절벽 발치','곧은 절벽선이 돌출·홈·낙석 산록으로',1,0),
 ('u15','절4',4288,72,1822,-80,-10,'바람 W 고원 몸체 면 (올려다보기)','가파른 기둥 모양은 그대로, 면에 지층 띠·홈·선반',1,0),
 ('u16','절5',5270,122,1482,-99,-10,'바람 NE 고원 몸체 면','같은 방식',0,0),
 ('u17','절6',5100,93,2000,180,-10,'바람 몸체 사이 저지 사면','1칸 단 반복이 굽은 사면으로',0,0),
 ('u18','악',1518,69,982,90,10,'(투어 5 남은 것) 악지 비 — 셰이더 끄고','[비 켜기] 뒤 K로 셰이더를 끄고 빗방울이 떨어지는지. F3의 Biome 줄이 badlands인지. 빗방울 없으면 ✔',1,0),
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
MENU = J([{'text': '\n━━ 확인 투어 6 (용암 천·동굴 계단 출구·쌍둥이산·선인장·절벽 사면) ━━\n', 'color': 'gold', 'bold': True},
          btn(f'★ {len(STAR)}곳만', 11, 'yellow', '결정이 필요한 곳만 (약 10분)'), SP,
          btn(f'전체 {len(ALL)}곳', 10, 'aqua', '모든 확인 지점 (약 20분)'), SP,
          btn('이어서', 5, 'green', '마지막으로 보던 곳으로'), SP, btn('결과 보기', 6, 'gray', '좋음/별로 개수'),
          {'text': '\n버튼이 안 보이면 채팅에 /trigger bt_t set 11 (★만) 또는 10 (전체)', 'color': 'gray'}])
w('load.mcfunction', ['scoreboard objectives add bt_t trigger', 'scoreboard objectives add bt_i dummy', 'scoreboard objectives add bt_m dummy',
                      'scoreboard objectives add bt_c dummy', 'scoreboard objectives add bt_v dummy', 'scoreboard objectives add bt_n dummy',
                      f'scoreboard players set #all bt_n {len(ALL)}', f'scoreboard players set #star bt_n {len(STAR)}'])
w('tick.mcfunction', ['scoreboard players enable @a bt_t', f'execute as @a[scores={{bt_t=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt_seen6] run function {NS}:hello'])
w('hello.mcfunction', ['tag @s add bt_seen6', f'tellraw @s {MENU}'])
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
    if pid in ('u18',): extra += [btn('비 켜기', 9, 'blue', '/weather rain'), SP, btn('비 끄기', 12, 'gray', '/weather clear'), SP]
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
json.dump([[p[0], p[1], p[7], p[9]] for p in P], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tour6_points.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('points', len(P), 'star', len(STAR))
