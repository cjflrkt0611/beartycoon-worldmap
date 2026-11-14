"""04-1B 검수(저장된 작업장 월드 다시 읽기): 리전 해시, 편집 목록 = 저장 결과, 새 물 위치·두께, 바깥 물 변경 0, 복구 면 자동 검사(직선·평평함·같은 높이 띠),
보존(적용 기록), 동굴·다리·시간·로더 결과 모음 → QA/04-1B_검수.json
실행: python -I Source/04-1B_검수.py"""
import sys, json, time, hashlib, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_restore import ground, rect, crop2, arrays
ED = WS/'Editing'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
R = {}
# ---------------- 해시
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
BJ = json.loads((QA/'04-1B_백업.json').read_text(encoding='utf8'))['리전']
cur = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in REGION.glob('*.mca')}
diff_ref = sorted(r for r in cur if REF.get(r) != cur[r])
R['해시'] = dict(작업장리전수=len(cur), 이전목록과다른리전=diff_ref, 그중허용7밖=[r for r in diff_ref if r[:-4] not in ALLOW41],
                백업불변=all(hashlib.sha256((BK41/r).read_bytes()).hexdigest() == v['백업해시'] for r, v in BJ.items()),
                백업과다른리전=sorted(r for r in BJ if cur.get(r) != BJ[r]['백업해시']),
                변경리전파일=[l.strip() for l in (WS/'산출물/04-1B_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()])
log('해시', R['해시'])
# ---------------- 부분별: 저장 = 편집, 새 물, 바깥 물
PARTS = ['E1', 'E3', 'E4', '동굴1', '동굴2', '다리5', '다리3', '다리6', 'C다리']
R['부분'] = {}
for p_ in PARTS:
    e, old, Z = load_edits(ED/f'04-1B_편집_{p_}.npz')
    x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
    V0 = load_box(x0, z0, x1, z1, y0, y1)
    V = load_box(x0, z0, x1, z1, y0, y1, src=REGION)
    P = props()
    d = V != V0
    Vexp = V0.copy(); Vexp[e[:, 1]-y0, e[:, 2]-z0, e[:, 0]-x0] = e[:, 3]
    mism = int((V != Vexp).sum())
    neww = d & P['water'][V]
    oldw = d & P['water'][V0]
    # 바깥 = 저장 후 열마다 맨 위 고체(또는 물)보다 위의 공기(하늘에 드러난 공기). 동굴 개구부(균열·운석 구멍·입구·창) 둘레 6칸 열은 뺀다(의도한 개구부)
    solw = P['solid'][V] | P['water'][V]
    topf = V.shape[0]-1-np.argmax(solw[::-1], axis=0)
    Y = np.arange(V.shape[0])[:, None, None]
    outside = (Y > topf[None]) & ~solw
    if p_ in ('동굴1', '동굴2'):
        M = json.loads((ED/f'04-1B_{p_}_meta.json').read_text(encoding='utf8'))
        opn = np.zeros(V.shape[1:], bool)
        for mk in M['marks']:
            if mk[0] in ('입구', '창', '구멍'):
                xx, zz = mk[1]-x0, mk[3]-z0; rr_ = 14 if mk[0] != '구멍' else 12
                opn[max(zz-rr_, 0):zz+rr_+1, max(xx-rr_, 0):xx+rr_+1] = True
        outside &= ~opn[None]
    dist = nd.distance_transform_edt(~outside) if neww.any() else None
    r = dict(바뀐칸=int(d.sum()), 편집과불일치=mism, 새물칸=int(neww.sum()), 원래물칸바뀜=int(oldw.sum()))
    if neww.any():
        r['새물_바깥공기까지최소'] = round(float(dist[neww].min()), 1)
        r['새물_바깥6칸미만'] = int((neww & (dist < 6)).sum())
    R['부분'][p_] = r
    log(p_, r)
# ---------------- 복구 면 자동 검사(저장 후): 직선 경계·평평함·같은 높이 띠, 둘레 자연 절벽과 비교
def face_metrics(V, y0, cols2, ys=(100, 120, 140, 160, 180, 200)):
    P = props(); sol = P['solid'][V] & ~P['plant'][V]
    out = {}
    runs = []; rough = []
    for yy in ys:
        m = sol[yy-y0] & cols2
        if m.sum() < 30: continue
        edge = m & ~nd.binary_erosion(m) & nd.binary_dilation(~sol[yy-y0], iterations=1)
        best = 0
        for (dz, dx) in ((0, 1), (1, 0), (1, 1), (1, -1)):
            cur = edge.copy(); k = 1
            while cur.any() and k < 60:
                sh = np.zeros_like(edge)
                zs = slice(max(dz, 0), edge.shape[0]+min(dz, 0) if dz < 0 else edge.shape[0]); zs0 = slice(0, edge.shape[0]-dz) if dz >= 0 else slice(-dz, edge.shape[0])
                if dx >= 0: xs = slice(dx, edge.shape[1]); xs0 = slice(0, edge.shape[1]-dx)
                else: xs = slice(0, edge.shape[1]+dx); xs0 = slice(-dx, edge.shape[1])
                sh[zs, xs] = edge[zs0, xs0] if dz >= 0 else 0
                cur = cur & np.roll(np.roll(edge, -dz*k, 0), -dx*k, 1)
                if cur.any(): k += 1
            best = max(best, k)
        runs.append(best)
    # 같은 높이 띠: 면 칸 중 위가 공기이고 바깥 옆이 공기인 '턱 윗면' Y 분포
    air = ~sol
    up_air = np.zeros_like(sol); up_air[:-1] = air[1:]
    side_air = np.zeros_like(sol)
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): side_air |= np.roll(air, sh, ax)
    ledge = sol & up_air & side_air & cols2[None]
    ly = np.nonzero(ledge)[0]+y0
    ly = ly[(ly > 90) & (ly < 205)]
    if ly.size:
        vals, cnt = np.unique(ly, return_counts=True)
        out['턱윗면칸'] = int(ly.size); out['한높이최대비율'] = round(float(cnt.max()/ly.size), 3); out['최빈높이'] = int(vals[np.argmax(cnt)])
        # 기대값(고르게 퍼졌을 때)과 비교
        out['고른분포기대비율'] = round(1/max(1, len(vals)), 3)
    out['수평단면_가장긴직선경계'] = runs
    return out
A = arrays()
FACE = {}
for p_, rc in (('E4', (4893, 2236, 5205, 2398)), ('동굴2', (5268, 2108, 5592, 2292))):
    Z = np.load(ED/f'04-1B_편집_{p_}.npz', allow_pickle=True)
    x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
    V0 = load_box(x0, z0, x1, z1, y0, y1); V = load_box(x0, z0, x1, z1, y0, y1, src=REGION)
    class Bx: pass
    bx = Bx(); bx.x0, bx.z0, bx.nx, bx.nz = x0, z0, x1-x0, z1-z0
    r_ = rect(bx, *rc)
    b1 = crop2(A['b1'], bx); tgt = crop2(A['g_after'], bx)
    g_before = ground(type('B', (), dict(V=V0, y0=y0, ny=V0.shape[0]))())
    fill = r_ & (b1 >= 150) & (tgt-g_before >= 2)
    band = nd.binary_dilation(fill, iterations=6) & ~nd.binary_erosion(fill, iterations=8) & r_
    # 비교용: 같은 고원의 손대지 않은 절벽(복구 범위 밖, 몸체 가장자리 띠)
    body_now = ground(type('B', (), dict(V=V0, y0=y0, ny=V0.shape[0]))()) >= 150
    ref = nd.binary_dilation(body_now, iterations=6) & ~nd.binary_erosion(body_now, iterations=8) & ~nd.binary_dilation(fill, iterations=12)
    FACE[p_+('(E5)' if p_ == '동굴2' else '')] = dict(복구면=face_metrics(V, y0, band), 비교_손대지않은절벽=face_metrics(V0, y0, ref))
    log('면', p_, FACE[p_+('(E5)' if p_ == '동굴2' else '')])
# E2 벽(사다리 자리 벽면)
Z = np.load(ED/'04-1B_편집_동굴2.npz', allow_pickle=True)
x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
V0 = load_box(x0, z0, x1, z1, y0, y1); V = load_box(x0, z0, x1, z1, y0, y1, src=REGION)
class Bx: pass
bx = Bx(); bx.x0, bx.z0, bx.nx, bx.nz = x0, z0, x1-x0, z1-z0
wz = rect(bx, 5332, 2238, 5372, 2264)
FACE['E2벽'] = dict(후=face_metrics(V, y0, wz, ys=(100, 120, 140, 160, 180, 200)), 전=face_metrics(V0, y0, wz, ys=(100, 120, 140, 160, 180, 200)))
log('면 E2', FACE['E2벽'])
R['복구면'] = FACE
# ---------------- 모음
for k, f in (('적용', '04-1B_적용_기록.json'), ('동굴1', '04-1B_동굴1_검사_저장후.json'), ('동굴2', '04-1B_동굴2_검사_저장후.json'), ('다리', '04-1B_다리검사_저장후.json'),
             ('시간', '04-1B_시간.json'), ('로더', '04-1B_로더_표본.json'), ('설계복구', '04-1B_설계_복구.json'), ('설계동굴1', '04-1B_설계_동굴1.json'),
             ('설계동굴2', '04-1B_설계_동굴2.json'), ('설계다리', '04-1B_설계_다리.json')):
    p = QA/f
    if p.exists():
        J = json.loads(p.read_text(encoding='utf8'))
        if k.startswith('설계동굴'): J = {kk: vv for kk, vv in J.items() if kk not in ('marks',)}
        R[k] = J
(QA/'04-1B_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
