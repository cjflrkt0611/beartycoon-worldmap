# k4 설계 뒤 모양 검사(읽기만, k4_설계.npz): 바뀐 곳 둘레 이웃 높이차, 곧은 턱(16칸), 1칸 솟은 열·꺼진 열, 새 구릉 꼴(길이·폭·원형도)
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent; k = np.load(HERE/'k4_설계.npz'); out = {}
def straight(M, CH9): return sum(int((nd.binary_erosion(M, kk) & CH9).sum()) for kk in [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]])
for p in ('C', 'D'):
    B, A = k[p+'_gB'].astype(int), k[p+'_gA'].astype(int); CH = A != B; CH9 = nd.binary_dilation(CH, np.ones((9, 9), bool))
    r = {}
    for nm_, H in (('전', B), ('후', A)):
        dz = np.abs(np.diff(H, axis=0)); dx = np.abs(np.diff(H, axis=1)); cz = CH9[1:] & CH9[:-1]; cx = CH9[:, 1:] & CH9[:, :-1]
        r['이웃높이차_'+nm_] = dict(sorted(collections.Counter(np.r_[dz[cz], dx[cx]].clip(0, 6).tolist()).items()))
        for th in (2, 3):
            st = np.pad(np.abs(np.diff(H, axis=0)) >= th, ((0, 1), (0, 0))) | np.pad(np.abs(np.diff(H, axis=1)) >= th, ((0, 0), (0, 1)))
            r[f'곧은{th}칸턱16_'+nm_] = straight(st, CH9)
        mx = nd.maximum_filter(H, footprint=np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool)); mn = nd.minimum_filter(H, footprint=np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool))
        r['1칸솟은열_'+nm_] = int(((H > mx) & CH9).sum()); r['1칸꺼진열_'+nm_] = int(((H < mn) & CH9).sum())
    out[p] = r
# 새 구릉 꼴: 올린 열 덩이의 길이·폭(주축)·원형도
B, A = k['C_gB'].astype(int), k['C_gA'].astype(int); X0, Z0 = int(k['C_X0']), int(k['C_Z0'])
up = A > B; lab, n = nd.label(up); big = lab == (np.argmax(nd.sum(up, lab, range(1, n+1)))+1)
zz, xx = np.nonzero(big); P = np.c_[xx, zz].astype(float); c = P.mean(0); ev, evec = np.linalg.eigh(np.cov((P-c).T)); proj = (P-c)@evec
per = int((big & ~nd.binary_erosion(big)).sum()); area = int(big.sum())
out['새구릉꼴'] = dict(열=area, 가운데=[round(c[0]+X0), round(c[1]+Z0)], 긴축길이=round(float(np.ptp(proj[:, 1]))), 짧은축폭=round(float(np.ptp(proj[:, 0]))),
                   긴축방향도=round(float(np.degrees(np.arctan2(evec[1, 1], evec[0, 1]))), 1), 원형도=round(4*np.pi*area/per**2, 3), 최대올림=int((A-B)[big].max()))
dn = A < B; lab, n = nd.label(dn); big = lab == (np.argmax(nd.sum(dn, lab, range(1, n+1)))+1); zz, xx = np.nonzero(big); P = np.c_[xx, zz].astype(float); c = P.mean(0); ev, evec = np.linalg.eigh(np.cov((P-c).T)); proj = (P-c)@evec
out['옛구릉꼴(낮춘곳)'] = dict(열=int(big.sum()), 긴축길이=round(float(np.ptp(proj[:, 1]))), 짧은축폭=round(float(np.ptp(proj[:, 0]))), 최대낮춤=int((B-A)[big].max()))
json.dump(out, open(HERE/'c1_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
