r"""길찾기형 2호·5호 서버 시험(26.2 바닐라 복사본, 127.0.0.1:2570N, 내가 띄운 서버만 끔). python -I -X utf8 시험.py 2|5 → <N>\시험결과_<N>.json
봇(봇.py, 던전새/2 것 복사)이 걷기 모델 길(걷기_<N>.json '길')대로 입구 → 목적지를 걷는다. 퍼즐을 풀지 않는다."""
import sys, json, re, time, math; from pathlib import Path
HERE = Path(__file__).resolve().parent; N = int(sys.argv[1]); B = HERE.parent/str(N); sys.path.insert(0, str(HERE)); import 봇
봇.S = B/'서버'; 봇.PORT = 25700+N
W = json.load(open(B/f'걷기_{N}.json', encoding='utf8')); PATH = [tuple(p) for p in W['길(입구→목적지)']]
RES = []
def R(name, ok, **k): RES.append(dict(시험=name, 결과='✓' if ok else '✗', **k)); print(('✓ ' if ok else '✗ ')+name, k if k else '', flush=True)
if N == 2:
    DOORS = [(4465, 0, 3629), (4461, 0, 3627)]
    OPEN_AIR = [(4471, 7, 3681), (4408, -2, 3680)]                       # 저울 바닥·모래시계 구멍
    BRIDGE = [(4438, -1, 3654), (4438, -1, 3666), (4444, -1, 3660)]        # 十자 다리 북·남·동
    SIGN = (4427, 2, 3660, '멈춘 회전 다리'); CHEST = 'block 4463 -12 3686 minecraft:chest{Items:[{id:"minecraft:compass"}]}'
    NOKEY = 'block 4463 -12 3686 minecraft:chest{Items:[{id:"minecraft:tripwire_hook"}]}'
    ABOVE = (4438, 40, 3660); SC = dict(stand=(4447, 10, 3678), use=(4446, 11, 3678), door=(4445, 10, 3677), kind='iron_door')
else:
    DOORS = [(2911, 15, 1332), (2889, 3, 1366), (2934, 3, 1362), (2903, -9, 1360)]
    OPEN_AIR = [(2899, 16, 1319), (2926, 17, 1318), (2902, -8, 1361)]      # 걷은 단추 자리
    BRIDGE = []
    SIGN = (2887, 17, 1329, '스컬크가 울려도'); CHEST = 'block 2924 3 1362 minecraft:lectern{Book:{components:{"minecraft:written_book_content":{author:"별지기"}}}}'
    NOKEY = 'block 2924 3 1362 minecraft:lectern{Book:{components:{"minecraft:written_book_content":{title:{raw:"별지기의 책 (보라)"}}}}}'
    ABOVE = (2906, 50, 1347); SC = dict(stand=(2911, 11, 1361), use=(2910, 13, 1361), door=(2911, 14, 1361), kind='iron_trapdoor')
srv = 봇.Srv()
ERR = lambda: [l for l in srv.lines if re.search(r'ERROR|Failed to load|Unknown function|Incorrect argument|Expected', l) and 'beartycoon:' not in l]
E0 = ERR(); R('시작 로그 오류 0(베어타이쿤 바이옴 팩 없음 줄 빼고)', not E0, 오류=E0[:6])
srv.cmd('function bt_dungeon:time {s:10}')
bot = 봇.Bot('Tester'); time.sleep(1)
srv.cmd('gamemode adventure Tester'); srv.cmd('effect give Tester minecraft:resistance infinite 4 true'); srv.cmd('effect give Tester minecraft:night_vision infinite 0 true')
def place(p): srv.cmd(f'tp Tester {p[0]+.5} {p[1]} {p[2]+.5}'); time.sleep(1.2)
def here(): return (math.floor(bot.pos[0]), round(bot.pos[1]), math.floor(bot.pos[2]))
place(PATH[0]); time.sleep(6)
R('첫 채우기 됨(#dN_new·#dN_ver)', (srv.num(f'#d{N}_new') == (2 if N == 2 else 1)) and srv.num(f'#d{N}_ver') == 3, new=srv.num(f'#d{N}_new'), ver=srv.num(f'#d{N}_ver'))
def state(tag):
    R(f'{tag}: 퍼즐 문 모두 열림', all(srv.yes(f'if block {x} {y} {z} minecraft:iron_door[open=true]') for x, y, z in DOORS))
    R(f'{tag}: 걷은 자리 빔(단추·바닥·마개)', all(srv.yes(f'if block {x} {y} {z} minecraft:air') for x, y, z in OPEN_AIR))
    if BRIDGE: R(f'{tag}: 十자 다리 놓임', all(not srv.yes(f'if block {x} {y} {z} minecraft:air') for x, y, z in BRIDGE))
    R(f'{tag}: 곁방 상자(새 물건)·퍼즐 물건 없음', srv.yes(f'if {CHEST}') and not srv.yes(f'if {NOKEY}'))
    t = ' '.join(srv.ask(f'data get block {SIGN[0]} {SIGN[1]} {SIGN[2]} front_text.messages[0]')); R(f'{tag}: 표지 새 글', SIGN[3] in t, 글=t[-60:])
