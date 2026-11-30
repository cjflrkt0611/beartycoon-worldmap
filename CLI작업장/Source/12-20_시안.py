# -*- coding: utf-8 -*-
"""12-20 고칠 안 시안(메모리 편집 → Editing\\12-20\\판독_C1안.npz, 판독_C2안.npz). 세계 파일에는 쓰지 않는다.
C1: (가) 입구 문턱 1칸 턱 낮추기 (나) 사다리 33칸 → 홀 남·동벽 '폭포 옆 바위 선반 오르막'(P4 남동 끝 → P5 동끝), 사다리 줄은 바위로 메움
C2: (다) 입구 앞 1칸 턱 2단 → 반블록 (라) R4→R5 사다리 위 좁은 굴(폭3·높이3) → 폭 5–6·높이 4–5
결과 수치: Editing\\12-20\\시안.json"""
import sys, json, math
from pathlib import Path
import numpy as np
import importlib.util
sp = importlib.util.spec_from_file_location('g', str(Path(__file__).resolve().parent/'12-20_그림공용.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
W = G.W; ED = G.ED

def nz(x, z, seed, sc): return float(G.fbm2(np.array([x], np.float32), np.array([z], np.float32), seed, sc)[0])

def c1_edits(D):
    V = D['V']; x0, z0, x1, z1, y0, y1 = D['box']; keys = D['keys']; T = W.tables(keys); NC = T['nocol']
    st = {}
    AIR = G.key_id(D, 'minecraft:cave_air')
    stone = [G.key_id(D, 'minecraft:'+b) for b in ('stone', 'andesite', 'tuff', 'stone')]
    top = [G.key_id(D, 'minecraft:'+b) for b in ('stone', 'mossy_cobblestone', 'moss_block', 'andesite', 'stone')]
    slab = [G.key_id(D, 'minecraft:'+b+'[type=bottom,waterlogged=false]') for b in ('stone_slab', 'mossy_cobblestone_slab', 'andesite_slab', 'stone_slab', 'cobblestone_slab')]
    lichen = G.key_id(D, 'minecraft:glow_lichen[down=false,east=false,north=false,south=false,up=false,waterlogged=false,west=false]')
    shroom = G.key_id(D, 'minecraft:shroomlight')
    NC = W.tables(D['keys'])['nocol']
    def L(x, y, z): return y-y0, z-z0, x-x0
    out = {}
    # (가) 입구 문턱: X4309–4311, Z1966–1987 에서 Y73 이 막혀 있고 양옆 바닥이 Y72 인 칸 → 공기
    n = 0
    for x in range(4308, 4313):
        for z in range(1964, 1990):
            a = L(x, 73, z); b = L(x, 72, z)
            if not NC[V[a]] and not NC[V[b]] and NC[V[L(x, 74, z)]] and NC[V[L(x, 75, z)]]:
                V[a] = AIR; n += 1
    out['가_문턱_걷은칸'] = n
    # (가-2) S3 벽 속 굴 끝(발 152) → P4 남쪽 바닥(발 155) 1칸 턱 3단 → 10칸에 걸친 반블록 경사
    n2 = 0
    for x in range(4358, 4365):
        F = round((152.5+2.5*(x-4358)/6)*2)/2
        for z in range(1964, 1969):
            if not any(NC[V[L(x, y, z)]] and not NC[V[L(x, y-1, z)]] for y in range(150, 158)): continue
            fl = int(math.floor(F))
            for y in range(fl-3, fl+5):
                want = None
                if y < fl-1 or (y == fl-1): want = stone[0]
                if y == fl and F != fl: want = slab[0]
                if y >= fl+(1 if F != fl else 0): want = AIR
                cur = V[L(x, y, z)]
                if cur < len(T['water']) and T['water'][cur]: continue
                if want is not None and cur != want:
                    V[L(x, y, z)] = want; n2 += 1
    out['가2_S3끝_경사칸'] = n2
    # (나) 선반: 홀 중심 (4410,1962), 각도 82.7°(남, P4 남동 끝) → −71.6°(북, P5 동끝)
    cx, cz = 4410.0, 1962.0
    a0, a1 = 97.0, -98.0
    # 호 길이 어림: 각도마다 벽 반지름
    def wall_r(th, y):
        r = 20.0
        ca, sa = math.cos(math.radians(th)), math.sin(math.radians(th))
        while r < 80:
            x = int(round(cx+ca*r)); z = int(round(cz+sa*r))
            if not NC[V[L(x, y, z)]]: return r
            r += 0.5
        return r
    ths = np.arange(a0, a1, -0.25)
    rr = np.array([wall_r(t, 172) for t in ths]); seg = np.abs(np.radians(0.25))*rr
    s = np.concatenate([[0], np.cumsum(seg)])[:-1]; S = s[-1]+seg[-1]
    out['나_선반_호길이'] = round(float(S), 1)
    filled = carved = 0; water_touch = 0; lip_n = 0; lich = 0; ladder_fill = 0
    floor_at = {}
    Fs = []; Rs = []
    for t, sk in zip(ths, s):
        u = min(1.0, max(0.0, (sk-9.0)/(S-9.0-22.0)))   # 처음 9칸·끝 22칸은 평평(P4·P5 바닥과 맞물림)
        F = 155.0+33.0*(u+0.012*math.sin(2*math.pi*2.3*u)*(1-u)*4*u)
        F = round(F*2)/2; Fs.append(F)
        Rs.append(min(wall_r(t, int(math.ceil(F))+1), wall_r(t, int(math.ceil(F))+3)))
    Rs = np.array(Rs)
    k = 25; pad = np.pad(Rs, k, mode='edge')
    med = np.array([np.median(pad[i:i+2*k+1]) for i in range(len(Rs))])
    pad = np.pad(med, 12, mode='edge'); Rsm = np.convolve(pad, np.ones(25)/25, mode='valid')
    out['나_벽반지름_원래최대·평활최대'] = [round(float(Rs.max()), 1), round(float(Rsm.max()), 1)]
    lastlight = -99.0
    for t, sk, F, R in zip(ths, s, Fs, Rsm):
        w = 5.6+1.6*nz(t*3, 7, 11, 18)
        cut = 0.5+1.0*nz(t*3, 3, 12, 9)
        R = float(R)
        ca, sa = math.cos(math.radians(t)), math.sin(math.radians(t))
        for rq in np.arange(R-w-1.0, R+cut, 0.5):
            for lat in (-0.5, 0, 0.5):
                x = int(round(cx+ca*rq-sa*lat)); z = int(round(cz+sa*rq+ca*lat))
                key = (x, z)
                if key in floor_at and floor_at[key] >= F: continue
                floor_at[key] = F
                d_in = R-rq       # 벽에서 홀 쪽으로 떨어진 거리
                edge = rq < R-w   # 바깥 턱 줄
                th_ = 2.0+3.0*max(0.0, 1-d_in/w)+1.5*nz(x, z, 13, 6)
                fl = int(math.floor(F))   # 발 높이 정수부
                # 바닥
                if F == fl:
                    fb = fl-1
                    V[L(x, fb, z)] = top[int(nz(x, z, 14, 5)*4.99) % 5]
                else:
                    fb = fl
                    V[L(x, fb, z)] = slab[int(nz(x, z, 15, 5)*4.99) % 5]
                    V[L(x, fb-1, z)] = stone[0]
                for y in range(int(fb-1-th_), fb-1):
                    if NC[V[L(x, y, z)]] and not T['water'][V[L(x, y, z)]] if V[L(x, y, z)] < len(T['water']) else False:
                        V[L(x, y, z)] = stone[int(nz(x, y*3, 16, 4)*3.99) % 4]; filled += 1
                # 머리 위 4칸 비움
                for y in range(fb+1, fb+5):
                    c = V[L(x, y, z)]
                    if c < len(T['water']) and T['water'][c]: water_touch += 1; continue
                    if c < len(NC) and not NC[c]: carved += 1
                    V[L(x, y, z)] = AIR
                if edge and 9.0 < sk < S-24.0:
                    h = 1+(1 if nz(x, z, 17, 4) > 0.62 else 0)
                    for y in range(fb+1, fb+1+h): V[L(x, y, z)] = stone[int(nz(x, z, 18, 3)*3.99) % 4]
                    lip_n += 1
        # 빛: 벽 쪽 머리 높이에 발광 이끼(불규칙 간격)
        if sk-lastlight > 4.0+3.0*nz(t*5, 1, 19, 3):
            lastlight = sk
            y = int(math.floor(F))+2+int(nz(t, 2, 20, 2)*1.99)
            for rq in np.arange(R-1, R+cut+4, 0.5):
                x = int(round(cx+ca*rq)); z = int(round(cz+sa*rq))
                c = V[L(x, y, z)]
                if c != AIR and not (c < len(NC) and NC[c]):
                    V[L(x, y, z)] = shroom; lich += 1; break
    out.update(나_선반_발판칸=len(floor_at), 나_받침메움=filled, 나_벽깎음=carved, 나_물칸충돌=water_touch, 나_가장자리턱=lip_n, 나_버섯불=lich)
    out['나_평균경사'] = f'1:{(S-31)/33:.1f}'
    # 사다리 줄 메움
    for y in range(154, 189):
        for (x, z) in ((4358, 1948),):
            if W.base(D['keys'][V[L(x, y, z)]]) == 'ladder': V[L(x, y, z)] = stone[0]; ladder_fill += 1
    for (x, y, z) in ((4358, 166, 1949), (4358, 167, 1949), (4358, 177, 1947), (4358, 178, 1947)):
        V[L(x, y, z)] = stone[0]
    out['나_사다리메움'] = ladder_fill
    return out

def c2_edits(D):
    V = D['V']; x0, z0, x1, z1, y0, y1 = D['box']; keys = D['keys']; T = W.tables(keys); NC = T['nocol']
    def L(x, y, z): return y-y0, z-z0, x-x0
    AIR = G.key_id(D, 'minecraft:cave_air')
    stone = G.key_id(D, 'minecraft:stone'); tuff = G.key_id(D, 'minecraft:tuff')
    sl = G.key_id(D, 'minecraft:stone_slab[type=bottom,waterlogged=false]')
    lichen = G.key_id(D, 'minecraft:glow_lichen[down=false,east=false,north=false,south=false,up=false,waterlogged=false,west=false]')
    T = W.tables(D['keys']); NC = T['nocol']
    out = {}
    # (다) 입구 앞 턱: 서는 높이 78→79→80 인 줄 사이에 반블록
    sl_n = 0
    for z in range(2253, 2261):
        for x in range(5330, 5337):
            # 발 높이 계산(꽉 찬 블록 윗면)
            col = [not NC[V[L(x, y, z)]] for y in range(74, 84)]
            top_ = max([74+i for i, c in enumerate(col) if c and not any(col[i+1:i+3])] or [0])
            colE = [not NC[V[L(x+1, y, z)]] for y in range(74, 84)]
            topE = max([74+i for i, c in enumerate(colE) if c and not any(colE[i+1:i+3])] or [0])
            if top_ and topE and topE-top_ == 1 and NC[V[L(x, top_+1, z)]] and NC[V[L(x, top_+2, z)]] and NC[V[L(x, top_+3, z)]]:
                V[L(x, top_+1, z)] = sl; sl_n += 1
    out['다_입구앞_반블록'] = sl_n
    # (라) R4→R5 사다리 위 좁은 굴 넓히기: 중심선 X5521.5, Z2168–2184, 발 Y194
    carved = 0; floor = 0; lich = 0
    for z in range(2167, 2186):
        half = 2.6+1.6*float(G.fbm2(np.array([z*1.0], np.float32), np.array([3.0], np.float32), 21, 5)[0])
        cxl = 5521.5+1.4*math.sin(z/3.3)+0.6*math.sin(z/1.7+1)
        for x in range(5515, 5529):
            if abs(x-cxl) > half: continue
            # 천장: 가운데가 높고 가장자리가 낮은 굽은 아치 + 덩어리 노이즈(높이 4–6)
            edge = abs(x-cxl)/max(half, 1e-3)
            hh = int(round(4.2+1.8*(1-edge**2)+1.2*float(G.fbm2(np.array([x*1.0], np.float32), np.array([z*1.0], np.float32), 22, 3)[0])-0.6))
            hh = max(4 if edge < 0.8 else 3, hh)
            for y in range(194, 194+hh):
                c = V[L(x, y, z)]
                if T['water'][c] if c < len(T['water']) else False: continue
                if not NC[c] if c < len(NC) else False:
                    if W.base(D['keys'][c]) in ('ladder',): continue
                    V[L(x, y, z)] = AIR; carved += 1
            c = V[L(x, 193, z)]
            if (NC[c] if c < len(NC) else True) and W.base(D['keys'][c]) != 'ladder': V[L(x, 193, z)] = stone if (x+z) % 3 else tuff; floor += 1
        if z % 5 == 2:
            V[L(int(cxl-half), 196, z)] = lichen; lich += 1
    out.update(라_깎은칸=carved, 라_바닥메움=floor, 라_발광이끼=lich)
    return out

if __name__ == '__main__':
    res = {}
    for name, fn in (('C1', c1_edits), ('C2', c2_edits)):
        D = G.load(name); V0 = D['V'].copy()
        r = fn(D); r['바뀐칸'] = int((D['V'] != V0).sum())
        ch = np.nonzero(D['V'] != V0); x0, z0, x1, z1, y0, y1 = D['box']
        r['바뀐범위'] = [int(ch[2].min()+x0), int(ch[0].min()+y0), int(ch[1].min()+z0), int(ch[2].max()+x0), int(ch[0].max()+y0), int(ch[1].max()+z0)]
        np.savez_compressed(ED/f'판독_{name}안.npz', V=D['V'], keys=np.array(D['keys']), box=np.array(D['box']), BL=D['BL'], SK=D['SK'])
        np.save(ED/f'{name}안_바뀐칸.npy', np.stack(ch, 1).astype(np.int16))
        res[name] = r; print(name, json.dumps(r, ensure_ascii=False), flush=True)
    json.dump(res, open(ED/'시안.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
