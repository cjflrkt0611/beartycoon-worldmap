"""04-1B 설계(복구 E1·E3·E4): 백업/04-1 에서 읽어 메모리에서 고치고 편집 목록만 저장한다(월드 쓰기 없음).
- E1 남서 사다리: B3 되돌림(홈 메움) + 사다리·휴식참·울타리 제거
- E3 NW 다리: 상판·난간 블록 제거만(03-1 패드 그대로). 03-1 핵심층·9차 열은 블록 제거 말고 변경 0
- E4 옛 진입 A(S 고원 남면): B1 몸체 높이로 메움 → 절벽면 돌출·홈·비스듬한 층 → 속 굴 메움 → 발치 낙석 산록 → 재질
(E2·E5는 동굴② 설계, E6은 동굴① 설계에서 같은 상자로 처리)
출력: Editing/04-1B_편집_E1.npz, _E3.npz, _E4.npz, QA/04-1B_설계_복구.json
실행: python -I Source/04-1B_설계_복구.py [E1] [E3] [E4]"""
import sys, json, time
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_restore import *

t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
ONLY = [a for a in sys.argv[1:] if a.startswith('E')]
A = arrays()
OUT = {}
DG = np.load(ED/'03-2A_진단.npz'); CORE = DG['core31'] | DG['chg9']

def core2(box):
    return CORE[box.z0:box.z1, box.x0:box.x1]

# ---------------------------------------------------------------- E1
if not ONLY or 'E1' in ONLY:
    b = Box('E1', 4398, 2055, 4444, 2108, 60, 236)
    r = rect(b, 4405, 2062, 4436, 2100)
    ws, b3 = crop2(A['ws'], b), crop2(A['b3'], b)
    n_art = remove_art(b, r, ymin=70)
    m = r & (np.abs(ws-b3) >= 1)
    gnow = ground(b)
    m |= r & (np.abs(gnow-b3) >= 1)
    n_rev = revert_b3(b, m)
    n = save_edits(b, ED/'04-1B_편집_E1.npz')
    OUT['E1'] = dict(방식='B3 되돌림 + 인공 블록 제거', 인공블록제거=n_art, 되돌린열=int(m.sum()), 바뀐칸=n, 핵심층열=int((core2(b) & m).sum()))
    log('E1', OUT['E1'])

# ---------------------------------------------------------------- E3
if not ONLY or 'E3' in ONLY:
    b = Box('E3', 4738, 1258, 4766, 1358, 196, 252)
    r = rect(b, 4744, 1265, 4760, 1352)
    n_art = remove_art(b, r, ymin=200, names=('spruce_planks', 'spruce_slab', 'spruce_fence', 'spruce_stairs', 'spruce_log', 'stripped_spruce_log'))
    # NW 고원 북끝 착지: 다리 상판이 놓였던 끝 열 바로 남쪽 고원 가장자리에 끊긴 바위 턱(1–2칸). 03-1 핵심층·9차 열은 건드리지 않음
    P = props(); g = ground(b)
    core = core2(b)
    lip = 0
    rng = np.random.default_rng(4103)
    for x in range(4747, 4758):
        # 다리가 끝난 Z(상판 최남단) 찾기
        zs = [z for z in range(1300, 1356) if b.tag[:, z-b.z0, x-b.x0].any()]
        if not zs: continue
        zend = max(zs)+1
        for z in range(zend, min(zend+4, b.z1)):
            gy = g[z-b.z0, x-b.x0]
            if gy < 225: continue
            if core[z-b.z0, x-b.x0]: break
            # 고원 가장자리 첫 지면 칸에 바위 1–2칸(띄엄띄엄)
            if rng.random() < 0.65:
                h = 1+int(rng.random() < 0.4)
                for k in range(1, h+1):
                    if P['air'][b.get(x, gy+k, z)] or P['plant'][b.get(x, gy+k, z)]:
                        b.put(x, gy+k, z, S('mossy_cobblestone') if rng.random() < 0.3 else S('andesite'), tag=9); lip += 1
            break
    n = save_edits(b, ED/'04-1B_편집_E3.npz')
    d = b.V != b.V0
    zz, xx = np.nonzero(d.any(0))
    OUT['E3'] = dict(방식='블록 제거 + 착지 끝 바위 턱', 인공블록제거=n_art, 바위턱=lip, 바뀐칸=n,
                     핵심층열_바뀐칸=int(sum(d[:, z, x].sum() for z, x in zip(zz, xx) if core[z, x])),
                     핵심층열_블록제거외=int(sum((d[:, z, x] & (b.V[:, z, x] != AIR)).sum() for z, x in zip(zz, xx) if core[z, x])))
    log('E3', OUT['E3'])

