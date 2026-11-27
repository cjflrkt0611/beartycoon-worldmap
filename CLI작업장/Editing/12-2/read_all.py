import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
if __name__ == '__main__':
    for nm, b in [('M1', (4500, 1100, 5600, 1800)), ('M6', (1560, 3640, 1980, 4060)), ('M11', (500, 2380, 1470, 3350)), ('M10', (100, 0, 2050, 2400))]:
        t = time.time(); d = read_box(nm, *b, force=True)
        g = d['ground']; print(nm, b, g.shape, '지면', g.min(), g.max(), '나무칸', int(d['tree'].sum()), '줄기', int(d['trunk'].sum()), '인공', int(d['art'].sum()), f'{time.time()-t:.0f}s', flush=True)
        nmz = d['names']; u, c = np.unique(d['gname'], return_counts=True); o = np.argsort(-c)[:10]
        print('  지표:', ', '.join(f'{nmz[u[i]] if u[i]>=0 else "없음"} {100*c[i]/g.size:.1f}' for i in o))
        u, c = np.unique(d['biome'], return_counts=True); o = np.argsort(-c)[:6]
        print('  바이옴:', ', '.join(f'{d["biomes"][u[i]] if u[i]>=0 else "없음"} {100*c[i]/g.size:.1f}' for i in o))
