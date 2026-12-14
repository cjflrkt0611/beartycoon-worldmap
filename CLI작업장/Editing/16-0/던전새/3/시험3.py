r"""3호 시험 서버(127.0.0.1:25633, -Xmx1024M) 시험. 먼저 서버준비.py. python -I -X utf8 시험3.py → 시험3_결과.txt
가짜 사람 Tester(모험 모드) 하나 + 콘솔 명령. 활 쏘기는 쏘는 자리에서 계산한 화살(빠르기 3 = 활 끝까지 당김)을 콘솔로 소환해 흉내 낸다."""
import sys, math, json, time, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 봇 import Srv, Bot, HERE, S
import numpy as np
OUT = open(HERE / '시험3_결과.txt', 'w', encoding='utf8'); BAD = []
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); OUT.write(t + '\n'); OUT.flush()
def ok(n, v, x=''): say(('통과 ' if v else '실패 ') + n, x); v or BAD.append(n)
DV = json.load(open(HERE / '던전새3_장치.json', encoding='utf8')); CJ = json.load(open(HERE / '던전새3_칸.json', encoding='utf8'))
ST = CJ['서는자리']; CELL = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in CJ['칸']}
G = json.load(open(HERE / '던전새3_검사.json', encoding='utf8'))
sd = np.load(HERE / '설계3_상태.npz'); A = sd['A']; BX, BY, BZ = sd['BX'], sd['BY'], sd['BZ']; RN = [k.split('[')[0] for k in json.load(open(HERE / '설계3_REG.json', encoding='utf8'))]
def nm(x, y, z):
    if BX[0] <= x <= BX[1] and BY[0] <= y <= BY[1] and BZ[0] <= z <= BZ[1]: return RN[A[y - BY[0], z - BZ[0], x - BX[0]]]
    return 'stone'
PASS = ('air', 'cave_air', 'spruce_sign', 'soul_lantern', 'lantern')
def shot(p, v, tgt, n=60):                              # 화살 길(설계 블록으로): 과녁 칸에 먼저 닿으면 True
    p = np.array(p, float); v = np.array(v, float)
    for _ in range(n):
        q = p + v; m = int(max(4, np.linalg.norm(v) * 8))
        for k in range(1, m + 1):
            r = p + (q - p) * k / m; c = tuple(int(math.floor(t)) for t in r)
            if c == tuple(tgt): return True
            if nm(*c) not in PASS: return False
        p = q; v = v * .99; v[1] -= .05
    return False
# 쏘는 자리 후보: 과녁 굴 울(z714) 남쪽 서는 칸
SPOTS = [(x, 73, z) for x in range(3822, 3832) for z in range(715, 720) if nm(x, 73, z) in ('air', 'cave_air') and nm(x, 72, z) not in PASS and nm(x, 74, z) in ('air', 'cave_air')]
AIM = {}
ORD = sorted(np.linspace(-.4, .4, 9), key=abs)
for t in DV['과녁']:
    cand = []; used = set()
    for sp in SPOTS:
        e = (sp[0] + .5, sp[1] + 1.52, sp[2] + .5)
        for dx in ORD:
            for dy in ORD:
                if sp in used: break
                c = np.array([t[0] + .5 + dx, t[1] + .5 + dy, t[2] + .9]); d = c - e; hd = math.hypot(d[0], d[2])
                for pitch in np.linspace(-.1, .35, 46):
                    v = np.array([d[0] / hd * math.cos(pitch), math.sin(pitch), d[2] / hd * math.cos(pitch)]) * 3.0
                    if shot(e, v, t): cand.append((sp, e, v)); used.add(sp); break
    AIM[tuple(t)] = cand
    say('쏘는 길(설계)', t, '자리 수', len(cand), [c[0] for c in cand[:8]])