# ---------------------------------------------------------------- E4
if not ONLY or 'E4' in ONLY:
    b = Box('E4', 4880, 2228, 5214, 2406, 60, 232)
    r = rect(b, 4893, 2236, 5205, 2398)
    tgt = crop2(A['g_after'], b); b1 = crop2(A['b1'], b)
    n_art = remove_art(b, r, ymin=70)
    gnow = ground(b)
    body = (b1 >= 150)
    fill = r & body & (tgt-gnow >= 2)
    log('E4 메울 열', int(fill.sum()), '인공 제거', n_art)
    n_fill = fill_body(b, fill, tgt, 4401)
    # 속 굴(옛 회랑): 메운 열 + 둘레 몸체 안 닫힌 빈칸
    n_gal = fill_galleries(b, r & nd.binary_dilation(body, iterations=2), ymin=95)
    log('E4 메움', n_fill, '속 굴', n_gal)
    # 절벽면 거칠게: 메운 열 둘레 5칸, 발치+3 ~ 꼭대기-2
    g2 = ground(b)
    low = nd.minimum_filter(g2, size=17)
    top = nd.maximum_filter(np.where(fill, tgt, g2), size=9)
    Y = b.Y[:, None, None]
    zone = nd.binary_dilation(fill, iterations=5)[None] & (Y >= low[None]+3) & (Y <= top[None]-2) & r[None]
    add_ok = nd.binary_dilation(fill, iterations=3) & r
    n_add, n_cut = roughen(b, zone, 4402, amp=1.0, add_ok=add_ok, cut_ok=fill)
    log('E4 거칠게 +', n_add, '-', n_cut)
    P = props()
    sol = P['solid'][b.V]
    face2d = (ground(b) >= 150) & nd.binary_dilation(fill, iterations=4)
    n_tal = talus(b, face2d, r & ~face2d & (ground(b) < 140), 4403)
    log('E4 산록', n_tal)
    chg = (b.V != b.V0) & P['solid'][b.V]
    paint(b, chg, 4404, donor_top=donor_top_blocks(b, fill), grass_min=np.where(nd.binary_dilation(fill, iterations=2), nd.maximum_filter(np.where(fill, tgt, 0), size=7)-4, 9999))
    n = save_edits(b, ED/'04-1B_편집_E4.npz')
    g3 = ground(b)
    OUT['E4'] = dict(방식='B1 몸체 메움 + 절벽면 노이즈 + 속 굴 메움 + 낙석 산록', 메운열=int(fill.sum()), 메움칸=n_fill, 속굴메움=n_gal, 거칠게_더함=n_add, 거칠게_깎음=n_cut,
                     산록칸=n_tal, 인공블록제거=n_art, 바뀐칸=n, 정상면적Y200_전=int(((gnow >= 200) & r).sum()), 정상면적Y200_후=int(((g3 >= 200) & r).sum()))
    log('E4', OUT['E4'])
    np.savez_compressed(ED/'04-1B_E4_높이.npz', before=gnow.astype(np.int16), after=g3.astype(np.int16), fill=fill, box=np.array([b.x0, b.z0, b.x1, b.z1]))

prev = {}
p = QA/'04-1B_설계_복구.json'
if p.exists(): prev = json.loads(p.read_text(encoding='utf8'))
prev.update(OUT)
p.write_text(json.dumps(prev, ensure_ascii=False, indent=1), encoding='utf8')
log('끝')
