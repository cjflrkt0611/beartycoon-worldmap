import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *
def region_top(fn):
    """리전 하나: 땅 윗 블록(풀·잎·원목·물 위 제외) 이름 번호, 그 위 눈 층 여부, 물 여부."""
    raw = (L.AR/fn).read_bytes(); rx, rz = map(int, fn.split('.')[1:3])
    TOP = np.zeros((512, 512), np.int32); SNOW = np.zeros((512, 512), bool); WAT = np.zeros((512, 512), bool); H = np.full((512, 512), -999, np.int16)
    for i in range(1024):
        p = io.payload(raw, i)
        if not p: continue
        v = io.chunk_volume(io.parse(p)[1])
        N = io.REG.names
        n = len(N)
        air = np.array([N[k] in AIRS for k in range(n)]); pl = np.array([N[k] in PLANTS for k in range(n)])
        lv = np.array([N[k].endswith('_leaves') or N[k].endswith('_log') or N[k].endswith('_wood') for k in range(n)])
        wt = np.array([N[k] in ('water', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'ice') for k in range(n)])
        g = ~(air[v] | pl[v] | lv[v])
        has = g.any(0); top = np.where(has, 383-np.argmax(g[::-1], 0), 0)
        zz, xx = np.indices((16, 16))
        tb = v[top, zz, xx]
        above = v[np.clip(top+1, 0, 383), zz, xx]
        cz, cx = divmod(i, 32)
        TOP[cz*16:cz*16+16, cx*16:cx*16+16] = np.where(has, tb, 0)
        SNOW[cz*16:cz*16+16, cx*16:cx*16+16] = np.array([[N[a] == 'snow' for a in r] for r in above]) | np.array([[N[a] in ('snow_block', 'powder_snow') for a in r] for r in tb])
        WAT[cz*16:cz*16+16, cx*16:cx*16+16] = wt[tb]
        H[cz*16:cz*16+16, cx*16:cx*16+16] = np.where(has, top-64, -999)
    return fn, rx, rz, TOP, SNOW, WAT, H, list(io.REG.keys)
