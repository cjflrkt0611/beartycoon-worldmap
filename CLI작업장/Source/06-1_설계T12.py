"""06-1 T12 설계(읽기만): 높이 따라 오는 눈 바이옴 → 둘레 따뜻한 바이옴(바이옴만, 블록 0).
규칙(B2 결과로 굳힌 것): 눈 바닥 없는 4칸 칸은 지면 위 층에 기온 0.3 이하(+강수) 바이옴 0.
 - 지면에 닿는 층(칸 안 지면 최저−4 ~ 최고+8)은 지금 바이옴 그대로(풀색·안개 유지, 지면 Y112 아래라 지면에서는 비)
 - 그 위 층만 05-0B3 방식(비틀린 최근접)으로 둘레의 따뜻한 바이옴으로. 바뀌는 층의 바닥 높이는 칸마다 노이즈로 0–8칸 흔듦(평평한 판 없음)
 - 지면 층에 snowy_slopes 가 남았는데 눈 바닥이 없는 칸은 기둥 전체를 따뜻한 바이옴으로(지면에서 눈이 오므로)
지면 높이는 06-1 설계 뒤 높이(NG)로 잰다. 입력: Editing/06-1_3D바이옴_전.npz, 06-1_설계.npz, 06-1_전판독.npz
출력: Editing/06-1_T12.npz (NB: (1024,512,96) uint8, 255 = 그대로), QA/06-1_T12설계.json
실행: python -I Source/06-1_설계T12.py"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import noise2
ED = WS/'Editing'; QA = WS/'QA'
t0 = time.time()
D3 = np.load(ED/'06-1_3D바이옴_전.npz'); B = D3['B']; names = json.loads((ED/'06-1_3D바이옴_전_이름.json').read_text(encoding='utf8'))
BINFO = json.loads((ED/'05-0A_바이옴정보.json').read_text(encoding='utf8'))
def st(n): return n.split(':', 1)[1] if ':' in n else n
cold = np.zeros(256, bool)
for i, n in enumerate(names):
    b = BINFO.get(st(n)); cold[i] = b is not None and b['기온'] <= 0.3 and bool(b['강수'])
SNOWYS = names.index('minecraft:snowy_slopes') if 'minecraft:snowy_slopes' in names else -1
A = np.load(ED/'06-1_전판독.npz'); NMb = json.loads((ED/'06-1_전이름.json').read_text(encoding='utf8'))
gn = np.array(NMb['블록'])[A['gid']]; cv = np.array(NMb['블록'])[A['cov']]
DS = np.load(ED/'06-1_설계.npz'); NG = DS['NG'].astype(np.int32)
HC, WC = 1024, 512
G = NG[:4096, :2048]
snow = (np.isin(gn, ['snow_block', 'powder_snow']) | (cv == 'snow'))[:4096, :2048]
gmin = G.reshape(HC, 4, WC, 4).min((1, 3)); gmax = G.reshape(HC, 4, WC, 4).max((1, 3))
scell = snow.reshape(HC, 4, WC, 4).any((1, 3))
valid = (B != 255)
ly = np.arange(96)*4-64                    # 층 바닥 Y
# 지면 층 윗끝(층 번호) + 0–2층(0–8칸) 노이즈 흔들림
jit = noise2(np.arange(WC, dtype=float), np.arange(HC, dtype=float), 3.0, 61201)
jl = np.clip(np.round((jit+1)*1.25), 0, 2).astype(int)
Ltop = np.clip((gmax+8+64)//4, 0, 95)+jl
Lbot = np.clip((gmin-4+64)//4, 0, 95)
C = cold[B] & valid
L = np.arange(96)[None, None, :]
above = L > Ltop[..., None]
groundL = (L >= Lbot[..., None]) & (L <= Ltop[..., None]-jl[..., None])
# 대상
fix_up = C & above & ~scell[..., None]
ss_ground = (B == SNOWYS) & groundL & ~scell[..., None]
col_ss = ss_ground.any(2)
fix_col = C & col_ss[..., None]           # snowy_slopes 지면 칸: 기둥의 추운 층 전부
FIX = fix_up | fix_col
# 따뜻한 출처: 지면 층 바이옴(칸 최고 지면 층)이 춥지 않은 칸
lg = np.clip((gmax+64)//4, 0, 95)
bg = np.take_along_axis(B, lg[..., None], 2)[..., 0]
warm = valid[..., 0] & ~cold[bg] & (bg != 255)
_, (iz, ix) = nd.distance_transform_edt(~warm, return_indices=True)
wz = 5*noise2(np.arange(WC, dtype=float), np.arange(HC, dtype=float), 5.0, 61202); wx = 5*noise2(np.arange(WC, dtype=float), np.arange(HC, dtype=float), 5.0, 61203)
zz, xx = np.mgrid[0:HC, 0:WC]
z2 = np.clip(np.round(zz+wz), 0, HC-1).astype(int); x2 = np.clip(np.round(xx+wx), 0, WC-1).astype(int)
src = bg[iz[z2, x2], ix[z2, x2]]
src = np.where(cold[src], bg[iz, ix], src)
NB = np.full(B.shape, 255, np.uint8)
NB[FIX] = np.broadcast_to(src[..., None], B.shape)[FIX]
assert not cold[NB[FIX]].any()
# 수
def cnt_above(Bx):
    Cx = cold[Bx] & (Bx != 255)
    return (Cx & above & ~scell[..., None]).any(2)
nb_full = np.where(NB != 255, NB, B)
before = cnt_above(B); after = cnt_above(nb_full)
gl_b = (C & groundL).any(2) & ~scell; gl_a = (cold[nb_full] & (nb_full != 255) & groundL).any(2) & ~scell
RS = [f'r.0.{z}' for z in range(4)] + [f'r.1.{z}' for z in range(5)] + [f'r.2.{z}' for z in range(8)] + [f'r.3.{z}' for z in range(5)]
per = {}
for rn in RS:
    rx, rz = map(int, rn.split('.')[1:3]); s = (slice(rz*128, rz*128+128), slice(rx*128, rx*128+128))
    ub = dict(zip(*np.unique(B[s][FIX[s]], return_counts=True))); un = dict(zip(*np.unique(NB[s][FIX[s]], return_counts=True)))
    per[rn] = dict(높이눈칸_전=int(before[s].sum()), 높이눈칸_후=int(after[s].sum()), 지면층추운칸_전=int(gl_b[s].sum()), 지면층추운칸_후=int(gl_a[s].sum()),
                   snowy_slopes지면칸=int(col_ss[s].sum()), 바뀐층칸=int(FIX[s].sum()),
                   바뀐바이옴_전={names[k]: int(v) for k, v in ub.items()}, 바뀐바이옴_후={names[k]: int(v) for k, v in un.items()})
OUT = dict(설명='높이눈칸 = 눈 바닥 없는 4칸 칸 중 지면 층 위(지면 최고+8 위) 어디든 기온 0.3 이하 바이옴이 있는 칸. 지면층추운칸 = 지면 층(지면 −4 ~ +8)에 추운 바이옴이 있는 칸(windswept·taiga 는 지면 Y112 아래라 비, 그대로 둠)',
           합계=dict(높이눈칸_전=int(before.sum()), 높이눈칸_후=int(after.sum()), 지면층추운칸_전=int(gl_b.sum()), 지면층추운칸_후=int(gl_a.sum()),
                   snowy_slopes지면칸=int(col_ss.sum()), 바뀐층칸=int(FIX.sum()), 바뀐4칸기둥=int(FIX.any(2).sum()),
                   지면층최고Y_바뀐기둥_중앙값=int(np.median(gmax[FIX.any(2)])) if FIX.any() else None),
           리전=per)
np.savez_compressed(ED/'06-1_T12.npz', NB=NB)
(ED/'06-1_T12_이름.json').write_text(json.dumps(names, ensure_ascii=False), encoding='utf8')
(QA/'06-1_T12설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(OUT['합계'], ensure_ascii=False), f'{time.time()-t0:.0f}s')
