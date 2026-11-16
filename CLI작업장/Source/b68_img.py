"""06-8 그림 도우미: 렌더 색표 보탬(그림 전용) + 백업/월드/편집 상자 읽기."""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b65_img import patch_colors
from b41_vol import load_box, REGION, clear_cache
from b41_lib import load_edits
ADD = {'green_terracotta': (76, 83, 42), 'lime_terracotta': (103, 117, 53), 'green_concrete': (73, 91, 36), 'brown_terracotta': (77, 51, 36),
       'light_gray_terracotta': (135, 107, 98), 'pink_terracotta': (162, 78, 79), 'yellow_terracotta': (186, 133, 36), 'diorite': (188, 188, 188),
       'granite': (149, 103, 85), 'bone_block': (229, 225, 207), 'dead_bush': (107, 79, 41), 'short_dry_grass': (170, 150, 90), 'tall_dry_grass': (170, 150, 90),
       'stone_bricks': (122, 121, 122), 'mossy_stone_bricks': (115, 121, 105), 'cracked_stone_bricks': (118, 117, 118), 'chiseled_stone_bricks': (119, 118, 119),
       'smooth_stone': (158, 158, 158), 'water': (63, 118, 228)}
def colors():
    patch_colors()
    import b41_render as BR
    for k, v in ADD.items(): BR.COL[k] = v
    BR._T.clear()
def box(bx, src):
    """bx=(x0,z0,x1,z1,y0,y1), src = 'world' | 백업 폴더 이름 | (백업 이름, [편집 npz…])"""
    if src == 'world':
        clear_cache(); return load_box(*bx, src=REGION, fallback=None)
    if isinstance(src, tuple):
        V = load_box(*bx, src=WS/'백업'/src[0])
        x0, z0, x1, z1, y0, y1 = bx
        for p in src[1]:
            e, old, _ = load_edits(Path(p))
            m = (e[:, 0] >= x0) & (e[:, 0] < x1) & (e[:, 2] >= z0) & (e[:, 2] < z1) & (e[:, 1] >= y0) & (e[:, 1] < y1)
            e = e[m]; V[e[:, 1]-y0, e[:, 2]-z0, e[:, 0]-x0] = e[:, 3]
        return V
    return load_box(*bx, src=WS/'백업'/src)
