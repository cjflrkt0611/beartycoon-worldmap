r"""3·4호 길찾기형 서버 시험: python -I -X utf8 시험34.py <N>  (준비34.py <N> 뒤). 결과 <N>/시험<N>_결과.json, 서버 기록 <N>/서버/out.log.
봇(봇.py, 진짜 플레이어 묶음)으로 증표·레버를, 콘솔 명령으로 블록을 본다. 끝에 자기가 띄운 서버만 stop."""
import subprocess, time, os, sys, json, re
from pathlib import Path
N = sys.argv[1]; HERE = Path(__file__).resolve().parent; D = HERE / N; SRV = D / '서버'; sys.path.insert(0, str(HERE)); import 봇34 as 봇
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
LOG = SRV / 'out.log'; RES = []; NQ = [0]; PORT = 25700 + int(N)
CELLS = json.load(open(D / f'칸_{N}.json', encoding='utf8'))
CFG = {
 '3': dict(fl=(3744, 688, 3839, 783), new='#d3_new', cnt='#d3_count', shard='bt_shard3', room=(3823.5, 11, 697.5), out=(3766.5, 54, 735.5), inside=(3786.5, 38, 750.5),
           sign=((3812, 25, 744), '얼음 구멍'), chest=((3818, 25, 746), 'gold_nugget'),
           lever=((3799, 38, 713), 'south', (3799.5, 38, 714.5), [(3800, 38, 714, 'minecraft:iron_door[open=true]')], [(3800, 38, 714, 'minecraft:iron_door[open=false]')])),
 '4': dict(fl=(1776, 4352, 1871, 4431), new='#d4_new', cnt='#d4_count', shard='bt_shard4', room=(1850.5, 1, 4390.5), out=(1838.5, 34, 4428.5), inside=(1838.5, 23, 4403.5),
           sign=((1797, 14, 4408), '마른 계단'), chest=((1805, 1, 4356), 'gold_ingot'),
           lever=((1847, 2, 4386), 'east', (1849.5, 1, 4386.5), [(1845, 23, 4384, 'minecraft:iron_trapdoor[open=true]')], [(1845, 23, 4384, 'minecraft:iron_trapdoor[open=false]')])),
}[N]
p = subprocess.Popen([J, '-Xmx1024M', '-Dfile.encoding=UTF-8', '-Dstdin.encoding=UTF-8', '-cp', (SRV / 'cp.txt').read_text().strip(), 'net.minecraft.server.Main', '--nogui'], cwd=SRV,
                     stdin=subprocess.PIPE, stdout=open(LOG, 'w', encoding='utf8'), stderr=subprocess.STDOUT)
(SRV / 'pid.txt').write_text(str(p.pid))
def text(): return LOG.read_text(encoding='utf8', errors='replace')
def cmd(c): p.stdin.write((c + '\n').encode('utf8')); p.stdin.flush(); time.sleep(0.03)
def q(c, wait=3.0):
    NQ[0] += 1; t = f'Q{NQ[0]}'; cmd(f'execute if {c} run say {t}=1'); cmd(f'execute unless {c} run say {t}=0'); t0 = time.time()
    while time.time() - t0 < wait:
        m = re.search(rf'\b{t}=(\d)', text())
        if m: return m.group(1) == '1'
        time.sleep(0.05)
def val(c, pat, wait=3.0):
    n = len(text()); cmd(c); t0 = time.time()
    while time.time() - t0 < wait:
        m = re.search(pat, text()[n:])
        if m: return m.group(1)
        time.sleep(0.05)
def score(n, o='bt_dg'):
    v = val(f'scoreboard players get {n} {o}', r'has (-?\d+) \[|(Can.t get value)'); return int(v) if v not in (None,) and v.lstrip('-').isdigit() else None
def R(name, ok, **k): RES.append(dict(시험=name, 결과='통과' if ok else '실패', **k)); print(('✓ ' if ok else '✗ ') + name, k if k else '', flush=True)
def cells_ok(tag):
    bad = []
    for c in CELLS:
        st = c['후'].replace('minecraft:', '')
        if not q(f"block {c['x']} {c['y']} {c['z']} minecraft:{st}", 2): bad.append((c['x'], c['y'], c['z'], st))
    R(f'{tag}: 바꾼 칸 {len(CELLS)}개가 그대로(열린 길)', not bad, 다름=bad[:8]); return not bad
def errs(t): return [l for l in t.splitlines() if re.search(r'ERROR|Failed to load|Unknown function|Incorrect|Expected|Couldn.t|Exception', l)]
def tp(x, y, z): cmd(f'tp Tester {x} {y} {z}'); time.sleep(0.8)
while 'Done (' not in text():
    if p.poll() is not None: sys.exit('서버 시작 실패')
    time.sleep(1)
