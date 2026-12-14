"""2호 시험(내가 띄운 26.2 서버 127.0.0.1:25632, -Xmx1024M, 복사본): python -I -X utf8 시험2.py
결과 줄을 시험결과.txt 에. 서버는 끝에 stop."""
import sys, time, json, re; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import 봇 as B
D = json.load(open(HERE/'설계.json', encoding='utf8'))
OUT = open(HERE/'시험결과.txt', 'a', encoding='utf8')
def rec(name, ok, note=''):
    l = f"{'✓' if ok else '✗'} {name} {note}"; print(l, flush=True); OUT.write(l+'\n'); OUT.flush()
B.S = HERE/(sys.argv[1] if len(sys.argv) > 1 else '서버')
srv = B.Srv()
import atexit
atexit.register(lambda: srv.p.poll() is None and (srv.cmd('stop'), srv.p.wait(90)))
st0 = time.time()
errs = [l for l in srv.lines if re.search(r'Failed to load function|Unknown function|ERROR', l) and 'bt_dungeon' in l]
rec('시작 로그 bt_dungeon 오류 0', not errs, str(errs[:3]))
srv.cmd('forceload add 4400 3616 4479 3711'); srv.cmd('function bt_dungeon:time {s:10}'); time.sleep(4)
rec('첫 채우기 자동(#d2_new 1→2)', srv.num('#d2_new') == 2, f"new={srv.num('#d2_new')} count={srv.num('#d2_count')}")
Y = lambda c: srv.yes(c)
def doors_closed(): return all(Y(f'if block {x} {y} {z} minecraft:iron_door[open=false]') for x, y, z, _ in D['DOORS'].values())
# 기준 뜨기: Y33–66 을 Y-60 밑으로(5켜씩)
def clone_base():
    for y in range(33, 67, 5):
        y2 = min(y+4, 66); srv.ask(f'clone 4400 {y} 3623 4476 {y2} 3700 4400 {y-95} 3623 strict')
def compare():
    bad = []
    for y in range(33, 67, 5):
        y2 = min(y+4, 66)
        if not Y(f'if blocks 4400 {y} 3623 4476 {y2} 3700 4400 {y-95} 3623 all'):
            for yy in range(y, y2+1):
                if not Y(f'if blocks 4400 {yy} 3623 4476 {yy} 3700 4400 {yy-95} 3623 all'):
                    for z in range(3623, 3701):
                        if not Y(f'if blocks 4400 {yy} {z} 4476 {yy} {z} 4400 {yy-95} {z} all'):
                            for x in range(4400, 4477):
                                if not Y(f'if blocks {x} {yy} {z} {x} {yy} {z} {x} {yy-95} {z} all'): bad.append((x, yy, z))
                            if len(bad) > 30: return bad
    return bad
rec('처음: 문 넷 닫힘', doors_closed())
rec('처음: 다리 동서(동 팔 있음, 북 팔 없음)', Y('if block 4444 47 3660 minecraft:waxed_oxidized_cut_copper') and Y('if block 4438 47 3654 #minecraft:air'))
rec('처음: 저울 바닥 막힘·모래시계 막힘', Y('if block 4471 57 3681 minecraft:waxed_weathered_cut_copper') and Y('if block 4408 47 3680 minecraft:sand'))
rec('처음: 항아리 1개씩·상자 채움', Y('if block 4464 58 3676 minecraft:decorated_pot{item:{id:"minecraft:cod"}}') and Y('if data block 4402 58 3681 Items[6]') and Y('if data block 4463 36 3686 Items[0]'))
clone_base()
rec('기준 뜬 뒤 대조 0', compare() == [])
# ---------------- 가짜 사람
bot = B.Bot('Tester'); srv.cmd('gamemode adventure Tester'); srv.cmd('op Tester'); time.sleep(1)
def tp(x, y, z, face=None):
    srv.cmd(f'tp Tester {x} {y} {z}' + (f' facing {face[0]} {face[1]} {face[2]}' if face else '')); time.sleep(1.2)
