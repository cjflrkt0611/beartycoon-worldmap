from lib import *
sys.path.append(str(E16/'검토_1212b'))
from draw import *        # walk·draw 는 앞 검토 것(그 안의 lib 은 이 폴더 lib)
from scipy import ndimage as nd
ROCKN = ('stone','andesite','tuff','mossy_cobblestone','cobblestone','granite','diorite','basalt','smooth_basalt','blackstone','terracotta','red_terracotta','orange_terracotta','yellow_terracotta','brown_terracotta','white_terracotta','light_gray_terracotta','sandstone','red_sandstone','smooth_red_sandstone','cut_red_sandstone','calcite','dripstone_block','magma_block','obsidian','gravel','deepslate','cobbled_deepslate','polished_basalt','smooth_sandstone')
META = json.load(open(TMP/'meta.json'))
def load(k, B=True):
    X0, Z0, _, _ = META[k]; V = np.array(np.load(TMP/f'V_{k}.npy', mmap_mode='r')); return (V, np.array(np.load(TMP/f'B_{k}.npy', mmap_mode='r')) if B else None, X0, Z0)
VEGL = lambda: lut(lambda n: n.endswith(('_leaves','_log','_wood','_fence','vine','_fence_gate','carpet')) or n in PLANT or n in ('bee_nest','cactus','azalea','flowering_azalea'))
def kl(): return np.array([kind(i) for i in range(len(N))], np.int8)
def ground(W): s = (kl() == 1) & ~VEGL(); return NY-1-np.argmax(s[W][::-1], 0)
def at(W, h): zi, xi = np.indices(h.shape); return W[np.clip(h, 0, NY-1), zi, xi]
def runs(E):
    Q = np.pad(E.astype(np.int8), ((0,0),(1,1))); d = np.diff(Q, axis=1); s, e = np.argwhere(d == 1), np.argwhere(d == -1); return sorted([(int(b[1]-a[1]), int(a[0]), int(a[1])) for a, b in zip(s, e) if b[1]-a[1] >= 10], reverse=True)
def blobs(Q, mn, off):
    l, n = nd.label(Q, np.ones((3,3))); o = []
    for i, s in enumerate(nd.find_objects(l), 1):
        q = np.pad(l[s] == i, 1)
        if q.sum() < mn: continue
        f = nd.binary_fill_holes(q); e = f & ~nd.binary_erosion(f); p = np.argwhere(e); ce = np.argwhere(f).mean(0); r = np.hypot(*(p-ce).T); per = sum(int((f != np.roll(f, 1, a)).sum()) for a in (0,1)); A = f.sum(); cv = np.linalg.eigvalsh(np.cov(np.argwhere(f).T)); sy = []
        g = f[1:-1, 1:-1]
        for w in (g[::-1], g[:, ::-1], g[::-1, ::-1]): sy.append(float((g & w).sum()/(g | w).sum()))
        o.append(dict(칸=int(q.sum()), x=int(ce[1]+s[1].start-1+off[0]), z=int(ce[0]+s[0].start-1+off[1]), 흔들림=round(float(r.std()/r.mean()), 2), 원형도=round(float(4*np.pi*A/(per*np.pi/4)**2), 2), 길쭉=round(float(np.sqrt(cv[1]/max(cv[0], .1))), 1), 대칭=round(max(sy), 2)))
    return sorted(o, key=lambda a: -a['칸'])
def geo(k): d = np.load(HERE/f'c1_{k}.npz'); return [d[q] for q in ('hb','hv','D','M')]
