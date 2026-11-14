"""03-2B1 공통 정의: 접경 유형·진행도·목표·바닥 분류(측정 정의). 설계·검수·그림이 함께 쓴다.
유형
  TT 황혼→툰드라 : W2 + W11 황혼–툰드라 짝(304). p = d황혼/(d황혼+d툰드라)
  TW 툰드라→바람 : W3 + W11 툰드라–바람 짝(405). p = d툰드라/(d툰드라+d바람)
  VT 화산→황혼   : W11 화산–황혼 짝(103).        p = d화산/(d화산+d황혼)
W 안과 W11 짝의 p는 같은 거리장(03-2A 측정)이라 마스크 경계에서 끊기지 않는다 → 같은 규칙을 이어 칠하면 마스크 직선이 생기지 않는다.
물리 분류(열 단위): 1 잔디(G) 2 서리 토양·자갈(C: 거친 흙·포드졸·자갈·점토) 3 암반(R) 4 눈·얼음(S) 0 기타(모래·길·구조물)
측정 분류(7.6 세 요소)
  TT: 1=G, 2=C, 3=R∪S                     (03-2A와 달리 포드졸을 '서리 토양'에 넣음 — 사용자 결정 2의 서리 토양 정의)
  TW: 1=S, 2=R∪자갈, 3=G∪C(자갈 제외)
  VT: 화산 서명 = R∪C, 황혼 서명 = G, 눈은 중립 → 화산 서명 비율 목표 80·50·20
"""
import json
import numpy as np
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'
TYPES = ('TT', 'TW', 'VT')
TNAME = {'TT': 'W2·황혼–툰드라', 'TW': 'W3·툰드라–바람', 'VT': 'W11 화산–황혼'}
ALLOW = ('r.0.0 r.0.1 r.1.0 r.2.0 r.3.0 r.3.1 r.3.2 r.3.3 r.3.4 r.4.1 r.4.2 r.4.3 r.4.4 r.5.1 r.5.3 r.6.0 r.6.1 r.6.2 r.6.3 r.7.0 r.7.1 r.7.2 '
         'r.7.3 r.8.0 r.8.2 r.8.3 r.9.0 r.9.1 r.9.2 r.9.3 r.10.1 r.10.2 r.10.3 r.11.1 r.11.2 r.11.3').split()
# 7.6 목표(p=0.15/0.50/0.85 = 예고·혼합·진입 중심)
FLOOR_T = {'TT': [(60, 30, 10), (30, 30, 40), (10, 25, 65)],
           'TW': [(55, 40, 5), (25, 45, 30), (5, 40, 55)],
           'VT': [(80,), (50,), (20,)]}
# 나무: TT 활엽 비율, TW 활엽 비율, VT 화산 가문비 비율
TREE_T = {'TT': (60, 30, 5), 'TW': (5, 35, 65), 'VT': (80, 50, 20)}
TW_BIO = ['maple', 'copper', 'amber', 'russet', 'olive']
SNOWY = ['snowy_plains', 'snowy_taiga', 'frozen_peaks', 'snowy_slopes', 'frozen_river', 'ice_spikes', 'grove', 'jagged_peaks']
def interp3(pv, vals):
    return np.interp(pv, [0.15, 0.5, 0.85], vals)
def allow_mask(H=6000, W=6000):
    AM = np.zeros((12, 12), bool)
    for r in ALLOW:
        a, b = map(int, r.split('.')[1:3]); AM[b, a] = True
    return np.repeat(np.repeat(AM, 512, 0), 512, 1)[:H, :W]
def domains(wz, pair):
    return {'TT': (wz == 2) | ((wz == 11) & (pair == 304)),
            'TW': (wz == 3) | ((wz == 11) & (pair == 405)),
            'VT': (wz == 11) & (pair == 103)}
def zone_of(p):
    return np.where(p < 0.3, 1, np.where(p <= 0.7, 2, 3)).astype(np.uint8)
GRASS_N = ('grass_block', 'dirt', 'moss_block', 'rooted_dirt', 'mycelium')
FROST_N = ('coarse_dirt', 'podzol', 'gravel', 'clay')
ROCK_N = ('stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'diorite', 'granite', 'calcite', 'tuff', 'deepslate', 'dripstone_block',
          'basalt', 'smooth_basalt', 'polished_basalt', 'blackstone', 'magma_block', 'obsidian')
SNOW_N = ('snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice')
def lut(names):
    n = len(names)
    phys = np.zeros(n, np.uint8); grav = np.zeros(n, bool); snowl = np.zeros(n, bool)
    for i, nm in enumerate(names):
        if nm in GRASS_N: phys[i] = 1
        elif nm in FROST_N: phys[i] = 2
        elif nm in ROCK_N: phys[i] = 3
        elif nm in SNOW_N: phys[i] = 4
        grav[i] = nm == 'gravel'; snowl[i] = nm == 'snow'
    return phys, grav, snowl
def phys_map(gid, cov, names):
    phys, grav, snowl = lut(names)
    ph = phys[gid]
    ph = np.where((ph > 0) & snowl[cov], 4, ph).astype(np.uint8)
    return ph, grav[gid]
def meas_cls(t, ph, isgrav):
    """측정 분류 1·2·3 (0 = 분모 밖). VT는 1=화산 서명, 2=황혼 서명, 0=중립."""
    if t == 'TT':
        return np.select([ph == 1, ph == 2, (ph == 3) | (ph == 4)], [1, 2, 3], 0).astype(np.uint8)
    if t == 'TW':
        return np.select([ph == 4, (ph == 3) | ((ph == 2) & isgrav), (ph == 1) | ((ph == 2) & ~isgrav)], [1, 2, 3], 0).astype(np.uint8)
    return np.select([(ph == 3) | (ph == 2), ph == 1], [1, 2], 0).astype(np.uint8)
def zone_table(t, cls, dom, p, den):
    out = {}
    z = zone_of(p)
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        m = dom & den & (z == zi) & (cls > 0)
        c = np.bincount(cls[m], minlength=4)[1:]
        if t == 'VT':
            tot = max(int(c[0]+c[1]), 1); out[zn] = dict(값=[round(c[0]/tot*100, 1)], 분모=int(c[0]+c[1]))
        else:
            tot = max(int(c.sum()), 1); out[zn] = dict(값=[round(x/tot*100, 1) for x in c], 분모=int(c.sum()))
        out[zn]['목표'] = list(FLOOR_T[t][zi-1])
        out[zn]['차'] = [round(a-b, 1) for a, b in zip(out[zn]['값'], out[zn]['목표'])]
    return out
def tree_kind(lognames):
    """활엽 1, 가문비 2, 기타 0"""
    out = np.zeros(len(lognames), np.uint8)
    for i, l in enumerate(lognames):
        b = l.replace('stripped_', '').split('_log')[0].split('_wood')[0]
        if b in ('oak', 'birch', 'dark_oak', 'cherry'): out[i] = 1
        elif b == 'spruce': out[i] = 2
    return out
