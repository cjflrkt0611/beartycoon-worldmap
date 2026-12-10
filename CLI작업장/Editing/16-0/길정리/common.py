"""16-0 길정리 공통: 다른 작업자 상자, 로비 마을 안 판정, 재질 무리."""
import numpy as np
from scipy import ndimage as nd
# 다른 작업자 몫(목록만 셈) — (이름, x0, z0, x1, z1)
BOXES = [('엘프 고리 안', 650, 2510, 1365, 3225), ('사막 외벽 안', 4030, 2635, 5800, 4155), ('바람 고원군', 4250, 1330, 5830, 2540),
         ('화산', 256, 227, 1940, 2010), ('바다 섬', 2700, 4050, 4200, 5450)]
LOBBY_BOX = (2600, 2650, 3850, 3700)
# 내 몫 진입로 상자(로비 마을 안에서 뺌)
ENTRY_W = (2300, 3235, 2612, 3400)
ENTRY_NE = (3530, 2690, 3910, 2872)
CLS = ['잔디', '숲흙', '모래·사암', '눈·얼음', '진흙·점토', '돌·자갈', '테라코타', '기타']
def cls_of(n, snowy):
    n = str(n)
    if n == 'grass_block': return 3 if snowy else 0
    if n in ('podzol', 'coarse_dirt', 'rooted_dirt', 'dirt', 'moss_block', 'pale_moss_block', 'mycelium', 'farmland', 'wheat'): return 1
    if n in ('sand', 'red_sand', 'sandstone', 'smooth_sandstone', 'red_sandstone', 'suspicious_sand', 'cut_sandstone'): return 2
    if n in ('snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice', 'snow'): return 3
    if n in ('mud', 'clay', 'packed_mud', 'muddy_mangrove_roots', 'mangrove_roots'): return 4
    if n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'calcite', 'deepslate', 'cobblestone', 'mossy_cobblestone', 'gravel', 'basalt',
             'smooth_basalt', 'blackstone', 'magma_block', 'obsidian', 'dripstone_block', 'sulfur', 'potent_sulfur', 'cobbled_deepslate', 'bedrock'): return 5
    if n.endswith('terracotta') and 'glazed' not in n: return 6
    return 7
SNOWY_B = ('snowy_', 'frozen_', 'ice_spikes', 'grove', 'jagged_peaks')
def lobby_inside(G, OX, OZ):
    """로비 고원 윗면(벼랑 고리 안) 마스크(전체 배열 크기 bool). 진입로 상자는 뺌."""
    x0, z0, x1, z1 = LOBBY_BOX
    sub = G[z0-OZ:z1-OZ, x0-OX:x1-OX]
    m = sub >= 150
    lab, n = nd.label(m); c = lab[3219-z0, 3070-x0]
    m = lab == c
    m = nd.binary_fill_holes(nd.binary_closing(m, np.ones((9, 9)), iterations=2))
    out = np.zeros(G.shape, bool); out[z0-OZ:z1-OZ, x0-OX:x1-OX] = m
    for (a, b, c_, d) in (ENTRY_W, ENTRY_NE): out[b-OZ:d-OZ, a-OX:c_-OX] = False
    return out
def box_of(x, z):
    for nm, a, b, c, d in BOXES:
        if a <= x <= c and b <= z <= d: return nm
    return None