state('처음')
def go_path(tag):
    place(PATH[0]); bot.pos = (PATH[0][0]+.5, PATH[0][1], PATH[0][2]+.5); n0 = bot.tp
    ok = bot.go([(x+.5, y, z+.5) for x, y, z in PATH[1:]])
    R(f'{tag}: 입구 → 목적지 걸어서(서버가 되돌리지 않음)', ok and bot.tp == n0, 끝=here(), 목표=PATH[-1])
    time.sleep(2.5)
go_path('첫 걷기')
def shard():
    t = ' '.join(srv.ask(f'scoreboard players get Tester bt_shard{N}')); c = ' '.join(srv.ask('clear Tester minecraft:echo_shard 0'))
    g = re.search(r'has (\d+)', t); m = re.search(r'Found (\d+)', c); return (int(g.group(1)) if g else None), (int(m.group(1)) if m else 0)
s1 = shard(); R('증표 받음(점수 1, 메아리 조각 1)', s1 == (1, 1), 값=s1)
if N == 5:   # 메아리 홀: 스컬크 위를 걸어도 들머리로 돌려보내지 않음
    place((2890, 15, 1319)); bot.pos = (2890.5, 15, 1319.5); n0 = bot.tp
    ok = bot.go([(2890.5, 15, z+.5) for z in range(1320, 1332)]); time.sleep(1.5)
    R('메아리 홀 스컬크 위 걷기: 돌려보내지 않음', ok and bot.tp == n0 and here()[2] >= 1330, 끝=here())
# 지름길: 안쪽에서 열기 → 되돌림 때 다시 닫힘(그대로 둔 장치)
place(SC['stand']); bot.pos = (SC['stand'][0]+.5, SC['stand'][1], SC['stand'][2]+.5); bot.use(SC['use']); time.sleep(1.5)
x, y, z = SC['door']; R('지름길 안쪽에서 열림', srv.yes(f'if block {x} {y} {z} minecraft:{SC["kind"]}[open=true]'))
# 비우고 되돌림 기다림
c0 = srv.num(f'#d{N}_count'); place(ABOVE); time.sleep(16)
c1 = srv.num(f'#d{N}_count'); R('비면 저절로 되돌림', c1 is not None and c0 is not None and c1 > c0, 전=c0, 후=c1)
R('되돌림 뒤 지름길 다시 닫힘', not srv.yes(f'if block {x} {y} {z} minecraft:{SC["kind"]}[open=true]'))
state('저절로 되돌린 뒤')
srv.cmd(f'function bt_dungeon:now{N}'); time.sleep(1.5); state(f'now{N} 뒤')
go_path('두 번째 걷기')
s2 = shard(); R('두 번째 도착: 증표 더 안 줌', s2 == (1, 1), 값=s2)
E1 = ERR(); R('끝까지 서버 로그 오류 0', not E1, 오류=E1[:6])
srv.stop(); R('서버 끔(stop)', srv.p.returncode is not None, 종료=srv.p.returncode)
json.dump(RES, open(B/f'시험결과_{N}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('통과', sum(r['결과'] == '✓' for r in RES), '/', len(RES))