def give(item):
    srv.cmd('clear Tester'); time.sleep(.3); srv.cmd(f'give Tester {item}'); time.sleep(.5); bot.hold(0)
tp(4438.5, 58, 3681.5); time.sleep(1.5)
rec('사람 들어오면 손댐 1', srv.num('#d2_dirty') == 1 and srv.num('#d2_in') == 1)
# 1 회전 다리
tp(4428.5, 48, 3660.5); bot.use((4427, 49, 3660), 5); time.sleep(1.8)
rec('다리: 서쪽 턱 단추 → 남북', Y('if block 4438 47 3654 minecraft:waxed_oxidized_cut_copper') and Y('if block 4444 47 3660 #minecraft:air'), f"br={srv.num('#d2_br')}")
ok = bot.go([(4430.5, 48, 3660.5), (4436.5, 48, 3660.5), (4438.5, 48, 3657.5), (4438.5, 48, 3650.5), (4438.5, 48, 3646.5)])
rec('걷기: 남북 다리로 서쪽 턱 → 북 문', ok, str(bot.pos))
tp(4438.5, 48, 3660.5 - 1.5); bot.use((4438, 49, 3659), 2); time.sleep(1.8)
rec('다리: 가운데 기둥 단추 → 다시 동서', Y('if block 4444 47 3660 minecraft:waxed_oxidized_cut_copper') and Y('if block 4438 47 3654 #minecraft:air'))
ok = bot.go([(4440.5, 48, 3660.5), (4448.5, 48, 3660.5), (4452.5, 48, 3660.5)])
rec('걷기: 동서 다리로 가운데 → 동 문', ok, str(bot.pos))
# 2 저울방
tp(4465.5, 58, 3678.5)
give('minecraft:copper_ingot[minecraft:item_name="녹슨 톱니",minecraft:max_stack_size=2]'); bot.use((4464, 58, 3676), 1); time.sleep(.6)
rec('저울: 틀린 물건은 안 들어감', not Y('if block 4464 58 3676 minecraft:decorated_pot{item:{count:2}}') and Y('if block 4464 58 3676 minecraft:decorated_pot{item:{id:"minecraft:cod"}}'))
for i, ((x, y, z), sh, iid, nm) in enumerate(D['POTS']):
    give(f'minecraft:{iid}[minecraft:item_name="{nm}",minecraft:max_stack_size=2,minecraft:custom_data={{bt_d2_pot:{i+1}b}},minecraft:lore=["저울 항아리에 넣는다"]]')
    tp(x + .5, 58, 3678.5); bot.use((x, y, z), 1); time.sleep(.6)
    if i == 2: rec('저울: 셋만 차면 닫힘', Y('if block 4471 57 3681 minecraft:waxed_weathered_cut_copper'))
