"""17-0 오브제 걷기(12/15 사용자 "월드맵에서 오브제 건축물들 다 지워주고").
대상 = 설치 기록 중 설치 메뉴 묶음 '오브제'(b041–b050 역할 조형물)만. 다른 건물 칸은 건드리지 않음.
 1) 설계도 칸 가운데 세계 블록 이름이 같은 칸만 걷음: 발 높이 위 → 빈칸.
 2) 발 아래(땅에 묻힌 받침) → 둘레 땅 윗면에서 가장 많은 블록(윗면), 그 밑은 흙.
 3) 설치 기록에서 그 줄만 지움.
실행: python -I -X utf8 17-0_오브제걷기.py [plan|write]"""
import sys, gzip, json, subprocess, collections, shutil
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
def game(): return b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower()
if MODE == 'write' and game(): sys.exit('게임이 켜져 있어 쓰지 않음')
p = WS/'Source/14-2_바람다시놓기.py'; s = p.read_text(encoding='utf8'); g = {'__file__': str(p), '__name__': 'x'}
argv, sys.argv = sys.argv, ['x', 'plan']
exec(compile(s[:s.index('# ---------------------------------------------------------------- 설치 기록')], 'h', 'exec'), g); sys.argv = argv
F = L.AW/'data/bt_place/command_storage.dat'
fname, root = io.parse(gzip.decompress(F.read_bytes()))
box = root['data'][1]['contents'][1]['s'][1]; LOG = box['log'][1][1]
MENU = {m['n']: m for m in json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))}
T = [i for i, e in enumerate(LOG) if MENU.get(e['n'][1], {}).get('g') == '오브제']
BK = WS/'백업/17-0/오브제_전'; QA = WS/'QA/17-0'; QA.mkdir(parents=True, exist_ok=True)
regs = set(); rep = []
for i in T:
    e = LOG[i]; m = MENU[e['n'][1]]
    A = tuple(io.gint(e, k) for k in 'xyz'); R = io.gint(e, 'r') % 4; mi = io.gint(e, 'm')
    C = [c for c in g['cells_of'](g['SCH']/f"{m['stem']}.schem", A, R, mi) if not c[4]]
    xs = [c[0] for c in C]; zs = [c[2] for c in C]
    V, (vx, vz) = L.read_box(min(xs)-4, min(zs)-4, max(xs)+4, max(zs)+4); V0 = V.copy(); N = io.REG.names
    hit = [(x, y, z) for x, y, z, v, _ in C if N[V[y+64, z-vz, x-vx]] == N[v]]
    miss = collections.Counter((N[v], N[V[y+64, z-vz, x-vx]]) for x, y, z, v, _ in C if N[V[y+64, z-vz, x-vx]] != N[v])
    foot = A[1]; col = {(x, z) for x, _, z in hit}
    ring = collections.Counter()
    for x in range(min(xs)-3, max(xs)+4):
        for z in range(min(zs)-3, max(zs)+4):
            if (x, z) not in col: ring[io.REG.keys[V[foot-1+64, z-vz, x-vx]]] += 1
    GR = io.REG.get('grass_block', snowy='false'); DIRT = io.REG.get('dirt'); AIR = io.AIR
    for x, y, z in hit: V[y+64, z-vz, x-vx] = AIR if y >= foot else (GR if y == foot-1 else DIRT)
    N = io.REG.names
    for x, z in col:
        if N[V[foot-1+64, z-vz, x-vx]] == 'dirt' and N[V[foot+64, z-vz, x-vx]] == 'air': V[foot-1+64, z-vz, x-vx] = GR
    under = collections.Counter(N[V[foot-1+64, z-vz, x-vx]] for x, z in col)
    above = collections.Counter(N[V[y+64, z-vz, x-vx]] for x, z in col for y in range(foot, foot+14)); above.pop('air', None)
    D = V != V0
    for k, j in zip(*np.nonzero(D.any(0))): regs.add(((j+vx)//512, (k+vz)//512))
    rep.append(dict(기록=i, 이름=m['label'], 기준=A, 설계칸=len(C), 걷음=len(hit), 안맞음=[f'{a}→{b}:{n}' for (a, b), n in miss.items()], 밑땅=dict(under), 위남음=dict(above), 둘레=ring.most_common(6)))
    print(rep[-1])
    if MODE == 'write':
        BK.mkdir(parents=True, exist_ok=True)
        for rx, rz in regs:
            f = f'r.{rx}.{rz}.mca'
            if not (BK/f).exists(): shutil.copy2(L.AR/f, BK/f)
        if not (BK/F.name).exists(): shutil.copy2(F, BK/F.name)
        L.write_box(V, V0, (vx, vz))
        W, _ = L.read_box(min(xs)-4, min(zs)-4, max(xs)+4, max(zs)+4); print('  다시 읽기 불일치', int((np.array(io.REG.keys, object)[W] != np.array(io.REG.keys, object)[V]).sum()))
if MODE == 'write':
    n0 = len(LOG); et = box['log'][1][0]
    box['log'] = (9, (et, [e for i, e in enumerate(LOG) if i not in set(T)]))
    F.write_bytes(gzip.compress(io.serialize(fname, root)))
    _, r2 = io.parse(gzip.decompress(F.read_bytes())); print('설치 기록', n0, '→', len(r2['data'][1]['contents'][1]['s'][1]['log'][1][1]))
print('대상', len(T), '리전', sorted(regs))
json.dump(rep, open(QA/f'오브제걷기_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
