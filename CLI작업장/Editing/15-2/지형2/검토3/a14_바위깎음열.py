"""독립 검토 a14: 바위 칸(ROCKM)인데 새 땅이 원래보다 낮거나 같은 열(얹기에서 바위 재질이 안 놓이고 깎는 쪽 규칙으로 잔디·흙이 됨). 읽기만."""
import os, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
out = {}
for r in ('빈1', '빈2'):
    s = np.load(os.path.join(UP, r, '설계.npz')); G = s['G'].astype(int); N = s['NEW'].astype(int); RK = s['ROCKM']; BX0, BZ0 = [int(v) for v in s['origin']]
    Np = np.pad(N, 1, mode='edge'); steep = np.maximum(np.abs(Np[2:, 1:-1]-Np[:-2, 1:-1]), np.abs(Np[1:-1, 2:]-Np[1:-1, :-2]))
    up = RK & (N > G); same = RK & (N == G); cut = RK & (N < G)
    top_cut = dict(잔디=int((cut & (steep <= 2)).sum()), 잔디또는거친흙=int((cut & (steep == 3)).sum()), 돌=int((cut & (steep >= 4)).sum()))
    lb, n = nd.label(RK); bad = []
    for i in range(1, n+1):
        m = lb == i; f = float((m & (N <= G)).mean())
        if f > 0.3: zz, xx = np.nonzero(m); bad.append(dict(x=int(BX0+xx.mean()), z=int(BZ0+zz.mean()), 칸=int(m.sum()), 바위재질안놓이는비율=round(f, 2)))
    out[r] = dict(바위칸=int(RK.sum()), 올린열=int(up.sum()), 같은열_안바뀜=int(same.sum()), 깎은열=int(cut.sum()), 깎은열_윗면=top_cut, 바위재질안놓이는덩이=bad)
    print(r, json.dumps(out[r], ensure_ascii=False))
json.dump(out, open(os.path.join(HERE, 'a14_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
