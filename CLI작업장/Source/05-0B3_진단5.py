"""05-0B3 진단 5(읽기만): 적용 후 새 28×28 미만 바이옴 섬을 자리(칠한 칸/여유 띠/허용 밖)·바이옴·크기로 나눔."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from collections import Counter
from b50_공통 import *
import b50_검사 as K
J = json.loads((ED/'05-0B3_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B3_설계.npz')
w = J['창']; X0, Z0, X1, Z1 = w['x0'], w['z0'], w['x1'], w['z1']
A, na, ba = load_read('05-0B3_전'); B, nb, bb = load_read('05-0B3_적용후')
ALLB = list(ba) + [n for n in bb if n not in ba]; BI = {n: i for i, n in enumerate(ALLB)}
a4 = A['bio'][Z0:Z1, X0:X1][2::4, 2::4].astype(int); b4 = np.array([BI[n] for n in bb])[B['bio'][Z0:Z1, X0:X1][2::4, 2::4]]
HC, WC = a4.shape
zz, xx = np.mgrid[Z0:Z1:4, X0:X1:4]
AR = np.zeros((HC, WC), bool)
for r in J['리전']:
    rx, rz = map(int, r.split('.')[1:3]); AR |= (xx >= rx*512) & (xx < rx*512+512) & (zz >= rz*512) & (zz < rz*512+512)
AR &= ~((xx >= 1536) & (xx < 2048) & ~Z['M3'][2::4, 2::4])
ia = {(i['바이옴'], i['칸'], i['x'], i['z']) for i in K.biome_islands(a4, AR)}
new = [i for i in K.biome_islands(b4, AR) if (i['바이옴'], i['칸'], i['x'], i['z']) not in ia]
CHB = Z['CHB']; ALc = Z['ALLOW'].reshape(HC, 4, WC, 4).all((1, 3)); ZMc = Z['ZM'][2::4, 2::4] & ALc
def where(i):
    c = (i['z']//4, i['x']//4)
    return '칠한칸' if CHB[c] else ('여유띠' if ALc[c] and not ZMc[c] else ('허용칸(안 바꿈)' if ALc[c] else '허용밖'))
cnt = Counter((where(i), ALLB[i['바이옴']]) for i in new)
print('새 섬', len(new)); print(sorted(cnt.items(), key=lambda q: -q[1])[:20])
print('크기', Counter(min(i['칸'], 10) for i in new))
core = np.load(ED/'03-2A_진단.npz')['core31'][Z0:Z1, X0:X1]; EDIT = Z['EDIT']; LOCK = Z['LOCK']
snowB = np.array(nb, dtype=object)[B['cov'][Z0:Z1, X0:X1]] == 'snow'
SNW = [k for k, n in enumerate(ALLB) if n.startswith('snowy') or n in ('frozen_peaks', 'grove')]
from scipy import ndimage as ndi
tot = dict(섬=0, 눈블록=0, 편집칸=0, 핵심층=0, 잠금=0)
for i in new:
    if i['바이옴'] not in SNW: continue
    lab, _ = ndi.label((b4 == i['바이옴']) & AR); j = lab[i['z']//4, i['x']//4]
    m = np.repeat(np.repeat(lab == j, 4, 0), 4, 1) & snowB
    tot['섬'] += 1; tot['눈블록'] += int(m.sum()); tot['편집칸'] += int((m & EDIT).sum()); tot['핵심층'] += int((m & core).sum()); tot['잠금'] += int((m & LOCK).sum())
print('눈 바이옴 새 섬 아래 눈', tot)
print([(ALLB[i['바이옴']], i['칸'], i['x']+X0, i['z']+Z0, where(i)) for i in sorted(new, key=lambda q: -q['칸'])[:12]])
