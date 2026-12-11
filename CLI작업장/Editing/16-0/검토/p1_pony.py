"""포니섬 B31: 64×64 창 맨 흙 윗면 비율, 드러난 옆 흙 칸, 곧은 흙 경계 16칸."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from common import *
import p1_lib, pathlib2 as PL
if __name__ == '__main__':
    X0, Z0, X1, Z1 = 2849, 4857, 3388, 5321
    T = [(tx, tz) for tx in range(X0//128, X1//128+1) for tz in range(Z0//128, Z1//128+1)]
    OX, OZ = T[0][0]*128, min(t[1] for t in T)*128
    NX = (max(t[0] for t in T)-T[0][0]+1)*128; NZ = (max(t[1] for t in T)-min(t[1] for t in T)+1)*128
    jobs = [(s, tx, tz) for s in ('now', '16-0_포니흙') for tx, tz in T]
    M = {s: dict(H=np.zeros((NZ, NX), np.int16), TOP=np.zeros((NZ, NX), object), W=np.zeros((NZ, NX), bool), EX=[]) for s in ('now', '16-0_포니흙')}
    with Pool(10) as P:
        for s, tx, tz, H, top, wat, ex in P.imap_unordered(p1_lib.tile, jobs):
            zs, xs = tz*128-OZ, tx*128-OX
            M[s]['H'][zs:zs+128, xs:xs+128] = H; M[s]['TOP'][zs:zs+128, xs:xs+128] = top; M[s]['W'][zs:zs+128, xs:xs+128] = wat; M[s]['EX'].append(ex)
    inst = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
    nearB = np.zeros((NZ, NX), bool)
    for e in inst:
        a, b, c, d, _, _ = e['box']
        if c < OX or a > OX+NX or d < OZ or b > OZ+NZ: continue
        nearB[max(0, b-3-OZ):max(0, d+4-OZ), max(0, a-3-OX):max(0, c+4-OX)] = True
    box = np.zeros((NZ, NX), bool); box[Z0-OZ:Z1-OZ+1, X0-OX:X1-OX+1] = True
    out = {}
    for s, tag in (('16-0_포니흙', '전'), ('now', '후')):
        H = M[s]['H']; TOP = M[s]['TOP'].astype(str); W = M[s]['W']
        land = box & (H > 62) & ~W
        bare = land & np.isin(TOP, p1_lib.DIRT)
        # 64×64 창(32칸씩 밀기)
        best = 0; worst = None; over = 0
        for z in range(0, NZ-63, 32):
            for x in range(0, NX-63, 32):
                l = land[z:z+64, x:x+64].sum()
                if l < 1024: continue
                r = bare[z:z+64, x:x+64].sum()/l
                if r > 0.10: over += 1
                if r > best: best = r; worst = (int(x+OX+32), int(z+OZ+32))
        ex = np.concatenate(M[s]['EX']); inb = (ex[:, 0] >= X0) & (ex[:, 0] <= X1) & (ex[:, 2] >= Z0) & (ex[:, 2] <= Z1) & (ex[:, 1] > 62)
        ex = ex[inb]
        exb = nearB[ex[:, 2]-OZ, ex[:, 0]-OX]
        lab, n = nd.label(bare, np.ones((3, 3))); sz = np.bincount(lab.ravel())
        se = PL.straight_edges(bare, 16)
        out[tag] = dict(창최대맨흙비율=round(best*100, 1), 최대창가운데=worst, 맨흙10퍼넘는창=over, 맨흙윗면=int(bare.sum()), 가장큰덩어리=int(sz[1:].max()) if n else 0,
                       드러난옆흙=int(len(ex)), 그중건물둘레3칸=int(exb.sum()), 옆흙_윗면1to3칸아래=int(((ex[:, 3] >= 1) & (ex[:, 3] <= 3)).sum()),
                       곧은흙경계16칸=len(se), 최장=max([q[0] for q in se], default=0))
        if tag == '후':
            # 남은 드러난 옆 흙 무리(건물 둘레 밖)
            ex2 = ex[~exb]
            G = np.zeros((NZ, NX), np.int32)
            np.add.at(G, (ex2[:, 2]-OZ, ex2[:, 0]-OX), 1)
            l2, n2 = nd.label(G > 0, np.ones((3, 3))); rows = []
            for i, sl in enumerate(nd.find_objects(l2), 1):
                m = l2[sl] == i; c = int(G[sl][m].sum())
                if c >= 15:
                    zz, xx = np.nonzero(m); rows.append((c, int(xx.mean()+sl[1].start+OX), int(H[sl][m].max()), int(zz.mean()+sl[0].start+OZ)))
            rows.sort(reverse=True); out['후_남은옆흙무리15칸↑'] = rows[:15]; out['후_남은옆흙무리수'] = len(rows)
            sel = sorted(se, reverse=True)[:5]; out['후_곧은경계'] = [(q[0], int(q[2]+OX), int(q[1]+OZ)) for q in sel]
        print(tag, out[tag])
    print(out.get('후_남은옆흙무리15칸↑'), out.get('후_곧은경계'))
    json.dump(out, open(HERE/'p1_포니.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    np.savez_compressed(HERE/'p1_포니.npz', OX=OX, OZ=OZ, H_now=M['now']['H'], H_pre=M['16-0_포니흙']['H'])
