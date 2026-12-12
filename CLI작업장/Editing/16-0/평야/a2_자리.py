"""16-0 평야: 시안 자리 고르기(읽기만). 256×256 창 중 평야 비율이 높고, 설치물 150칸·마을·길·물 없음.
또 덩어리 1을 셋으로 나눈 넓이. python -I -X utf8 a2_자리.py"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; LJ = HERE.parent/'길지우기'
z = np.load(HERE/'조사.npz'); P = z['PLAIN']; LAB = z['LAB']; RG = z['RG']; S = int(z['step'])
q = np.load(LJ/'구분.npz'); VM = q['VM'][::S, ::S] > 0; RD = q['C'][::S, ::S] > 0
REC = json.load(open(LJ/'설치기록.json', encoding='utf8'))
n = P.shape[0]; near = np.zeros((n, n), bool)
for e in REC:
    x, zz = (e['box']['x1']+e['box']['x2'])//2//S, (e['box']['z1']+e['box']['z2'])//2//S
    if 0 <= x < n and 0 <= zz < n: near[zz, x] = True
near = nd.binary_dilation(near, iterations=150//S)
bad = (VM | RD | near).astype(np.float32)
K = 64
fp = nd.uniform_filter(P.astype(np.float32), K); fb = nd.uniform_filter(bad, K)
score = np.where(fb < 0.001, fp, 0)
out = []
sc = score.copy()
for _ in range(8):
    i, j = np.unravel_index(np.argmax(sc), sc.shape)
    if sc[i, j] <= 0: break
    out.append(dict(가운데=[int(j*S), int(i*S)], 평야비율=round(float(sc[i, j]), 3), 덩어리=int(LAB[i, j]), 지역번호=int(RG[i, j])))
    sc[max(0, i-K):i+K, max(0, j-K):j+K] = 0
for o in out: print(o)
m1 = LAB == int(np.argmax(np.bincount(LAB.ravel())[1:])+1)
zz, xx = np.nonzero(m1)
parts = {'1a 가운데 들 북(z<2700)': zz*S < 2700, '1b 로비 서쪽 들(2700≤z<3500)': (zz*S >= 2700) & (zz*S < 3500), '1c 쌍둥이 동쪽~늪 북 띠(z≥3500)': zz*S >= 3500}
for k, m in parts.items(): print(k, round(m.sum()*S*S/1e4, 1), '만칸', '중심', int(xx[m].mean()*S), int(zz[m].mean()*S))
json.dump(dict(자리후보=out, 덩어리1나눔={k: [round(m.sum()*S*S/1e4, 1), int(xx[m].mean()*S), int(zz[m].mean()*S)] for k, m in parts.items()}),
          open(HERE/'자리후보.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
