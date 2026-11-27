import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
if __name__ == '__main__':
    d = read_box('M10', 100, 0, 2050, 2400); x0, z0 = 100, 0
    G = d['ground'].astype(np.float32); names = [str(s) for s in d['names']]; gn = d['gname']
    T = np.zeros(G.shape, bool); T[100-z0:2300-z0, 200-x0:1900-x0] = True
    land = (d['fluid'] <= d['ground']) & (d['ground'] > -64)
    gy, gx = np.gradient(G); sl = np.hypot(gx, gy)
    st = (gn == names.index('stone')) & land & T
    flat = sl < 0.3
    print('범위 땅', int((land & T).sum()), '돌', int(st.sum()), '평지 돌', int((st & flat).sum()), '비율', round(100*(st & flat).sum()/(land & T).sum(), 1))
    for lo, hi in ((60, 70), (70, 80), (80, 100), (100, 130), (130, 170), (170, 220), (220, 320)):
        m = st & flat & (G >= lo) & (G < hi); a = land & T & (G >= lo) & (G < hi)
        print(lo, hi, '평지돌', int(m.sum()), '땅', int(a.sum()))
    lv = d['lava'] & (d['fluid'] > d['ground']); print('용암 칸', int(lv.sum()), '물 칸', int(((d['fluid'] > d['ground']) & ~d['lava'] & T).sum()))
    ab = d['above'][st & flat]; u, c = np.unique(ab, return_counts=True); print('평지 돌 위 블록', {names[i]: int(n) for i, n in zip(u, c)})
    u, c = np.unique(d['biome'][st & flat], return_counts=True); print('바이옴', {str(d['biomes'][i]): int(n) for i, n in zip(u, c)})
    print('나무 줄기 있는 평지돌', int((st & flat & d['trunk']).sum()), '인공', int((st & flat & d['art']).sum()))
    rgb = surf_rgb(d['names'], gn, d['above'], d['biomes'], d['biome']); a = top_rgb(G, rgb, d['fluid'], d['lava'])
    Image.fromarray(a[::2, ::2]).save(ED/'dbg_M10.png')
