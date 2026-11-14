"""04-1B 검사 도구(설계 직후·저장 후 재판독 공용): 물 봉인·폭포 끝·기포 기둥·낙하 기둥·벽 두께·빛·걷기 시간·모양.
입력: V[y,z,x] 볼륨, origin=(x0,y0,z0), 바깥 판정용 원래 지면 g0(2D, 작업 전)."""
import math
import numpy as np
from scipy import ndimage as nd
from b41_lib import *

def names_of(V):
    return np.array(REG.names, dtype=object)

def water_checks(V, origin, spill_ok=None):
    """원천(물 level=0·기포 기둥) 옆·아래가 공기류 = 샘(넘침 칸 제외). 흐르는 물(level 1–7): 아래가 물/고체가 아니면 폭포로 이어져야.
    떨어지는 물(level 8): 아래로 따라가 원천에서 끝나야."""
    x0, y0, z0 = origin
    P = props()
    nm = REG.names; ks = REG.keys
    src = np.array([(a == 'water' and 'level=0' in k) or a == 'bubble_column' for a, k in zip(nm, ks)])[V]
    flow = np.array([a == 'water' and 'level=0' not in k for a, k in zip(nm, ks)])[V]
    fall8 = np.array([a == 'water' and k.endswith('level=8]') for a, k in zip(nm, ks)])[V]
    pas = P['passable'][V] & ~P['water'][V]
    leak = np.zeros_like(src)
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
        leak |= np.roll(pas, sh, ax) & src
    below_pas = np.zeros_like(src); below_pas[1:] = pas[:-1]
    leak |= src & below_pas
    # 흐르는 물이 퍼질 수 있는 칸: level1–7 옆이 공기이고 그 아래가 막혀 있음
    fl17 = flow & ~fall8
    below_solid = np.zeros_like(src); below_solid[1:] = (P['solid'][V] | src)[:-1]
    spread = np.zeros_like(src)
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
        spread |= np.roll(pas, sh, ax) & fl17 & below_solid
    # 떨어지는 물 기둥 끝
    bad_end = []
    ends = {'water_src': 0, 'solid': 0, 'air': 0}
    top_fall = fall8 & ~np.roll(fall8, -1, 0)
    for y, z, x in np.argwhere(fall8 & ~np.roll(fall8, 1, 0)):   # 기둥 맨 아래
        if y == 0: continue
        c = V[y-1, z, x]
        if src[y-1, z, x]: ends['water_src'] += 1
        elif P['solid'][c]: ends['solid'] += 1; bad_end.append((x+x0, y-1+y0, z+z0))
        else: ends['air'] += 1; bad_end.append((x+x0, y-1+y0, z+z0))
    lk = np.argwhere(leak)
    if spill_ok is not None:
        keep = [not spill_ok[y, z, x] for y, z, x in lk]; lk = lk[np.array(keep, bool)] if len(lk) else lk
    return dict(원천칸=int(src.sum()), 흐름칸=int(flow.sum()), 샘칸=len(lk), 샘예=[(int(x+x0), int(y+y0), int(z+z0)) for y, z, x in lk[:8]],
                옆으로퍼짐칸=int(spread.sum()), 폭포끝=ends, 폭포끝_실패예=bad_end[:6])

def bubble_check(V, origin, cells, y0b, y1b):
    x0, y0, z0 = origin
    P = props(); nm = np.array(REG.names, dtype=object)
    bad = []; n = 0
    for (x, z) in cells:
        if nm[V[y0b-y0, z-z0, x-x0]] != 'soul_sand': bad.append(('영혼모래아님', x, y0b, z))
        for y in range(y0b+1, y1b+1):
            n += 1
            c = nm[V[y-y0, z-z0, x-x0]]
            if c != 'bubble_column': bad.append(('기포아님', x, y, z, c)); continue
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = V[y-y0, z+dz-z0, x+dx-x0]
                if not (P['solid'][q] or P['water'][q]): bad.append(('옆칸공기', x+dx, y, z+dz, nm[q]))
    return dict(기둥칸=n, 문제=len(bad), 예=bad[:8])

def column_clear(V, origin, col2d_xz, ylo, yhi):
    """낙하 기둥(2D 칸 목록) 안 ylo..yhi 에 고체·물 아닌 블록(덩굴 등) 포함 막힘 칸 수"""
    x0, y0, z0 = origin
    P = props()
    bad = []
    for (x, z) in col2d_xz:
        for y in range(ylo, yhi+1):
            c = V[y-y0, z-z0, x-x0]
            if not P['air'][c]: bad.append((x, y, z, REG.names[c]))
    return dict(칸=len(col2d_xz), 막힘=len(bad), 예=bad[:6])

def thickness(V, origin, g0, cave_mask, openings, near=6):
    """물·동굴 공기에서 바깥 공기(작업 전 지면 위 공기)까지 3D 거리. openings(3D) 둘레 near 칸은 뺌."""
    x0, y0, z0 = origin
    P = props()
    ny = V.shape[0]
    Y = (np.arange(ny)+y0)[:, None, None]
    outside = (Y > g0[None]) & ~P['solid'][V] & ~cave_mask
    d = nd.distance_transform_edt(~outside)
    excl = nd.binary_dilation(openings, iterations=near) if openings.any() else np.zeros_like(openings)
    water = P['water'][V] & cave_mask
    air = cave_mask & ~P['solid'][V] & ~P['water'][V]
    wv = d[water & ~excl]; av = d[air & ~excl]
    bw = np.argwhere(water & ~excl & (d < 6))
    return dict(물_최소두께=round(float(wv.min()), 1) if wv.size else None, 공기_최소두께=round(float(av.min()), 1) if av.size else None,
                물_6미만칸=int((water & ~excl & (d < 6)).sum()), 공기_4미만칸=int((air & ~excl & (d < 4)).sum()),
                물얇은예=[(int(x+x0), int(y+y0), int(z+z0)) for y, z, x in bw[:5]],
                공기얇은예=[(int(x+x0), int(y+y0), int(z+z0)) for y, z, x in np.argwhere(air & ~excl & (d < 4))[::max(1, int((air & ~excl & (d < 4)).sum()//10))][:10]])

def light_check(V, region):
    Lt = block_light(V)
    sf, ss = stand_cells(V)
    st = (sf | ss) & region
    return dict(설수있는칸=int(st.sum()), 빛0=int((st & (Lt < 1)).sum()), 빛최소=int(Lt[st].min()) if st.any() else None,
                빛8이상비율=round(float((Lt[st] >= 8).mean()), 3) if st.any() else None), Lt

def hall_shapes(air3, origin, ys_list, labels=None):
    out = {}
    for ys in ys_list:
        m = air3[ys-origin[1]]
        lab, n = nd.label(m)
        if n == 0: continue
        sz = nd.sum(m, lab, range(1, n+1)); k = 1+int(np.argmax(sz))
        r = shape_metrics(lab == k)
        if r: out[str(ys)] = r
    return out

def straight_contour_check(g2, mask2):
    """복구 면·동굴 바닥 등고선 띠: mask 안 높이 히스토그램에서 한 높이에 몰린 비율(최대 빈도/전체)과 가장 긴 같은 높이 띠 길이"""
    v = g2[mask2]
    if v.size == 0: return None
    vals, cnt = np.unique(v, return_counts=True)
    return dict(칸=int(v.size), 최빈높이=int(vals[np.argmax(cnt)]), 최빈비율=round(float(cnt.max()/v.size), 3))
