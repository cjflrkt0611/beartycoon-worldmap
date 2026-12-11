"""16-0 쌍둥이정리 1번: 둘레 길 둑(B32)·길 양옆 높이 검사(읽기만, t1_높이.npz 사용). python -I -X utf8 t3_길둑검사.py"""
import sys, json
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
HERE = Path(__file__).resolve().parent
t = np.load(HERE/'t1_높이.npz'); d0 = np.load(HERE/'t0_동사면.npz')
H = t['H'].astype(int); HA = t['HA'].astype(int); P = d0['path']; ch = nd.binary_dilation(HA != H, iterations=12)
def check(Hm):
    nat = ~P
    mx = np.full(Hm.shape, -999); mn = np.full(Hm.shape, 999)
    # 양옆 6칸 자연 지면 최고·최저(8방향)
    for dz in range(-6, 7):
        for dx in range(-6, 7):
            if dz*dz+dx*dx > 36 or (dz == 0 and dx == 0): continue
            sh = np.roll(np.roll(Hm, dz, 0), dx, 1); sn = np.roll(np.roll(nat, dz, 0), dx, 1)
            mx = np.where(sn, np.maximum(mx, sh), mx); mn = np.where(sn, np.minimum(mn, sh), mn)
    m = P & ch
    bank = m & (Hm-mx >= 2)                 # 둘레 6칸 자연 지면 모두보다 2칸↑ = 둑
    lab, n = nd.label(bank, np.ones((3, 3))); big = int(max(np.bincount(lab.ravel())[1:], default=0))
    trench = m & (mx-Hm >= 6)               # 양옆 6칸 안에 6칸↑ 높은 땅 = 깊은 골길(참고)
    return dict(길칸=int(m.sum()), 둑칸=int(bank.sum()), 둑최대덩어리=big, 옆6칸안_6칸높은땅_길칸=int(trench.sum()))
r = dict(전=check(H), 후=check(HA)); print(r)
json.dump(r, open(HERE/'t3_길둑.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
