r"""7호 길찾기 서버 시험: 가짜 사람(모험 모드·맨손)이 입구 → 금고를 걸어서 감, 증표, 돌아 나옴, 자동 되돌림·now7 뒤에도 길 열림, 오류 0.
먼저 서버준비7.py. python -I -X utf8 시험7길.py → 시험7길_결과.txt. 26.2 시험 서버 127.0.0.1:25707(내 폴더 서버\ 복사본). 끝나면 이 서버만 끔."""
import sys, json, math, re, time; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import 봇7 as B
from 걷기7길 import Wd, VAULT, D
OUT = open(B.HERE / '시험7길_결과.txt', 'w', encoding='utf8'); BAD = []
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); OUT.write(t + '\n'); OUT.flush()
def ok(n, v, x=''): say(('통과 ' if v else '실패 ') + n, x); v or BAD.append(n); return v
def cell(b): x, y, z = b.pos; return (math.floor(x), math.floor(y + 1e-4), math.floor(z))
def P(p): return ' '.join(map(str, p[:3]))
def sync(b): l = ' '.join(s.ask(f'data get entity {b.name} Pos')); b.pos = tuple(float(v) for v in re.findall(r'(-?[\d.]+)d', l)[:3]); return b.pos
ENT = (3051, 33, 4311); VC = (3036, -5, 4332)
def walk(b, t, ex=None):
    w = Wd(True, ex); a = cell(b); p = w.path(a, tuple(t))
    if p is None: say('  길 없음', a, t); return False
    r = [(x + .5, y + (.5 if 'slab' in w.at((x, y, z)) else 0), z + .5) for x, y, z in p]
    h0 = len(b.hp); g = b.go(r); time.sleep(.3); sync(b); say(f'  걸음 {len(p)}칸, 서버 되돌림 {"없음" if g else "있음"}, 닿은 칸 {cell(b)}, 체력 {[round(h, 2) for h in b.hp[h0:]]}'); return bool(g and cell(b) == tuple(t))
def tp(b, p, rot='0 0'): s.ask(f'tp {b.name} {p[0] + .5} {p[1]} {p[2] + .5} {rot}'); time.sleep(.6); sync(b)
def blk(p, st): return s.yes(f'if block {P(p)} {st}')
DOORS = [(3066, 6, 4309), (3071, 12, 4289), (3023, 6, 4307), (3053, 16, 4337), (3036, -5, 4325), (3061, 6, 4317)]
GATES = [(x, y, z) for y in (4, 1, -2) for x in (3013, 3014) for z in (4297, 4298)]
def paths_open(tag):
    ok(f'{tag}: 철문 여섯 열림', all(blk(p, 'minecraft:iron_door[open=true]') and blk((p[0], p[1] + 1, p[2]), 'minecraft:iron_door[open=true]') for p in DOORS))
    ok(f'{tag}: 낙하 굴 다락문 열둘 열림', all(blk(p, 'minecraft:iron_trapdoor[open=true]') for p in GATES))
    ok(f'{tag}: 물속 덮개 자리 물', all(blk((x, y, 4331), 'minecraft:water') for x in (3075, 3076) for y in (-8, -7)))
    ok(f'{tag}: 밧줄 뚜껑 열림·술통 문 빈칸', blk((3069, 15, 4349), 'minecraft:iron_trapdoor[open=true]') and blk((3035, 16, 4335), 'minecraft:air') and blk((3035, 17, 4335), 'minecraft:air'))
    ok(f'{tag}: 단추·갈림 레버 없음', not any(blk(p, '#minecraft:buttons') or blk(p, 'minecraft:lever') for p in [(3037, -4, 4326), (3024, 7, 4308), (3067, 7, 4310), (3062, 7, 4318), (3072, 13, 4290), (3054, 17, 4338), (3052, 17, 4332), (3052, 17, 4333), (3052, 17, 4334), (3021, 17, 4304), (3028, 17, 4304), (3036, 17, 4304), (3034, 17, 4334), (3068, 14, 4349)]))
def chests(tag):
    ok(f'{tag}: 곁방·옛 퍼즐 상자 채워짐', all(s.yes(f'if items block {P(p)} container.* {it}') for p, it in [((3065, 16, 4358), 'minecraft:gold_nugget'), ((3010, 6, 4333), 'minecraft:iron_ingot'), ((3062, 6, 4323), 'minecraft:gunpowder'), ((3029, -5, 4318), 'minecraft:emerald'), ((3035, -5, 4338), 'minecraft:gold_ingot')]))
    ok(f'{tag}: 옛 열쇠·화물 표시 물건 없음', not any(s.yes(f'if items block {P(p)} container.* *[minecraft:custom_data~{{bt_d7:1b}}]') for p in [(3010, 6, 4333), (3062, 6, 4323), (3029, -5, 4318)]))
    ok(f'{tag}: 옛 잠긴 상자 잠금 없음', (lambda r: (say('  잠금 읽기', r), any('Found no' in l for l in r))[1])(s.ask('data get block 3029 -5 4318 lock')))
def shards(b): s.ask(f'execute store result score #t bt_dg run clear {b.name} minecraft:echo_shard[minecraft:custom_data~{{bt_shard:7b}}] 0'); return s.num('#t')

