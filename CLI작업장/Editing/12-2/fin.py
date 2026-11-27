import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
D = np.load(ED/'M6_설계.npz'); PL = D['plateau']; ch = D['changed']
print('M6 마루 곧은변', straight_runs(PL, 6), '거울', mirror_iou(PL[10:24, 12:28]), '바뀐칸', int(ch.sum()), '곧은(바뀐칸)', straight_runs(ch), '난간칸', int(D['rim'].sum()))
u, c = np.unique(D['surf_after'][PL], return_counts=True); print('마루 재질', dict(zip(u.tolist(), c.tolist())))
for nm, bx, pts in (('M6', (1560, 3640, 1980, 4060), [(1733, 3799), (1748, 3781), (1744, 3790)]), ('M10', (100, 0, 2050, 2400), [(1100, 1700), (560, 1000), (1180, 1955), (1150, 1640)]), ('M11', (500, 2380, 1470, 3350), [(985, 2835), (960, 2900), (985, 2560), (900, 3330)]), ('M1', (4500, 1100, 5600, 1800), [(4988, 1509), (5272, 1308), (5219, 1560), (5240, 1440)])):
    d = read_box(nm, *bx)
    for x, z in pts:
        i, j = z-bx[1], x-bx[0]; print(nm, x, int(d['ground'][i, j])+1, z, str(d['names'][d['gname'][i, j]]), str(d['biomes'][d['biome'][i, j]]), '물' if d['fluid'][i, j] > d['ground'][i, j] else '')
import glob
for f in sorted(glob.glob(str(ED/'*'))): print(os.path.basename(f), os.path.getsize(f)//1024, 'KB')