time.sleep(1)
rec('저울: 넷 다 차면 바닥 열림', Y('if block 4471 57 3681 minecraft:air') and Y('if block 4471 53 3681 minecraft:air'), ' | '.join(str(srv.ask('data get block {} {} {} item'.format(*q[0])))[:160] for q in D['POTS']))
# 3 모래시계 방: 모래 더미 사이 상자에서 원반 꺼내 소리통에
rec('처음: 원반 상자에 원반', Y('if items block 4410 48 3684 container.* minecraft:music_disc_relic'))
srv.cmd('clear Tester'); time.sleep(.3); tp(4410.5, 48, 3682.5, (4410.5, 48.5, 3684.5)); bot.use((4410, 48, 3684), 3); time.sleep(.8)
rec('원반 상자 열림', bot.screen is not None, str(bot.screen))
if bot.screen is not None: bot.click(0, 0, 1); time.sleep(.3); bot.close()
got = Y('if items entity Tester hotbar.8 minecraft:music_disc_relic')
rec('원반 꺼냄(모험 모드, 상자 → 손 칸)', got and not Y('if items block 4410 48 3684 container.* minecraft:music_disc_relic'), str(srv.ask('data get entity Tester Inventory'))[:200])
bot.hold(8); tp(4403.5, 48, 3680.5); bot.use((4402, 48, 3680), 5); time.sleep(1)
rec('소리통 안', True, str(srv.ask('data get block 4402 48 3680'))[:300] + str(srv.ask('data get entity Tester SelectedItem'))[:200])
rec('모래시계: 원반 → 소리통 → 바닥 열림', Y('if block 4402 48 3680 minecraft:jukebox[has_record=true]') and Y('if block 4408 47 3680 minecraft:air') and Y('if block 4408 46 3680 minecraft:air'))
# 4 피스톤 복도
srv.cmd('clear Tester'); tp(4465.5, 48, 3641.5)
bot.use((4463, 49, 3642), 2); time.sleep(.8)
rec('판 길: 단추 → 끝 문 열림', Y('if block 4465 48 3629 minecraft:iron_door[open=true]'))
bot.go([(4463.5, 48, 3641.5), (4463.5, 48, 3639.5)]); time.sleep(.8)
rec('판 길: 틀린 판 → 문 닫힘', Y('if block 4465 48 3629 minecraft:iron_door[open=false]'))
bot.go([(4463.5, 48, 3641.5), (4465.5, 48, 3641.5)]); time.sleep(1.2); bot.use((4463, 49, 3642), 2); time.sleep(.8)
path = [(4464.5, 48, 3641.5)]
for c, r in [(1, 0), (1, 1), (1, 2), (2, 2), (3, 2), (3, 3), (3, 4), (3, 5), (2, 5), (1, 5), (1, 6), (1, 7), (1, 8), (2, 8)]: path.append((4463+c+.5, 48, 3639-r+.5))
path += [(4465.5, 48, 3630.5), (4465.5, 48, 3629.5), (4465.5, 48, 3627.5)]
ok = bot.go(path); time.sleep(2)
rec('판 길: 붉은 길로 끝 문 지나 앞방까지', ok and abs(bot.pos[2]-3627.5) < .1 and Y('if block 4465 48 3629 minecraft:iron_door[open=true]'), str(bot.pos))
time.sleep(1)
rec('열쇠 없으면 서쪽 문 닫힘', Y('if block 4461 48 3627 minecraft:iron_door[open=false]'))
give('minecraft:tripwire_hook[minecraft:item_name="관리인 열쇠",minecraft:max_stack_size=1,minecraft:custom_data={bt_d2_key:1b},minecraft:lore=["피스톤 복도 끝 서쪽 문"],minecraft:enchantment_glint_override=true]'); time.sleep(1)
rec('열쇠 지니면 서쪽 문 열림', Y('if block 4461 48 3627 minecraft:iron_door[open=true]'))
path = [(4461.5, 48, 3627.5)] + [(x+.5, 36+(x-4449), 3627.5) for x in range(4460, 4448, -1)] + [(4441.5, 36, 3627.5), (4441.5, 36, 3636.5), (4436.5, 36, 3636.5)]
ok = bot.go(path); time.sleep(2)
rec('관 계단 걸어 내려가 끝 방', ok, str(bot.pos))
has = lambda: Y('if items entity Tester container.* minecraft:echo_shard[minecraft:custom_data~{bt_shard:2b}]')
rec('증표 받음(점수 1)', has() and any('has 1' in l for l in srv.ask('scoreboard players get Tester bt_shard2')))
srv.cmd('clear Tester minecraft:echo_shard'); tp(4434.5, 36, 3640.5 - 6); time.sleep(2)
rec('두 번째 들어서도 증표 안 줌', not has())
# 5 끝 → 들머리 지름길(사다리·단추)
tp(4426.5, 36, 3627.5); ok = bot.go([(4426.5, 36, 3626.5)] + [(4426.5, y, 3626.5) for y in range(37, 59)] + [(4427.5, 58, 3627.5), (4453.5, 58, 3627.5), (4453.5, 58, 3677.5), (4446.5, 58, 3677.5)])
rec('끝 방 사다리 → 1층 굴', ok, str(bot.pos))
bot.use((4446, 59, 3678), 2); time.sleep(2)
ok = Y('if block 4445 58 3677 minecraft:iron_door[open=true]') and bot.go([(4444.5, 58, 3677.5), (4438.5, 58, 3684.5), (4438.5, 58, 3686.5)] + [(4438.5, 58+k, 3687.5+k) for k in range(0, 13)] + [(4438.5, 71, 3703.5)])
rec('지름길 문 열림 → 들머리 → 계단으로 밖(탑문)', ok, str(bot.pos))
# 6 관리인 방 승강기 → 도르래 방 → 동쪽 문
tp(4471.5, 36, 3684.5); bot.use((4472, 37, 3686), 2); time.sleep(.8)
rec('승강기 레버 → 다락문 열림', Y('if block 4474 47 3686 minecraft:iron_trapdoor[open=true]'))
ok = bot.go([(4474.5, 36, 3685.5), (4474.5, 36, 3686.3)] + [(4474.5, y, 3686.3) for y in range(37, 49)] + [(4474.5, 48, 3685.5), (4465.5, 48, 3675.5)])
rec('사다리로 도르래 방까지 올라감', ok, str(bot.pos))
bot.use((4463, 49, 3674), 3); time.sleep(2)
ok = Y('if block 4465 48 3673 minecraft:iron_door[open=true]') and bot.go([(4465.5, 48, 3673.5), (4465.5, 48, 3660.5), (4450.5, 48, 3660.5)])
rec('도르래 방 단추 → 북 문 → 톱니 홀 동쪽 문', ok, str(bot.pos))
# 7 자동 되돌림(10초)
srv.cmd('difficulty peaceful'); srv.cmd('effect give Tester minecraft:resistance infinite 4 true')   # 밖에서 기다릴 때 사막 몹에 죽지 않게(시험만)
srv.cmd('clear Tester'); tp(4438.5, 72, 3720.5); time.sleep(1.5)
c0 = srv.num('#d2_count'); time.sleep(14)
rec('비고 10초 뒤 저절로 되돌림', srv.num('#d2_count') == c0+1, f'count {c0}→{srv.num("#d2_count")}')
time.sleep(2); bad = compare()
rec('되돌린 뒤 기준과 같음(블록·블록엔티티)', bad == [], str(bad[:20]))
rec('되돌린 뒤 원반 상자에 원반·소리통 빔·모래시계 막힘', Y('if items block 4410 48 3684 container.* minecraft:music_disc_relic') and Y('if block 4402 48 3680 minecraft:jukebox[has_record=false]') and Y('if block 4408 47 3680 minecraft:sand'))
# 8 두 번째 풀이(다리·판 길·저울) → now2
tp(4428.5, 48, 3660.5); bot.use((4427, 49, 3660), 5); time.sleep(1.8)
rec('두 번째: 다리 남북', Y('if block 4438 47 3654 minecraft:waxed_oxidized_cut_copper'))
tp(4465.5, 48, 3641.5); bot.use((4463, 49, 3642), 2); time.sleep(.8)
rec('두 번째: 판 길 문 열림', Y('if block 4465 48 3629 minecraft:iron_door[open=true]'))
srv.cmd('clear Tester'); time.sleep(.3); tp(4410.5, 48, 3682.5, (4410.5, 48.5, 3684.5)); bot.use((4410, 48, 3684), 3); time.sleep(.8)
if bot.screen is not None: bot.click(0, 0, 1); time.sleep(.3); bot.close()
bot.hold(8); tp(4403.5, 48, 3680.5); bot.use((4402, 48, 3680), 5); time.sleep(1.2)
rec('두 번째: 원반 상자 → 소리통 → 모래시계 바닥 열림', Y('if block 4402 48 3680 minecraft:jukebox[has_record=true]') and Y('if block 4408 47 3680 minecraft:air'))
srv.cmd('function bt_dungeon:now2'); time.sleep(2); srv.cmd('clear Tester'); tp(4438.5, 72, 3720.5); time.sleep(2)
bad = compare(); rec('now2 뒤 기준과 같음', bad == [], str(bad[:20]))
srv.cmd('kick Tester'); time.sleep(1); srv.stop(); rec('서버 끔', True, f'{time.time()-st0:.0f}초')