s = B.Srv(); a0 = 0
try:
    st = [l for l in s.lines if re.search(r'ERROR|Exception|Couldn.t|Failed to|Unknown function|Invalid', l)]
    ok('시작 로그 오류 0', not st, st[:5])
    s.ask('scoreboard players set #reset_sec bt_dg 10'); s.ask('tag @a add bt_dg_log')
    say('시작 점수 #d7_new', s.num('#d7_new'), '#d7_ver', s.num('#d7_ver'), '#d7_count', s.num('#d7_count'))
    b = B.Bot('Tester'); time.sleep(1); s.ask('gamemode adventure Tester'); s.ask('clear Tester')
    tp(b, ENT, '-90 10'); time.sleep(4)
    ok('입구에 오면 첫 채우기(#d7_new 1, count≥1)', s.num('#d7_new') == 1 and (s.num('#d7_count') or 0) >= 1, (s.num('#d7_new'), s.num('#d7_count')))
    ok('옛 수레 없음', not any('minecart' in l for l in s.ask('execute as @e[type=minecart,tag=bt_d7cart] run say minecart')))
    paths_open('첫 채우기 뒤'); chests('첫 채우기 뒤')
    ok('표지 글 바뀜(승강장)', any('옛 수레 승강장' in l for l in s.ask('data get block 3012 13 4301 front_text.messages')))
    # 1) 입구 → 금고 걸어서
    say('-- 입구 → 금고(걸어서, 낙하 방으로 뛰어내림)')
    hp0 = len(b.hp); r = walk(b, VC); ok('입구 → 금고 걸어서 닿음', r)
    time.sleep(2.5); ok('증표 받음(점수 1, 메아리 조각 1)', shards(b) == 1 and any('has 1' in l for l in s.ask('scoreboard players get Tester bt_shard7')))
    ok('떨어져도 안 다침', all(h >= 19.9 for h in b.hp[hp0:]), b.hp[hp0:][-3:])
    # 2) 금고 → 입구(돌음 계단 다락문 닫힌 채: 잠수 길·밧줄 사다리로)
    say('-- 금고 → 입구(다락문 닫힌 채)')
    ok('금고 → 입구 걸어서(잠수·밧줄 사다리)', walk(b, ENT))
    # 3) 돌음 계단 레버(바닐라)로 다락문 열림 → 들머리
    say('-- 돌음 계단 레버')
    tp(b, VC); w = Wd(True); seen = w.walk(VC)
    L = (3046.5, 14.5, 4316.5); near = sorted((p for p in seen if math.dist((p[0] + .5, p[1] + 1.62, p[2] + .5), L) < 4), key=lambda p: math.dist((p[0] + .5, p[1] + 1.62, p[2] + .5), L))
    ok('레버 닿는 자리 있음', bool(near), near[:1])
    if near:
        walk(b, near[0]); b.use((3046, 14, 4316), 0); time.sleep(.5)
        ok('레버 켬 → 다락문 열림(바닐라)', blk((3045, 15, 4316), 'minecraft:iron_trapdoor[open=true]') and blk((3046, 14, 4316), 'minecraft:lever[powered=true]'))
        ex = {(3045, 15, 4316): 'iron_trapdoor[facing=east,half=top,open=true,powered=false,waterlogged=false]'}
        ok('다락문으로 들머리 → 입구', walk(b, ENT, ex))
    # 4) 나가서 자동 되돌림
    say('-- 밖에서 기다림(되돌림 10초)')
    tp(b, ENT); c0 = s.num('#d7_count'); time.sleep(16)
    ok('아무도 없으면 자동 되돌림', (s.num('#d7_count') or 0) > (c0 or 0), (c0, s.num('#d7_count')))
    ok('되돌림 뒤 돌음 계단 다락문 닫힘·레버 꺼짐', blk((3045, 15, 4316), 'minecraft:iron_trapdoor[open=false]') and blk((3046, 14, 4316), 'minecraft:lever[powered=false]'))
    paths_open('자동 되돌림 뒤'); chests('자동 되돌림 뒤')
    # 5) now7
    s.ask('function bt_dungeon:now7'); time.sleep(1); paths_open('now7 뒤'); chests('now7 뒤')
    # 6) 다시 걸어서, 증표는 한 번만
    say('-- 되돌림 뒤 다시 입구 → 금고')
    tp(b, ENT, '-90 10'); ok('되돌림 뒤 입구 → 금고 걸어서', walk(b, VC)); time.sleep(2.5)
    ok('증표 두 번째는 안 줌', shards(b) == 1, shards(b))
    ok('봇 체력 깎인 적 없음', all(h >= 19.9 for h in b.hp), min(b.hp) if b.hp else None)
    # 7) 오류
    time.sleep(1); er = [l for l in s.lines if re.search(r'ERROR|Exception|Couldn.t|Failed to|Unknown function|moved wrongly|moved too quickly', l)]
    ok('서버 오류·이동 거부 줄 0', not er, er[:5])
finally:
    say('결과', '실패 0' if not BAD else f'실패 {len(BAD)}: {BAD}')
    try: s.stop()
    except Exception as e: say('끄기', e)
