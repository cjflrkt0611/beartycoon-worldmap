"""3-라. 설치 기록 밖인데 건물처럼 보이는 묶음을 현역 설계도 전부(222)와 대조 + 모닥불 쉼터 자리 판독. 읽기만."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter
import t3c
if __name__ == '__main__':
    SALL = {}
    for f in sorted(t3c.CUR.glob('bt_*.schem')):
        try: SALL[f.stem] = t3c.load_schem(f)
        except Exception as ex: print('설계도 못 읽음', f.name, ex)
    print('현역 설계도', len(SALL))
    T = [('박공집 닮은 것', 3207, 3001, 3227, 3028), ('외딴 작은 건물', 2736, 1500, 2758, 1521), ('밀밭1', 3272, 2888, 3319, 2935), ('밀밭2', 3384, 2904, 3431, 2951), ('밀밭3', 3240, 2936, 3287, 2983),
         ('오두막1', 2126, 4515, 2148, 4541), ('오두막2', 1465, 4580, 1487, 4606)]
    W = World(BK); out = {}
    for nm_, x1, z1, x2, z2 in T:
        V = W.box(x1, 40, z1, x2, 260, z2); nmr = names(); stg = np.array([t3c.strong(n) for n in nmr]); yy, zz, xx = np.nonzero(stg[np.clip(V, 0, None)] & (V >= 0))
        WP = np.stack([xx + x1, yy + 40, zz + z1], 1).astype(np.int64); WN = nmr[V[yy, zz, xx]]; wc = Counter(WN.tolist()); wset = {n: set(t3c.enc(WP[WN == n]).tolist()) for n in wc}
        res = []
        for name, S in SALL.items():
            if len(S['N']) < 8: continue
            r, info = t3c.match(S, WP, WN, wset, wc)
            if r > 0.3: res.append((round(r, 3), name, info))
        res.sort(key=lambda t: -t[0])
        box = (int(WP[:, 0].min()), int(WP[:, 1].min()), int(WP[:, 2].min()), int(WP[:, 0].max()), int(WP[:, 1].max()), int(WP[:, 2].max()))
        out[nm_] = dict(자리=box, 인공칸=len(WN), 블록=wc.most_common(8), 맞는설계도=res[:3]); print(nm_, box, '인공', len(WN), [(r, n, i['맞은칸'], i['설계도칸'], i['돌림']) for r, n, i in res[:3]], wc.most_common(5))
    # 모닥불 자리
    R = json.load(open(E / '3_인공청크.json', encoding='utf8')); camps = []
    for v in R.values():
        for c in v:
            if 'campfire' in c[5] and 'hay_block' in c[5]: camps.append((c[0], c[1]))
    cl = []
    for cx, cz in camps:
        V = W.box(cx * 16 - 8, 40, cz * 16 - 8, cx * 16 + 23, 260, cz * 16 + 23); nmr = names(); yy, zz, xx = np.nonzero(nmr[V] == 'campfire')
        for y, z, x in zip(yy, zz, xx):
            sub = nmr[V[max(0, y - 2):y + 5, max(0, z - 6):z + 7, max(0, x - 6):x + 7]]; c = Counter(sub.ravel().tolist())
            for k in ('air', 'grass_block', 'dirt', 'stone'): c.pop(k, None)
            cl.append(dict(자리=(int(x + cx * 16 - 8), int(y + 40), int(z + cz * 16 - 8)), 둘레블록=c.most_common(7)))
    for c in cl: print('모닥불', c['자리'], [(a[:20], b) for a, b in c['둘레블록']])
    out['모닥불쉼터'] = cl
    json.dump(out, open(Q / '3_기록밖_건물_쉼터.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=str)
