"""16-0 숲과빈들 공통(읽기만): 판독 불러오기, 설치 상자, 고원 밑 A–D 칸 자리, 지도 그림."""
import sys, json, gzip, re
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; PV = WS/'Preview/16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
FALLS = (1271, 2791, 1350, 2854)
M1, M2 = (4314, 73, 1977), (5350, 81, 2252)          # 유성의 폭포 동굴 입구(g0_고원밑공통)

def load(nm):
    d = np.load(HERE/f'판독_{nm}.npz'); o = {k: d[k] for k in d.files}
    o['X0'], o['Z0'] = int(d['origin'][0]), int(d['origin'][1]); o['names'] = [str(s) for s in d['names']]
    o['TOPS'] = np.array(o['names'])[o['TOPN']]
    return o

def boxes():
    _, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
    out = []
    for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
        bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
        out.append((min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])))
    return out

def box_mask(X0, Z0, SZ, SX, pad):
    M = np.zeros((SZ, SX), bool); n = 0
    for (a, b, c, d) in boxes():
        i0, j0, i1, j1 = b-pad-Z0, a-pad-X0, d+pad+1-Z0, c+pad+1-X0
        if i1 > 0 and j1 > 0 and i0 < SZ and j0 < SX: M[max(0, i0):i1, max(0, j0):j1] = True; n += 1
    return M, n

def abcd_mask(X0, Z0, SZ, SX):
    """고원 밑 A–D 칸 json 에서 x,z 만 정규식으로 뽑음(큰 파일을 통째로 풀지 않음)."""
    M = np.zeros((SZ, SX), bool); cnt = {}
    rx = re.compile(rb'"x":\s*(-?\d+),\s*"y":\s*-?\d+,\s*"z":\s*(-?\d+)')
    for n in 'ABCD':
        raw = (WS/f'Editing/16-0/설계시안/고원밑{n}_칸.json').read_bytes()
        xz = np.array([(int(a), int(b)) for a, b in rx.findall(raw)], np.int64)
        cnt[n] = len(xz)
        if not len(xz): continue
        j, i = xz[:, 0]-X0, xz[:, 1]-Z0; ok = (i >= 0) & (i < SZ) & (j >= 0) & (j < SX)
        M[i[ok], j[ok]] = True
    return M, cnt

def hill(G, WAT=None, TREE=None, ART=None, PATH=None, extra=None):
    H = G.astype(float); gz, gx = np.gradient(H); sl = np.hypot(gx, gz)
    C = np.zeros(H.shape+(3,)); C[:] = (0.42, 0.62, 0.30); C[sl > 2.5] = (0.56, 0.55, 0.52)
    if TREE is not None: C[TREE & (sl <= 2.5)] = (0.20, 0.40, 0.17)
    lam = np.clip(0.8+(-gx*0.5+gz*0.3)*0.08, 0.45, 1.25); C = C*lam[..., None]
    if WAT is not None: C[WAT] = (0.25, 0.45, 0.80)
    if ART is not None: C[ART] = (0.35, 0.20, 0.20)
    if PATH is not None: C[PATH] = (0.75, 0.6, 0.3)
    if extra:
        for m, c in extra: C[m] = C[m]*0.4+np.array(c)*0.6
    return Image.fromarray((np.clip(C, 0, 1)*255).astype(np.uint8))

def grid(im, X0, Z0, k, step=100, pad=0):
    dr = ImageDraw.Draw(im); W, H = im.size
    for x in range((X0//step+1)*step, X0+int(W/k), step):
        px = pad+(x-X0)*k; dr.line([px, pad, px, pad+8], fill='black'); dr.text((px+2, pad), str(x), fill='black', font=FS)
    for z in range((Z0//step+1)*step, Z0+int(H/k), step):
        py = pad+(z-Z0)*k; dr.line([pad, py, pad+8, py], fill='black'); dr.text((pad+2, py), str(z), fill='black', font=FS)
    return dr
