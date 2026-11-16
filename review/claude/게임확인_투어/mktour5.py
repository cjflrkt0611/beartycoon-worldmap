"""취합본 게임 확인 안내 투어 데이터팩 생성: datapacks/bt_tour"""
import os, json, sys, shutil
D = sys.argv[1]  # output datapack folder
# id, 번호, x, y, z, yaw, pitch, 볼 것(제목), 자세히, ★, 서바이벌 권장
P = [
 ('s1','동1',4365,78,1967,90,10,'유성의 폭포 ① 입구 굴 끝 → 홀','홀이 가로 2배로 넓어졌는지. 단·폭포·기포 기둥 배치는 그대로인지. 너무 휑하면 ✘',1,0),
 ('s2','동2',4425,127,2003,90,10,'① 중간 단 P3','선반 폭 8–14칸. 걷기 편하고 넓어 보이는지',0,0),
 ('s3','동3',5380,82,2218,90,10,'유성의 폭포 ② R1 물안개 방','방 바닥·입구가 2배. 입구 굴이 좀 길어졌음(25→33–44칸)',1,0),
 ('s4','동4',5484,194,2186,0,10,'② R5 운석 방','운석 구멍 지름 9→18, 운석 덩어리 커짐',0,0),
 ('s5','엘1',1594,67,2861,56,10,'엘프 호수 (하나로 합침)','두 호수가 하나로. 만·곶, 얕은 물가. 북쪽 끝 샘·습지',1,0),
 ('s6','엘2',1681,67,3403,0,10,'강 분기점 여울','남쪽으로 흐른 강이 여기서 두 갈래(동쪽 쌍둥이산 협곡, 남서 늪). 걸어서 건너는 얕은 여울(다리는 구조물 단계)',1,0),
 ('s7','엘3',1540,73,3985,-30,10,'② 갈래 늪 입구','강이 늪으로 들어가는 곳',0,0),
 ('s8','엘4',1386,67,4147,90,10,'늪 서쪽 둑 (곧은 둑 정리)','곧은 네모 둑이 갈대·웅덩이·둔덕 섞인 굽은 물가로',0,0),
 ('s9','지1',1640,67,1300,-90,10,'화산 둘레 언덕 동굴 (원뿔 정리)','완벽한 원뿔이 능선 있는 비대칭 언덕으로. 동굴 입구는 그대로',1,0),
 ('s10','지2',2590,78,880,180,10,'북쪽 해안 (톱니 정리)','같은 간격 톱니 해안이 자연 굴곡으로',0,0),
 ('s11','지3',1700,76,3995,180,10,'쌍둥이산 남쪽 발치','곧은 절단이 돌출 암벽·낙석 산록으로',0,0),
 ('s12','지4',3150,71,3712,180,10,'로비 고원 남쪽 절벽 밑','곧은 절벽선이 돌출·홈 있는 절벽 + 낙석 산록으로. 로비 마을은 그대로',1,0),
 ('s13','지5',300,69,1000,-90,10,'화산 서쪽 해안 하늘 (높이 눈 정리)','[비 켜기] 뒤 위로 Y130쯤까지 날아 올라도 눈 대신 비인지',1,0),
 ('s14','섬1',3337,63,4993,-158,5,'포니 새 모래사장 (중앙을 바라봄)','정면이 네 섬 중앙 바다, 그 너머 아칼라. 길이 약 100칸(부두 돌계단 길 때문에 더 못 늘림)',1,0),
 ('s15','섬2',2856,64,4984,-21,5,'포니 옛 서쪽 해변 자리','모래를 걷고 바위 해안·자갈 만·이끼 절벽 발치로',0,0),
 ('s16','섬3',3700,200,4720,180,55,'아칼라 위에서 (좌우 대칭 풀기)','하트 윤곽 좌우 대칭이 조금 풀림(호수·부두·두 뿔은 확정이라 그대로). 더 바꾸길 원하면 ✘',1,0),
 ('s17','북1',4000,114,190,180,5,'툰드라 북해안','같은 간격 밝고 어두운 띠가 풀렸는지',0,0),
 ('s18','북2',4960,152,720,90,5,'툰드라–바람 산맥 동쪽 면 (설산 범위 안)','곧은 평면 사면이 굽은 암벽·낙석 산록으로. 확정하신 설산 범위 안이라 바뀐 게 싫으면 ✘',1,0),
 ('s19','북3',4250,150,1720,-45,20,'동굴① 고원 북서 모서리 (지시와 달리 고쳐짐)','고원 몸체는 손대지 않기로 했는데 이 모서리의 곧은 계단 절벽이 굽은 절벽으로 바뀜(동굴 영향 0). 되돌리길 원하면 ✘',1,0),
 ('s20','북4',5640,138,3450,95,5,'사막 동쪽 아치 이음매','아치와 외벽 사이 곧은 낭떠러지가 비탈로',0,0),
 ('s21','바1',3992,107,792,180,10,'툰드라 눈밭 (눈층)','맨 안산암 자리가 눈층으로 덮임',0,0),
 ('s22','바2',4959,243,1660,-17,10,'바람 고원 윗면 (meadow)','[비 켜기] 뒤 정상에서도 눈 대신 비. 초원 음악',1,0),
 ('s23','바3',2600,87,2251,180,10,'황혼 단풍 숲 (옛 체크무늬)','4칸 점·체크무늬 대신 큰 단풍 덩어리',0,0),
 ('s24','바4',3150,169,3060,-73,10,'로비 고원 초원(meadow)','꽃밭·풀 덮개, 초원 음악',1,0),
 ('s25','바5',5389,80,4120,-163,10,'사막 바깥 바닥 (악지 테라코타)','단색 테라코타 + 붉은 모래·거친 흙 무리. 지저분하면 ✘',1,0),
 ('s26','바6',4601,75,2691,-68,10,'사막 북서 사바나','마른 풀 덮개 30–40%',0,0),
 ('s27','바7',3823,82,5066,90,10,'멜레멜레 화원 가장자리','화원 그대로, 둘레 초원',0,0),
 ('s28','바8',3077,78,4438,-73,10,'버려진 섬 폐허 분위기','이끼 낀 돌 무리·낮은 덮개',0,0),
 ('s29','화3b',1518,69,982,90,10,'(투어 4 남은 것) 악지 안쪽','[비 켜기]를 눌러도 비가 안 오는지, 갈색 풀',1,0),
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
MENU = J([{'text': '\n━━ 확인 투어 5 (06-0 연속 정리 전체: 동굴 2배·엘프 수계·지형·섬·바이옴 B3–B5) ━━\n', 'color': 'gold', 'bold': True},
          btn(f'★ {len(STAR)}곳만', 11, 'yellow', '결정이 필요한 곳만 (약 15분)'), SP,
          btn(f'전체 {len(ALL)}곳', 10, 'aqua', '모든 확인 지점 (약 30분)'), SP,
          btn('이어서', 5, 'green', '마지막으로 보던 곳으로'), SP, btn('결과 보기', 6, 'gray', '좋음/별로 개수'),
          {'text': '\n버튼이 안 보이면 채팅에 /trigger bt_t set 11 (★만) 또는 10 (전체)', 'color': 'gray'}])
w('load.mcfunction', ['scoreboard objectives add bt_t trigger', 'scoreboard objectives add bt_i dummy', 'scoreboard objectives add bt_m dummy',
                      'scoreboard objectives add bt_c dummy', 'scoreboard objectives add bt_v dummy', 'scoreboard objectives add bt_n dummy',
                      f'scoreboard players set #all bt_n {len(ALL)}', f'scoreboard players set #star bt_n {len(STAR)}'])
w('tick.mcfunction', ['scoreboard players enable @a bt_t', f'execute as @a[scores={{bt_t=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt_seen5] run function {NS}:hello'])
w('hello.mcfunction', ['tag @s add bt_seen5', f'tellraw @s {MENU}'])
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
    if pid in ('s13', 's22', 's29'): extra += [btn('비 켜기', 9, 'blue', '/weather rain'), SP, btn('비 끄기', 12, 'gray', '/weather clear'), SP]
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
json.dump([[p[0], p[1], p[7], p[9]] for p in P], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tour5_points.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('points', len(P), 'star', len(STAR))
