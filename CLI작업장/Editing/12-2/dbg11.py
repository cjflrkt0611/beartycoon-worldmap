import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
if __name__ == '__main__':
    BX = (500, 2380, 1470, 3350); d = read_box('M11', *BX, force=True); x0, z0 = BX[0], BX[1]
    G = d['ground'].astype(np.float32); cx, cz = 985, 2870
    gs = nd.gaussian_filter(G, 3)
    print('각도 능선반지름 능선높이 안쪽최저 바깥(+80)높이  줄기수(능선±30)  인공  물')
    Rr = []; Hh = []
    for a in range(0, 360, 10):
        ar = np.radians(a); rr = np.arange(120, 460); xs = (cx+rr*np.cos(ar)).astype(int)-x0; zs = (cz+rr*np.sin(ar)).astype(int)-z0
        h = gs[zs, xs]; i = int(np.argmax(h)); sl = slice(max(0, i-30), i+30)
        print(a, rr[i], int(h[i]), int(h[:i+1].min()), int(h[min(len(rr)-1, i+80)]), int(d['trunk'][zs[sl], xs[sl]].sum()), int(d['art'][zs[sl], xs[sl]].sum()), int((d['fluid'][zs[sl], xs[sl]] > d['ground'][zs[sl], xs[sl]]).sum()))
        Rr.append(rr[i]); Hh.append(h[i])
    Rr = np.array(Rr); print('변동', Rr.std()/Rr.mean(), Rr.mean())
    print('나무칸', int(d['tree'].sum()), '줄기', int(d['trunk'].sum()), '인공', int(d['art'].sum()))
    rgb = surf_rgb(d['names'], d['gname'], d['above'], d['biomes'], d['biome'])
    a = top_rgb(G, rgb, d['fluid'], d['lava']); b = a.copy(); b[d['tree']] = (30, 80, 30); b[d['trunk']] = (120, 70, 20); b[d['art']] = (255, 0, 255)
    hc = np.uint8(np.clip((G-60)/150, 0, 1)*255); hm = np.dstack([hc, hc, hc])
    im = hstack([ticks(Image.fromarray(a), x0, z0, 1), ticks(Image.fromarray(b), x0, z0, 1), ticks(Image.fromarray(hm), x0, z0, 1)]); im.save(ED/'dbg_M11.png'); print(im.size)
