"""쓴 뒤 정본(읽기만)에서 다시 재고 그림."""
import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
from scipy import ndimage as nd
R = {}; nmA = lambda: np.array(N)
def ground(V):   # 나무·풀·물 걷은 맨 위
    s = lut(lambda n: n in ('air','cave_air','water','vine','bee_nest') or n in PLANT or n.endswith(('_leaves','_log','_wood','_fence','carpet','_tulip'))); h = 383-np.argmax(~s[V][::-1], 0); return h
for k, (x0, z0, x1, z1) in {'1c': (1840, 3480, 2800, 4400), '4': (540, 3440, 1560, 4260)}.items():
    q = np.load(E0/f'평야/칸_{k}.npz'); Xs, Zs = q['x'].astype(int), q['z'].astype(int); print(k, '칸 범위', Xs.min(), Xs.max(), Zs.min(), Zs.max())
    small = []; bad = dict(잔디밑돌=0, 뜬풀=0, 물샘=0, 뜬나무덩어리=0, 바뀐열=0, 자작=0, 턱2이상=0); tiles = {}
    for X in range(Xs.min()//256*256, Xs.max()+1, 256):
        for Z in range(Zs.min()//256*256, Zs.max()+1, 256):
            m = (Xs >= X) & (Xs < X+256) & (Zs >= Z) & (Zs < Z+256)
            V, o = box(L.AR, X-16, Z-16, X+271, Z+271); V = V[:, Z-16-o[1]:, X-16-o[0]:][:, :288, :288]; n = nmA()
            im, _ = top(V); tiles[(X, Z)] = im[16:272, 16:272][::2, ::2]
            if not m.any(): continue
            M = np.zeros((288, 288), bool); M[Zs[m]-Z+16, Xs[m]-X+16] = True; h = ground(V); zi, xi = np.indices(h.shape); t, u = n[V[h, zi, xi]], n[V[h-1, zi, xi]]; LAND = (q['후'][m] >= 0)
            bad['바뀐열'] += int(M.sum()); bad['잔디밑돌'] += int((M & (t == 'grass_block') & np.isin(u, ['stone','andesite','tuff'])).sum()); a = V[h+1, zi, xi]; 
            pl = lut(lambda s: s in PLANT and s not in ('vine','glow_lichen'))[V]; ai = lut(lambda s: s in ('air','cave_air'))[V]; bad['뜬풀'] += int((pl[1:] & ai[:-1] & M).sum())
            w = lut(lambda s: s == 'water')[V]; side = np.zeros_like(w)
            for ax, s in ((1,1),(1,-1),(2,1),(2,-1)): side |= np.roll(w, s, ax)
            side[:, [0,-1]] = False; side[:, :, [0,-1]] = False; bad['물샘'] += int((side & ai & M)[:, 16:272, 16:272].sum()+(w[1:] & ai[:-1] & M)[:, 16:272, 16:272].sum())
            bad['자작'] += int((lut(lambda s: 'birch' in s)[V] & M).sum())
            tr = lut(lambda s: s.endswith(('_leaves','_log','_wood','_fence')))[V][100:200]; lb, c = nd.label(tr, np.ones((3,3,3))); sol = ~lut(lambda s: s in ('air','cave_air') or s in PLANT or s.endswith(('_leaves','_log','_wood','_fence')))[V][99:199]; ok = np.zeros(c+1, bool); ok[np.unique(lb[tr & sol])] = True; e = np.unique(np.r_[lb[:, 0].ravel(), lb[:, -1].ravel(), lb[:, :, 0].ravel(), lb[:, :, -1].ravel()]); ok[e] = True; in_ = np.unique(lb[:, M & (zi >= 16) & (zi < 272) & (xi >= 16) & (xi < 272)]); bad['뜬나무덩어리'] += int((~ok[in_]).sum())
    R[k] = bad; print(k, bad, flush=True); xs, zs = sorted({a for a, _ in tiles}), sorted({b for _, b in tiles}); Image.fromarray(np.vstack([np.hstack([tiles[(a, b)] for a in xs]) for b in zs])).save(PRE/f'쓴뒤1212_평야{k}_위.png')
ims = []
for t, x, y, z, a, p in (('꽃 우묵지', 2185, 78, 3876, -72, 5), ('표석 무리', 2604, 86, 3686, 18, 0), ('늪 북동 긴 들', 2390, 80, 4150, 180, 0), ('못 셋', 1242, 72, 3628, 30, 5), ('바위등', 1018, 77, 3728, 60, 0), ('엘프 고리 길', 1151, 73, 2849, 180, 15)):
    V, o = box(L.AR, x-200, z-200, x+200, z+200); ims.append(label(eye(V, o, (x+.5, y+1.62, z+.5), a, p, far=190), f'{t}  x{x} z{z}'))
grid(ims, 2).save(PRE/'쓴뒤1212_눈높이.png'); json.dump(R, open(Path(__file__).parent/'a5_결과.json', 'w', encoding='utf8'), ensure_ascii=False)