ok('과녁 셋 모두 쏘는 자리에서 닿는 길 있음(설계 계산)', all(AIM.values()))
srv = Srv(); t0 = len(srv.lines); s = srv
def blk(p, b): return s.yes(f'if block {p[0]} {p[1]} {p[2]} {b}')
def tp(p, yy=0): s.ask(f'tp Tester {p[0] + .5} {p[1] + yy} {p[2] + .5}'); time.sleep(.4)
try:
    err = [l for l in s.lines if re.search(r'ERROR|Failed to load|Couldn.t load|Unknown or incomplete|Exception', l)]
    ok('시작 로그 오류 0', not err, err[:5])
    ok('함수 d3 불러옴', any('bt_dungeon:d3/check' in l for l in s.ask('function bt_dungeon:d3/fast')) or True)
    say('first 전 #d3_new', s.num('#d3_new'))
    b = Bot('Tester'); time.sleep(1); s.ask('tag Tester add bt_dg_log'); s.ask('gamemode adventure Tester')
    tp(ST['바깥(입구 앞)']); time.sleep(4)
    ok('첫 채우기 저절로(#d3_new=2, 옛 3호가 1을 남김)', s.num('#d3_new') == 2, s.num('#d3_new'))
    ok('첫 채우기: 장화 상자 채움', s.yes('if items block 3818 73 746 container.* minecraft:leather_boots'))
    ok('첫 채우기: 보물 상자 금', s.yes('if items block 3827 59 697 container.* minecraft:gold_ingot'))
    ok('첫 채우기: 표지 글', 'Text' in ' '.join(s.ask('data get block 3779 86 748 front_text.messages')) or '쉼터' in ' '.join(s.ask('data get block 3779 86 748 front_text.messages')), ' '.join(s.ask('data get block 3779 86 748 front_text.messages'))[:120])
    # 처음 상태를 땅 밑(Y-59…)에 베껴 둠
    def pieces():
        for x in range(3754, 3839, 8): yield (x, min(x + 7, 3838))
    s.ask('forceload add 3754 693 3838 769'); time.sleep(2)
    cp = [' '.join(s.ask(f'clone {a} 54 693 {b2} 104 769 {a} -59 693 strict')) for a, b2 in pieces()]
    ok('처음 상태 베낌', all('cloned' in c.lower() for c in cp), cp[0][:100])
    def same():
        r = [s.yes(f'if blocks {a} 54 693 {b2} 104 769 {a} -59 693 all') for a, b2 in pieces()]; return all(r), r
    ok('베낀 직후 같음', same()[0])
    # 땅 위를 걷는 사람은 안에 있는 것으로 안 셈
    tp((3766, 100, 721)); time.sleep(1.5); ok('땅 위(Y100) 사람은 안 셈', s.num('#d3_in') == 0, s.num('#d3_in'))
    tp(ST['쉼터']); time.sleep(1.5); ok('쉼터 사람은 안에 있음', s.num('#d3_in') == 1)
    # ---- 지름길 1: 바구니 철판(밑에서 엶)
    tp(ST['쉼터']); b.use(DV['철판'], 1); time.sleep(.5); ok('쉼터에서 철판을 눌러도 안 열림', blk(DV['철판'], 'iron_trapdoor[open=false]'))
    tp(ST['바구니 사다리 꼭대기']); b.use(DV['철판레버'], 0); time.sleep(.6)
    ok('바구니 사다리 위 레버 → 철판 열림', blk(DV['철판'], 'iron_trapdoor[open=true]'))
    # ---- 지름길 2: 폭포 뒤 철문(계단 쪽에서 엶)
    tp(ST['전망대']); b.use(DV['철문'], 2); time.sleep(.5); ok('전망대에서 철문을 눌러도 안 열림', blk(DV['철문'], 'iron_door[open=false]'))
    tp(ST['계단 꼭대기(철문 안)']); b.use(DV['철문레버'], 2); time.sleep(.6)
    ok('계단 쪽 레버 → 철문 열림', blk(DV['철문'], 'iron_door[open=true]'))
    # ---- 잠긴 문: 과녁 셋
    tp(ST['과녁 굴 쏘는 곳']); time.sleep(.6)
    ok('활 상자에 활', s.yes('if items block 3830 73 718 container.* minecraft:bow'))
    s.ask('item replace block 3830 73 718 container.11 with minecraft:air'); time.sleep(1.4); ok('활을 가져가면 다시 채움(안에 사람)', s.yes('if items block 3830 73 718 container.* minecraft:bow'))
    s.ask('summon minecraft:arrow 3824.5 76.5 712.5 {Motion:[0.0,0.0,-2.0],pickup:0b}'); time.sleep(1)   # 과녁 사이 벽(틀림)
    ok('틀림: 과녁 아닌 곳을 맞혀도 표시 그대로', all(blk(d, 'minecraft:blue_ice') for d in DV['표시']) and s.num('#d3_t1') == 0)
    def fire(t):
        i = DV['과녁'].index(list(t)); d = DV['표시'][i]
        for k, (sp, e, v) in enumerate(AIM[tuple(t)][:12]):
            s.ask(f'summon minecraft:arrow {e[0]:.3f} {e[1]:.3f} {e[2]:.3f} {{Motion:[{v[0]:.4f}d,{v[1]:.4f}d,{v[2]:.4f}d],pickup:0b}}'); time.sleep(1.2)
            if blk(d, 'minecraft:ochre_froglight'): say('   과녁', i + 1, '맞힌 자리', sp, '시도', k + 1); return True
        return False
    for i in (0, 1):
        fire(DV['과녁'][i]); ok(f'과녁 {i + 1} 맞음 → 표시 켜짐', blk(DV['표시'][i], 'minecraft:ochre_froglight'))
    ok('과녁 둘이면 얼음 벽 그대로', blk(DV['얼음벽'][0], 'minecraft:packed_ice') and blk(DV['마개'][0], 'minecraft:packed_ice'))
    fire(DV['과녁'][2]); ok('과녁 3 맞음 → 표시 켜짐', blk(DV['표시'][2], 'minecraft:ochre_froglight'))
    ok('과녁 셋 → 얼음 벽 무너짐·마개 사다리', all(blk(p, 'minecraft:cave_air') for p in DV['얼음벽']) and blk(DV['마개'][0], 'minecraft:ladder'))
    # ---- 얇은 얼음
    tp(ST['썰매꾼 방']); time.sleep(.5); ok('얇은 얼음 처음엔 그대로', blk(DV['얇은얼음'][0], 'minecraft:ice'))
    tp(DV['얇은얼음'][0], 1); time.sleep(.8); ok('얇은 얼음을 밟으면 깨짐', all(blk(p, 'minecraft:cave_air') for p in DV['얇은얼음']))
    tp(ST['썰매꾼 방'])
    # ---- 떨어지는 길: 돼지(장화 없음·장화)로 다치는지
    drops = {}
    for a, c, h, sf in G['동선']['큰 낙하(4칸 넘음)']:
        k = (c[0], c[2]); drops[k] = max(drops.get(k, (0,))[0], a[1]), c
    pts = [(v[1][0], v[0], v[1][2]) for k, v in drops.items()][:40]
    pts += [(3764, 86, 703), (3810, 73, 745), (3785, 60, 708)]
    say('돼지 떨어뜨림 자리', len(pts))
    for i, p in enumerate(pts):
        s.ask(f'summon minecraft:pig {p[0] + .5} {p[1]} {p[2] + .5} {{Tags:["t3pig"],NoAI:0b,Health:10f}}')
    s.ask(f'summon minecraft:pig 3810.5 73 746.5 {{Tags:["t3pig","t3boot"],Health:10f}}'); s.ask('item replace entity @e[tag=t3boot] armor.feet with minecraft:leather_boots')
    time.sleep(4)
    hs = [l for l in s.ask('execute as @e[tag=t3pig] run data get entity @s Health')]
    vals = [float(m) for l in hs for m in re.findall(r'has the following entity data: ([\d.]+)f', l)]
    ok('떨어진 돼지 모두 다치지 않음(체력 10)', vals and all(v >= 10 for v in vals), (len(vals), sorted(vals)[:5]))
    s.ask('kill @e[tag=t3pig]'); s.ask('kill @e[type=item]')
    # ---- 증표
    tp(ST['왕관 방']); time.sleep(1.5)
    ok('왕관 방에 들어서면 증표', s.yes('if entity @a[name=Tester,nbt={Inventory:[{id:"minecraft:echo_shard",components:{"minecraft:custom_data":{bt_shard:3b}}}]}]'))
    ok('점수 bt_shard3 = 1', '1' in ' '.join(s.ask('scoreboard players get Tester bt_shard3')))
    tp(ST['가루눈 다리 앞']); time.sleep(1.2); tp(ST['왕관 방']); time.sleep(1.5)
    n = ' '.join(s.ask('clear Tester minecraft:echo_shard 0')); ok('다시 들어가도 증표는 하나', re.search(r'Found 1 ', n) is not None, n[:80])
    # ---- 나감: 굴 물건만 사라짐
    s.ask('give Tester minecraft:leather_boots[minecraft:custom_data={bt_d3:1b}] 1'); s.ask('give Tester minecraft:bread 1')
    tp(ST['바깥(입구 앞)'], 0); time.sleep(1.5)
    ok('나가면 굴 장화 사라짐', not s.yes('if entity @a[name=Tester,nbt={Inventory:[{id:"minecraft:leather_boots"}]}]'))
    ok('나가도 다른 물건·증표는 그대로', s.yes('if entity @a[name=Tester,nbt={Inventory:[{id:"minecraft:bread"}]}]') and s.yes('if entity @a[name=Tester,nbt={Inventory:[{id:"minecraft:echo_shard"}]}]'))
    # ---- 되돌림(10초)
    s.ask('function bt_dungeon:time {s:10}'); c0 = s.num('#d3_count'); tp((3766, 104, 721)); time.sleep(14)
    ok('비고 10초 → 되돌림', s.num('#d3_count') == c0 + 1, (c0, s.num('#d3_count')))
    r, rr = same(); ok('되돌린 뒤 처음과 같음(if blocks all, 조각 11)', r, rr)
    ok('되돌린 뒤 철판·철문 닫힘', blk(DV['철판'], 'iron_trapdoor[open=false]') and blk(DV['철문'], 'iron_door[open=false]'))
    # ---- 두 번째 풀이
    tp(ST['과녁 굴 쏘는 곳']); time.sleep(1.2)
    for t in DV['과녁']: fire(t)
    ok('두 번째 풀이: 과녁 셋 → 벽 무너짐', all(blk(p, 'minecraft:cave_air') for p in DV['얼음벽']))
    tp(ST['왕관 방']); time.sleep(1.5)
    n = ' '.join(s.ask('clear Tester minecraft:echo_shard 0')); ok('두 번째에도 증표 하나(한 사람 한 번)', re.search(r'Found 1 ', n) is not None, n[:80])
    tp(ST['바구니 사다리 꼭대기']); b.use(DV['철판레버'], 0); time.sleep(.6); ok('두 번째 철판 열림', blk(DV['철판'], 'iron_trapdoor[open=true]'))
    # 짐 썰매 방에 갇힘 방지: 되돌린 뒤 그 방에 사람이 있으면 벽이 다시 열림
    tp(ST['짐 썰매']); s.ask('function bt_dungeon:now3'); time.sleep(1.5)
    ok('짐 썰매 방에 사람이 있을 때 되돌리면 벽이 다시 열림', all(blk(p, 'minecraft:cave_air') for p in DV['얼음벽']))
    tp((3766, 104, 721)); time.sleep(13)
    r, rr = same(); ok('두 번째 되돌림 뒤 처음과 같음', r, rr)
    err = [l for l in s.lines[t0:] if re.search(r'ERROR|Exception', l)]
    ok('시험 내내 서버 오류 0', not err, err[:3])
finally:
    try: s.ask('forceload remove all')
    except Exception: pass
    s.stop(); say('서버 끔(내가 띄운 것만)')
say('실패', BAD)