E0 = errs(text()); R('시작 로그 오류 0', not E0, 오류=E0[:6])
bot = None
try:
    cmd('gamerule send_command_feedback true'); x0, z0, x1, z1 = CFG['fl']; cmd(f'forceload add {x0} {z0} {x1} {z1}')
    t0 = time.time()
    while time.time() - t0 < 30 and score(CFG['new']) != 3: time.sleep(1)
    R('첫 채우기 저절로(#new 2 → 3, 길찾기형 판)', score(CFG['new']) == 3, 값=score(CFG['new']))
    time.sleep(1); cells_ok('첫 채우기 뒤')
    (sx, sy, sz), word = CFG['sign']; sg = val(f'data get block {sx} {sy} {sz} front_text.messages', r'(\[.*\])')
    R(f'표지 새 글({word})', bool(sg and word in sg), 글=sg)
    (cx, cy, cz), item = CFG['chest']; R(f'곁방 상자 보통 보물({item})', bool(q(f'items block {cx} {cy} {cz} container.* minecraft:{item}')))
    if N == '4':
        time.sleep(8)
        wet = [pt for pt in [(1790, 1, 4410), (1785, 1, 4409), (1794, 11, 4410), (1784, 1, 4407), (1784, 1, 4406)] if q(f'block {pt[0]} {pt[1]} {pt[2]} minecraft:water')]
        R('마른 계단·진흙 굴 입구 물 0', not wet, 물=wet)
        R('우물 물 보통(Y12 물, Y13 빈칸)', bool(q('block 1830 12 4390 minecraft:water') and q('block 1830 13 4390 minecraft:cave_air')))
    if N == '3':
        R('눈 다리 눈 블록(밟고 섬)', bool(q('block 3785 10 708 minecraft:snow_block')))
    bot = 봇.Bot('Tester', 776, PORT); time.sleep(1); cmd('gamemode adventure Tester'); cmd('tag Tester add bt_dg_log'); cmd('effect give Tester minecraft:resistance 99999 4 true')
    tp(*CFG['inside']); time.sleep(1.5)
    R('안에 사람 → 손댄 표시', score(f'#d{N}_dirty') == 1)
    tp(*CFG['room']); time.sleep(2)
    R('목적지 증표: 들어서면 받음(점수 1, 물건 1)', score('Tester', CFG['shard']) == 1 and bool(q(f'items entity Tester container.* minecraft:echo_shard[minecraft:custom_data~{{bt_shard:{N}b}}]')))
    cmd('clear Tester minecraft:echo_shard'); tp(*CFG['inside']); time.sleep(1.2); tp(*CFG['room']); time.sleep(2)
    R('증표: 다시 들어와도 또 안 줌', not q('items entity Tester container.* minecraft:echo_shard'))
    (lx, ly, lz), face, stand, opened, closed = CFG['lever']
    tp(*stand); bot.pos = list(stand); bot.use((lx, ly, lz), face); time.sleep(1.2)
    R('지름길 레버(한쪽) → 문 열림', all(q(f'block {a} {b} {c} {s}') for a, b, c, s in opened))
    c0 = score(CFG['cnt']); cmd(f'function bt_dungeon:now{N}'); time.sleep(2)
    R(f'now{N} 오류 없이 되돌림(셈 +1)', score(CFG['cnt']) == (c0 or 0) + 1)
    R(f'now{N} 뒤 지름길 문 닫힘(다음 사람이 다시 엶)', all(q(f'block {a} {b} {c} {s}') for a, b, c, s in closed))
    cells_ok(f'now{N} 뒤')
    cmd('scoreboard players set #reset_sec bt_dg 8'); tp(*CFG['out']); c1 = score(CFG['cnt']); time.sleep(13)
    R('사람이 나가면 저절로 되돌림(시험값 8초)', score(CFG['cnt']) == (c1 or 0) + 1, 셈=(c1, score(CFG['cnt'])))
    cells_ok('저절로 되돌림 뒤')
    R(f'곁방 상자 다시 채움({item})', bool(q(f'items block {cx} {cy} {cz} container.* minecraft:{item}')))
    tp(*CFG['room']); time.sleep(2)
    R('되돌림 뒤에도 증표 또 안 줌(사람마다 한 번)', not q('items entity Tester container.* minecraft:echo_shard'))
    cmd('scoreboard players set #reset_sec bt_dg 300')
except Exception as e:
    import traceback; traceback.print_exc(); R('시험 중 예외', False, 예외=repr(e))
finally:
    E1 = errs(text()); R('시험 내내 서버 오류 0', not [l for l in E1 if l not in E0], 오류=[l for l in E1 if l not in E0][:6])
    try:
        if bot: bot.quit()
    except Exception: pass
    try: cmd('stop'); p.wait(60)
    except Exception: p.kill()
    R('내가 띄운 서버 꺼짐', p.poll() is not None)
    json.dump(RES, open(D / f'시험{N}_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('통과', sum(r['결과'] == '통과' for r in RES), '/', len(RES))
