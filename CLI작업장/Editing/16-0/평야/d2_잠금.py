# -*- coding: utf-8 -*-
"""16-0 평야 12절: 덩어리 1c·4 범위와 잠금 마스크. 정본은 읽지 않음(게임 켜짐, 훅 막힘) → 길지우기/판독.npz(12/11 21:13) + 16-0 칸 파일.
python -I -X utf8 d2_잠금.py → 잠금_1c.npz, 잠금_4.npz, 잠금_수치.json, Preview/16-0/평야_범위_1c·4.png"""
import json, glob, os, re, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
HERE = Path(__file__).resolve().parent; E16 = HERE.parent; LJ = E16/'길지우기'; PV = HERE.parents[2]/'Preview'/'16-0'
s = np.load(HERE/'조사.npz'); LAB = s['LAB']; RG = s['RG']
def biggest(z0, z1, x0, x1):
    c = np.bincount(LAB[z0//4:z1//4, x0//4:x1//4].ravel()); c[0] = 0; return int(c.argmax())
l1 = biggest(1964, 4396, 1620, 3328); l4 = biggest(3436, 4464, 496, 1552)
M1 = LAB == l1; M1[:3500//4] = False; M4 = LAB == l4
d = np.load(LJ/'판독.npz'); OX, OZ = [int(v) for v in d['origin']]
sl = (slice(-OZ, -OZ+6000), slice(-OX, -OX+6000))
NM = [str(n).replace('minecraft:', '') for n in d['names']]; BN = [str(n).replace('minecraft:', '') for n in d['bnames']]
A = {k: d[k][sl] for k in ('G', 'W', 'GB', 'BL', 'GAP', 'TR', 'BI')}; del d
q = np.load(LJ/'구분.npz'); VM = q['VM']; ROAD = q['C']
# ---- 16-0 에서 쓴 칸(안 쓴 시안도 이름으로 구별). 안 쓴 것: 설계시안/고원밑*, 평야시안_A·B·C, 사막사당 시안 등 → 이 범위와 겹치면 표에 남김
NOTW = ('고원밑', '평야시안_A', '평야시안_B', '평야시안_C', '맞춤전', '검토전', '이끼전')
USED = np.zeros((6000, 6000), np.uint8); rep = {}
rx = re.compile(r'"x":\s*(-?\d+),\s*"y":\s*-?\d+,\s*"z":\s*(-?\d+)')
def put(nm, x, z):
    k = (x >= 0) & (x < 6000) & (z >= 0) & (z < 6000); x, z = x[k], z[k]
    m = np.zeros((6000, 6000), bool); m[z, x] = True
    a = int((m[::4, ::4] & M1).sum()*16); b = int((m[::4, ::4] & M4).sum()*16)
    if a or b: rep[nm] = dict(열=int(m.sum()), 덩어리1c안=a, 덩어리4안=b)
    USED[m] = 1
for p in sorted(glob.glob(str(E16/'**'/'*'), recursive=True)):
    b = os.path.basename(p)
    if '칸' not in b or not b.endswith(('.json', '.npz')) or '서버' in p or any(t in b for t in NOTW) or b in ('길칸.npz', '길지우기_칸_자리.json') or b.startswith('길칸_') or b.startswith('바이옴칸') or '바이옴' in b: continue
    if b.endswith('.npz'):
        z = np.load(p, allow_pickle=True)
        if 'x' in z.files: put(b, z['x'].astype(int), z['z'].astype(int))
        elif 'E' in z.files:
            e = z['E']; put(b, e[:, 0], e[:, 2] if e[:, 1].max() < 400 else e[:, 1])
            print(b, 'E 앞줄', e[:2].tolist())
    else:
        v = np.array([(int(m.group(1)), int(m.group(2))) for m in rx.finditer(open(p, encoding='utf8').read())])
        if len(v): put(b, v[:, 0], v[:, 1])
for k, v in rep.items(): print(k, v)
REC = json.load(open(LJ/'설치기록.json', encoding='utf8'))
BOX = np.zeros((6000, 6000), bool)
for e in REC:
    b = e['box']; x0, x1 = sorted((b['x1'], b['x2'])); z0, z1 = sorted((b['z1'], b['z2'])); BOX[max(z0-8, 0):z1+9, max(x0-8, 0):x1+9] = True
BOX[2791:2855, 1271:1351] = True
out = {}
for nm, M in (('1c', M1), ('4', M4)):
    zz, xx = np.nonzero(M); PAD = 96
    z0, z1, x0, x1 = zz.min()*4-PAD, zz.max()*4+4+PAD, xx.min()*4-PAD, xx.max()*4+4+PAD
    x0 = max(x0, 0); w = (slice(z0, z1), slice(x0, x1))
    Mf = np.kron(M, np.ones((4, 4), bool))[w]
    G = A['G'][w].astype(np.int32); W = A['W'][w].astype(np.int32); TR = A['TR'][w]; GB = A['GB'][w]
    wet = (W > -999) & (W >= G)
    top = np.bincount(GB[Mf & (GB >= 0)], minlength=len(NM)); bi = np.bincount(A['BI'][w][Mf].astype(int)+1, minlength=len(BN)+1)
    r = np.bincount(np.kron(RG, np.ones((4, 4), np.uint8))[w][Mf])
    out[nm] = dict(범위=[int(x0), int(z0), int(x1)-1, int(z1)-1], 덩어리칸=int(Mf.sum()), 젖은=int((wet & Mf).sum()), 나무=int((TR & Mf).sum()), 길=int((ROAD[w][Mf] > 0).sum()), 마을=int((VM[w][Mf] > 0).sum()),
                   쓴열=int((USED[w][Mf] > 0).sum()), 설치8칸=int(BOX[w][Mf].sum()), GAP=int(A['GAP'][w][Mf].sum()),
                   윗면={NM[i]: int(top[i]) for i in np.argsort(-top)[:22] if top[i]}, 바이옴={BN[i-1]: int(bi[i]) for i in np.argsort(-bi)[:6] if i and bi[i]}, 지역칸=r.tolist())
    np.savez_compressed(HERE/f'잠금_{nm}.npz', M=Mf, G=G, W=W, TR=TR, GB=GB, BL=A['BL'][w], BI=A['BI'][w], GAP=A['GAP'][w], ROAD=ROAD[w] > 0, VM=VM[w] > 0, USED=USED[w] > 0, BOX=BOX[w], names=np.array(NM), bnames=np.array(BN), origin=np.array([x0, z0]))
    gz, gx = np.gradient(G.astype(float)); sh = np.clip(0.85+(-gx*0.5+gz*0.3)*0.12, 0.45, 1.3)
    im = np.zeros(G.shape+(3,)); im[:] = (0.5, 0.66, 0.36); im[GB != NM.index('grass_block')] = (0.6, 0.55, 0.5); im *= sh[..., None]
    im[TR] = (0.18, 0.38, 0.16); im[wet] = (0.3, 0.5, 0.85)
    im[Mf & ~wet & ~TR] = im[Mf & ~wet & ~TR]*0.6+np.array([1, .85, .1])*0.4
    for m, c in ((USED[w] > 0, (0.9, 0.2, 0.2)), (ROAD[w] > 0, (0.4, 0.2, 0.05)), (VM[w] > 0, (0.3, 0.3, 0.9)), (BOX[w], (0.9, 0, 0.9))): im[m] = im[m]*0.45+np.array(c)*0.55
    Image.fromarray((np.clip(im, 0, 1)*255).astype(np.uint8)).save(PV/f'평야_범위_{nm}.png')
json.dump(dict(덩어리=out, 쓴칸파일=rep), open(HERE/'잠금_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, json.dumps(v, ensure_ascii=False))
