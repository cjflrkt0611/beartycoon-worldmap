"""취합본 게임 확인 안내 투어 데이터팩 생성: datapacks/bt_tour"""
import os, json, sys, shutil
D = sys.argv[1]  # output datapack folder
# id, 번호, x, y, z, yaw, pitch, 볼 것(제목), 자세히, ★, 서바이벌 권장
P = [
 ('w1', '서1', 264, 71, 1624, 54, 0, '창백한 정원 회색 정도', '화산 쪽 접경. 풀·잎이 회색빛인데 과한지 적당한지', 1, 0),
 ('w2', '서2', 1632, 92, 1888, 270, 0, '화산 가문비 군락', '참나무 대신 화산 가문비가 자연스럽게 섞였는지', 0, 0),
 ('w3', '서3', 1421, 92, 2100, 90, 15, '길 옆 비탈 바위 띠', '비탈에 가늘고 곧은 바위 띠가 없는지', 0, 0),
 ('w4', '서4', 1847, 67, 2713, 276, 0, '축소형 엘프 나무', '엘프 짙은참나무를 1/2·1/3로 줄인 군락 모양이 어색하지 않은지', 1, 0),
 ('w5', '서5', 2164, 81, 2612, 101, 0, '평원→숲 풀색 경계', '풀색 경계에 반점이 없는지', 0, 0),
 ('w6', '서6', 993, 70, 3678, 0, 0, '늪 쪽 엘프 짙은참나무', '자작·참나무 대신 짙은참나무 군락', 0, 0),
 ('w7', '서7', 824, 71, 3628, 354, 0, '늪→숲 연못 물색', '연못 물색·풀색이 바뀌는 것이 자연스러운지', 1, 0),
 ('w8', '서8', 1248, 73, 4000, 0, 0, '넓어진 진흙밭', '가장자리가 둥근 도형처럼 보이지 않는지', 1, 0),
 ('w9', '서9', 1150, 66, 3905, 0, 20, '진흙 조각의 둥근 혹', '사다리꼴 진흙 조각에 붙은 둥근 혹이 거슬리는지', 0, 0),
 ('b1', '바1', 1880, 70, 2630, 0, 10, '반원 흙 자리 청소', '반원 모양 흙이 사라지고 풀·꽃 무리가 자연스러운지', 1, 0),
 ('b2', '바2', 1850, 67, 2710, 243, 10, '풀·꽃 흐름형 무리', '풀·고사리가 흐르듯 이어지는지, 맨 잔디가 너무 많지 않은지', 0, 0),
 ('b3', '바3', 960, 66, 2240, 276, 10, '엘프 숲 바닥', '짙은 숲 색, 낙엽 깔개, 빈터 꽃 숲 — 이 느낌으로 맵 전체를 할지', 1, 0),
 ('b4', '바4', 925, 65, 2230, 270, 20, '남은 구멍 흙 무늬', '서쪽 끝 구멍 난 흙 무늬가 보이는지(전체 적용 때 지울 것)', 0, 0),
 ('b5', '바5', 4040, 113, 1580, 0, 10, '눈·비 경계', '눈밭엔 눈, 풀밭엔 비가 오는지. [비 켜기] 버튼으로 확인', 0, 0),
 ('b6', '바6', 4015, 111, 1575, 0, 10, '평원 섬 풀색', '밝은 평원 섬 풀색이 둘레 청록색과 너무 달라 보이는지', 1, 0),
 ('b7', '바7', 5050, 73, 2620, 63, 10, '사바나', '흙 반점이 정리되고 마른 풀이 흩어졌는지', 0, 0),
 ('b8', '바8', 4990, 137, 2760, 0, 30, '악지 색·음악', '사막 외벽 바깥 갈색 악지 색, 음악', 0, 0),
 ('c1', '중1', 2807, 81, 2008, 0, 0, '로비 참나무', '단풍 활엽수 → 로비 참나무 모양', 0, 0),
 ('c2', '중2', 2780, 82, 2600, 162, 0, '단풍→초록, 낮아진 숲', '단풍색이 평원 초록으로 바뀌고 숲이 낮아진 것이 괜찮은지', 1, 0),
 ('c3', '중3', 3040, 94, 2412, 0, 30, '남은 단풍 섬', '40×45 단풍 섬이 반점처럼 보이는지', 0, 0),
 ('c4', '중4', 2800, 120, 2150, 180, 30, '단풍 바둑판(원래 것)', '위에서 단풍 색이 바둑판·줄무늬로 갈려 보이는지 → 다음 단계에서 고칠 대상', 1, 0),
 ('n1', '북1', 3696, 85, 1532, 232, 0, '북부 눈 비탈', '북향 눈·남향 잔디가 그대로인지(이미 확인한 곳)', 0, 0),
 ('n2', '북2', 2032, 89, 1980, 266, 0, '화산–황혼 창백한 정원', '서1과 같은 색 느낌인지', 0, 0),
 ('a1', '폭A1', 4300, 73, 1978, None, None, '동굴① 입구 바깥', '입구 첫인상', 0, 0),
 ('a2', '폭A2', 4390, 78, 1963, None, None, '동굴① 홀 바닥', '올려다본 폭포·빛줄기. 동굴 분위기가 원하는 느낌인지', 1, 0),
 ('a4', '폭A4', 4390, 78, 1963, None, None, '기포 기둥 타기', '홀 바닥의 큰 폭포(기포 기둥)에 들어가기: 3–5초에 33칸 상승, 숨이 줄지 않는지', 1, 0),
 ('a3', '폭A3', 4390, 155, 1960, None, None, '커튼 뒤 걷는 길', '폭포 커튼 뒤 길, 커튼 속 기포가 살짝 비치는지', 0, 0),
 ('a5', '폭A5', 4399, 188, 1963, None, None, '기둥 출구', '출구 웅덩이에서 턱으로 쉽게 올라오는지', 0, 0),
 ('a6', '폭A6', 4405, 207, 1940, None, None, '샘 방', '샘 방 모양', 0, 0),
 ('a7', '폭A7', 4424, 217, 1954, None, None, '정상 균열 뛰어내리기', '[서바이벌로] 누른 뒤 균열 동·서 끝에서 뛰어내리기: 139칸 아래 웅덩이, 피해 0', 1, 1),
 ('a8', '폭A8', 4345, 140, 2000, None, None, '채광창 굴', '채광창 굴', 0, 0),
 ('p1', '폭B1', 5345, 81, 2258, None, None, '동굴② 입구 굴', '입구 굴이 곧은 인공 굴처럼 보이는지', 1, 0),
 ('p2', '폭B2', 5372, 82, 2234, None, None, '물안개 방', '물안개 방', 0, 0),
 ('p3', '폭B3', 5380, 81, 2246, None, None, '철문 문간', '안쪽 버튼으로만 열리고 입구 쪽에서는 안 열리는지', 0, 0),
 ('p4', '폭B4', 5405, 110, 2234, None, None, '바람 창 방', '바람 창 방', 0, 0),
 ('p5', '폭B5', 5412, 138, 2201, None, None, '커튼 회랑·기포 굴뚝', '커튼 회랑, 기포 굴뚝 타기(34칸)', 1, 0),
 ('p6', '폭B6', 5442, 172, 2186, None, None, '굴뚝 폭포 방', '굴뚝 폭포 방, 출구 웅덩이', 0, 0),
 ('p7', '폭B7', 5428, 196, 2216, None, None, '운석 방', '운석, 자수정, 천장 구멍 빛', 0, 0),
 ('p8', '폭B8', 5391, 196, 2245, None, None, '지름길 수직굴 뛰어내리기', '[서바이벌로] 누른 뒤 수직굴로 뛰어내리기: 116칸, 피해 0', 1, 1),
 ('p9', '폭B9', 5368, 82, 2229, None, None, '막힌 굴 옆', '벽 너머 막힌 빈 굴(378칸). 몹 소리가 나는지', 0, 0),
 ('d1', '다1', 4686, 220, 1935, None, None, '새 37칸 다리', '고원①–중앙 다리를 점프 없이 걸어 오르는지', 1, 0),
 ('d2', '다2', 4634, 211, 1820, None, None, '다리5 쉼터', '쉼터 모양', 0, 0),
 ('d3', '다3', 5200, 212, 2176, None, None, '다리6 보수 자리', '끊겼던 상판이 이어졌는지', 0, 0),
 ('d4', '다4', 5278, 220, 2058, None, None, '다리3 쉼터', '쉼터 모양', 0, 0),
 ('d5', '다5', 5040, 74, 2395, None, None, '절벽 복구', '옛 지그재그 길을 지운 절벽이 자연스러운지', 1, 0),
 ('e1', '동1', 5712, 74, 2628, 11, 0, '누런 들판', '들판 풀·참나무 잎이 누런 올리브색 — 거슬리는지', 1, 0),
 ('e2', '동2', 5542, 75, 2852, 0, 0, '넓어진 모래밭', '새 모래 모양', 0, 0),
 ('e3', '동3', 5804, 78, 3035, 0, 0, '마른 풀 무리', '마른 풀이 지형 단위로 묶였는지', 0, 0),
 ('e4', '동4', 5641, 75, 4027, 0, 0, '선인장', '선인장 밀도', 0, 0),
 ('e5', '동5', 4430, 80, 2660, 0, 30, '노란 타원', '거친 흙 고리 안 사막색이 거슬리는지', 0, 0),
 ('e6', '동6', 4171, 72, 3008, 90, 0, '사막 외벽 앞 모래', '모래 가장자리가 낮은 땅을 따라 들쭉날쭉한지', 0, 0),
 ('e7', '동7', 4052, 69, 2916, 283, 0, '강 동쪽만 사막색', '강 동쪽만 사막색, 서쪽은 평원색인지', 0, 0),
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
MENU = J([{'text': '\n━━ 취합본 게임 확인 투어 ━━\n', 'color': 'gold', 'bold': True},
          btn(f'★ {len(STAR)}곳만', 11, 'yellow', '결정이 필요한 곳만 (약 25분)'), SP,
          btn(f'전체 {len(ALL)}곳', 10, 'aqua', '모든 확인 지점 (약 70분)'), SP,
          btn('이어서', 5, 'green', '마지막으로 보던 곳으로'), SP, btn('결과 보기', 6, 'gray', '좋음/별로 개수'),
          {'text': '\n버튼이 안 보이면 채팅에 /trigger bt_t set 11 (★만) 또는 10 (전체)', 'color': 'gray'}])
w('load.mcfunction', ['scoreboard objectives add bt_t trigger', 'scoreboard objectives add bt_i dummy', 'scoreboard objectives add bt_m dummy',
                      'scoreboard objectives add bt_c dummy', 'scoreboard objectives add bt_v dummy', 'scoreboard objectives add bt_n dummy',
                      f'scoreboard players set #all bt_n {len(ALL)}', f'scoreboard players set #star bt_n {len(STAR)}'])
w('tick.mcfunction', ['scoreboard players enable @a bt_t', f'execute as @a[scores={{bt_t=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt_seen] run function {NS}:hello'])
w('hello.mcfunction', ['tag @s add bt_seen', f'tellraw @s {MENU}'])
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
    if pid == 'b5': extra += [btn('비 켜기', 9, 'blue', '/weather rain'), SP, btn('비 끄기', 12, 'gray', '/weather clear'), SP]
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
json.dump([[p[0], p[1], p[7], p[9]] for p in P], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tour_points.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('points', len(P), 'star', len(STAR))
