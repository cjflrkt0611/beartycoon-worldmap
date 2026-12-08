"""15-2 독립검토 5: 고침 목록 칸 기준으로 정본 위·아래 블록 확인(읽기만) + 지역별 발높이차 분포."""
import sys, json, collections
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
FX = json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸']
by = collections.defaultdict(list)
for c in FX: by[(c['x']//512, c['z']//512)].append(c)
R = collections.Counter(); S = collections.defaultdict(list)
def samp(k, d):
    R[k] += 1
    if len(S[k]) < 60: S[k].append(d)
SOLIDOK = ('air', 'cave_air', 'snow', 'lantern', 'torch', 'wall_torch')
for (rx, rz), cs in sorted(by.items()):
    V, (X0, Z0) = L.read_box(rx*512, rz*512, rx*512+511, rz*512+511)
    nm = io.REG.names; ks = io.REG.keys
    for c in cs:
        x, y, z = c['x']-X0, c['y']+64, c['z']-Z0; cur = V[y, z, x]; n = nm[cur]
        up, up2, dn = nm[V[y+1, z, x]], nm[V[y+2, z, x]], nm[V[y-1, z, x]]
        R['후 '+n] += 1
        if n == 'dirt_path':
            if up not in SOLIDOK: samp('흙길 위 '+up, (c['x'], c['y']+1, c['z']))
        if n == 'mud_brick_slab':
            if dn in ('air', 'cave_air', 'water') : samp('반블록 밑 빔', (c['x'], c['y'], c['z']))
            if dn != 'dirt': samp('반블록 밑 '+dn, (c['x'], c['y']-1, c['z']))
        if n in ('sand',):
            if dn in ('air', 'cave_air', 'water', 'short_grass', 'snow') or dn.endswith('_slab'): samp('모래 밑 '+dn, (c['x'], c['y']-1, c['z']))
        if n == 'snow':
            if dn in ('air', 'snow', 'cave_air') or dn.endswith('_slab') or dn.endswith('_stairs'): samp('눈 밑 '+dn, (c['x'], c['y']-1, c['z']))
            if up == 'snow': samp('눈 위 눈', (c['x'], c['y']+1, c['z']))
        if n in ('snow_block', 'grass_block', 'stone', 'gravel', 'dirt', 'packed_ice', 'calcite', 'andesite', 'tuff', 'podzol', 'moss_block'):
            if up == 'snow' and nm[V[y+2, z, x]] == 'snow': samp('툰드라 눈 위 눈', (c['x'], c['y']+2, c['z']))
            if n == 'gravel' and dn in ('air', 'cave_air', 'water'): samp('자갈 밑 빔', (c['x'], c['y']-1, c['z']))
        if n == 'powder_snow' or up == 'powder_snow': samp('가루눈', (c['x'], c['y'], c['z']))
    print(rx, rz, len(cs), flush=True)
F = np.load(Path(__file__).with_name('d2_foot.npy'))
D = np.load(WS/'Editing/15-2/길지도.npz'); BIO = D['BIO']
BN = json.load(open(WS/'QA/15-2/길재질조사.json', encoding='utf8'))['바이옴이름']
SNOWB = {i for i, n in enumerate(BN) if n.split(':')[1] in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'frozen_river', 'grove', 'ice_spikes', 'jagged_peaks', 'snowy_beach')}
DESB = {i for i, n in enumerate(BN) if n.split(':')[1] == 'desert'}
fa = {(int(a), int(b)): (c, d) for a, b, c, d in F}
reg = lambda X, Z: '사막' if int(BIO[Z, X]) in DESB else '툰드라' if int(BIO[Z, X]) in SNOWB else '그밖'
H = collections.Counter(); NR = collections.Counter(reg(X, Z) for X, Z in fa)
for (X, Z), (b, a) in fa.items():
    for dx, dz in ((1, 0), (0, 1)):
        q = (X+dx, Z+dz)
        if q in fa:
            for tag, i in (('전', 0), ('후', 1)):
                d = abs(fa[q][i]-(b, a)[i]); H[(reg(X, Z), tag, round(d*8)/8 if d < 2 else '2+')] += 1
res = dict(통계=dict(R), 표본=dict(S), 길칸수_지역=dict(NR), 높이차분포={f'{k[0]} {k[1]} {k[2]}': v for k, v in sorted(H.items(), key=str)})
json.dump(res, open(Path(__file__).with_name('d5_목록칸검사.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k != '표본'}, ensure_ascii=False, indent=0)); print({k: v[:5] for k, v in S.items()})
