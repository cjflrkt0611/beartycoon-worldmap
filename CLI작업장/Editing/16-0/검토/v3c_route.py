"""설계 노선 점을 따라가며 걷기 덩어리(4이웃, 턱 1칸까지)가 바뀌는 곳 = 끊김. 8이웃 대각 이음도 따로 셈."""
import sys, json, ast, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *
import pathlib2 as PL
D = np.load(HERE/'v1_판독.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
K = np.array(json.load(open(HERE/'v1_keys.json', encoding='utf8')))
Q = np.load(HERE/'v3b_길.npz'); P = Q['P']; lab = Q['lab1']
Hn = D['H_now']; Tn = K[D['TOP_now']]; En = PL.eff_height(Hn, Tn)
TOPN = np.vectorize(lambda k: k.split('[')[0][10:])(Tn)
routes = json.load(open(ED/'화산/길노선.json', encoding='utf8'))['노선']
out = []
for r in routes:
    pts = r['점'] if isinstance(r['점'], list) else ast.literal_eval(r['점'])
    labs = []
    for x, z in pts:
        zi, xi = z-OZ, x-OX; best = None
        for d in range(0, 4):
            sub = P[zi-d:zi+d+1, xi-d:xi+d+1]
            if sub.any():
                a, b = np.nonzero(sub); i = np.argmin((a-d)**2+(b-d)**2); best = (zi-d+a[i], xi-d+b[i]); break
        labs.append((int(lab[best]) if best else -9, best))
    brk = []
    for i in range(1, len(labs)):
        if labs[i][0] != labs[i-1][0]:
            (l0, c0), (l1, c1) = labs[i-1], labs[i]
            info = dict(점=pts[i], 앞덩어리=l0, 뒤덩어리=l1)
            if c0 and c1:
                info.update(앞=(int(c0[1]+OX), round(float(En[c0]), 1), int(c0[0]+OZ)), 뒤=(int(c1[1]+OX), round(float(En[c1]), 1), int(c1[0]+OZ)))
                # 둘 사이 열들의 높이·윗면
                x0, x1 = sorted([c0[1], c1[1]]); z0, z1 = sorted([c0[0], c1[0]])
                info['사이윗면'] = collections.Counter(TOPN[z0:z1+1, x0:x1+1].ravel().tolist()).most_common(4)
                info['사이높이'] = [float(En[z0:z1+1, x0:x1+1].min()), float(En[z0:z1+1, x0:x1+1].max())]
            brk.append(info)
    sizes = collections.Counter(l for l, _ in labs)
    out.append(dict(이름=r['이름'], 점수=len(pts), 덩어리수=len(sizes), 끊김=brk))
    print('==', r['이름'], '점', len(pts), '거친 걷기 덩어리', len(sizes), '바뀜', len(brk))
    for b in brk[:12]: print('   ', b)
json.dump(out, open(HERE/'v3c_노선끊김.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
