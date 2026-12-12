"""던전 1호(지하 왕묘)·2호(기계 무덤) 새 입구 시안. 세계 쓰기 없음. 좌표는 새 자리 기준. D1/D2 = 옮기는 양."""
import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
from scipy import ndimage as nd
_c0 = vox.color_of; CO = (('oxidized',(82,162,132)),('weathered',(108,153,110)),('exposed',(161,125,103)),('chiseled_sandstone',(216,202,154)),('smooth_sandstone',(224,214,170)),('cut_sandstone',(217,206,159)),('sandstone',(216,203,155)),('gilded',(92,66,40)),('raw_gold',(221,169,46)),('gold',(246,208,61)),('deepslate',(74,74,80)),('mossy',(105,115,90)),('white_wool',(233,236,236)),('orange_wool',(240,118,19)),('barrel',(134,100,58)))
def _c(n):
    for k, v in CO:
        if k in n and 'red_' not in n: return tuple(q/255 for q in v)
    return _c0(n)
vox.color_of = _c
M = 'minecraft:'; NAT = ('stone','dirt','grass_block','sand','sandstone','terracotta','coarse_dirt','gravel','andesite','podzol','red_sand')
class W:
    def __init__(s, x0, z0, x1, z1): s.V, s.o = box(L.AR, x0, z0, x1, z1); s.V = s.V.copy(); s.V0 = s.V.copy(); s.r = np.random.default_rng(1213)
    def g(s, x, z):
        c = s.V0[:, z-s.o[1], x-s.o[0]]; y = 383
        while N[c[y]] not in NAT: y -= 1
        return y-64
    def put(s, x, y, z, b): s.V[y+64, z-s.o[1], x-s.o[0]] = ps(M+b)
    def at(s, x, y, z): return N[s.V[y+64, z-s.o[1], x-s.o[0]]]
    def mix(s, *bs): return bs[min(int(s.r.random()**1.6*len(bs)), len(bs)-1)]
def noise(S, sg, seed): n = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(S), sg); return n/n.std()
DS = ('deepslate_bricks','cracked_deepslate_bricks','deepslate_tiles','cracked_deepslate_tiles'); ST = ('stone_bricks','mossy_stone_bricks','cracked_stone_bricks')
SS = ('cut_sandstone','smooth_sandstone','sandstone'); CU = ('oxidized_cut_copper','weathered_cut_copper','oxidized_copper')
def clear(w, xs, zs, y0, y1):
    for x in xs:
        for z in zs:
            for y in range(y0, y1+1): w.put(x, y, z, 'air')
def stairs_down(w, x0, zs, y0, n, d):      # (x 방향) 계단 구멍 시늉
    for i in range(n):
        for z in zs:
            for y in range(y0-i+1, y0+1): w.put(x0+d*i, y, z, 'air')
            w.put(x0+d*i, y0-i, z, 'deepslate_brick_stairs[facing=west]')
def king_A(w, D):         # 긴 봉분: 풀 덮인 무덤 언덕 + 서쪽 돌문, 안 방에 계단과 다락문
    dx, dy, dz = D; cx, cz, y0 = 2141+dx, 2723+dz, 71+dy; n1 = noise((60, 90), 4, 5)
    for x in range(cx-26, cx+34):
        for z in range(cz-20, cz+21):
            u = ((x-cx-3)/27)**2+((z-cz)/17)**2; h = 10.5*max(0, 1-u)**.62+n1[z-cz+25, x-cx+30]*.8*(u < .95)
            if u >= 1 or h < .6 or x < cx-13: continue
            g = w.g(x, z); top_ = y0+int(round(h))
            for y in range(min(g, y0)+1, top_+1): w.put(x, y, z, w.mix(*ST) if x <= cx-12 else 'dirt')
            if top_ > g: w.put(x, g, z, 'dirt')
            w.put(x, max(top_, g), z, 'grass_block[snowy=false]')
            if .86 < u < .985 and w.r.random() < .62: [w.put(x, y, z, w.mix(*ST, 'andesite')) for y in range(y0, y0+1+int(w.r.integers(1, 3)))]
            elif w.r.random() < .3: w.put(x, max(top_, g)+1, z, 'short_grass')
    for x in range(cx-13, cx+3):                       # 안 방(돌방)
        for z in range(cz-7, cz+8):
            for y in range(y0, y0+8):
                e = x == cx+2 or abs(z-cz) == 7 or y in (y0, y0+7); w.put(x, y, z, w.mix(*DS) if e else 'air')
    for z in range(cz-15, cz+16):                      # 서쪽 앞벽과 문
        hh = 10.4-max(0, abs(z-cz)-4)*.75+(w.r.random() < .3)
        for x in (cx-15, cx-14, cx-13):
            for y in range(w.g(x, z) if abs(z-cz) > 2 else y0, int(y0+hh)+1):
                if abs(z-cz) <= 2 and y0 < y <= y0+5-(abs(z-cz) == 2): w.put(x, y, z, 'air')
                else: w.put(x, y, z, w.mix(*(ST if abs(z-cz) > 3 else DS)))
    for z in (cz-3, cz+3):
        for y in range(y0+1, y0+8): w.put(cx-16, y, z, 'polished_deepslate')
        w.put(cx-16, y0+8, z, 'chiseled_deepslate')
    for z in range(cz-1, cz+2): w.put(cx-16, y0+7, z, 'gilded_blackstone'); w.put(cx-16, y0+8, z, 'gold_block' if z != cz else 'raw_gold_block')
    w.put(cx-16, y0+9, cz, 'gold_block'); w.put(cx-16, y0+9, cz-2, 'gold_block'); w.put(cx-16, y0+9, cz+2, 'gold_block')
    for i, x in enumerate(range(cx-34, cx-16)):        # 앞길 판석과 선돌
        for z in range(cz-2, cz+3):
            g = w.g(x, z)
            if w.r.random() < .3+.04*i: w.put(x, g, z, w.mix(*ST, 'cobblestone')); w.put(x, g+1, z, 'air')
    for x, z, h in ((cx-21, cz-7, 5), (cx-22, cz+7, 4), (cx-29, cz-6, 3), (cx-28, cz+7, 6)):
        g = w.g(x, z)
        for y in range(g, g+h+1):
            for a in (0, 1): w.put(x, y, z+a, w.mix('polished_deepslate', 'cobbled_deepslate')) if y < g+h or a == 0 else None
    stairs_down(w, 2133+dx, range(2721+dz, 2724+dz), y0, 5, 1); w.put(2134+dx, y0, 2727+dz, 'iron_trapdoor[half=top,open=false]'); return (cx-15, y0, cz)
def king_B(w, D):         # 무너진 왕릉 뜰: 판석 뜰, 부러진 기둥, 왕관 벽, 하늘 트인 계단
    dx, dy, dz = D; cx, cz, y0 = 2137+dx, 2722+dz, 71+dy; n1 = noise((60, 60), 3, 6)
    for x in range(cx-17, cx+18):
        for z in range(cz-14, cz+15):
            g = w.g(x, z); e = max(abs(x-cx)/17, abs(z-cz)/14)+.07*n1[z-cz+25, x-cx+25]
            if e > .98: continue
            for y in range(min(g, y0), y0+1): w.put(x, y, z, 'dirt')
            for y in range(y0+1, max(g, y0)+3): w.put(x, y, z, 'air')
            w.put(x, y0, z, 'grass_block[snowy=false]' if w.r.random() < max(.08, (e-.55)*2) else w.mix(*DS, *ST))
    for i, (x, z) in enumerate([(cx+a, cz+b) for b in (-9, 9) for a in (-12, -6, 0, 6, 12)]):
        h = (8, 3, 7, 8, 5, 4, 8, 2, 6, 8)[i]
        for a in (0, 1):
            for b in (0, 1):
                for y in range(y0+1, y0+1+h-(w.r.random() < .4)*(a+b)): w.put(x+a, y, z+b, w.mix('polished_deepslate', *DS[:2]))
        if h == 8: [w.put(x+a, y0+9, z+b, 'chiseled_deepslate') for a in range(-1, 3) for b in range(-1, 3)]
    for z in range(cz-7, cz+8):                        # 왕관 벽(동쪽)
        hh = 11-abs(z-cz)*.7-(w.r.random() < .35)
        for x in (cx+14, cx+15): [w.put(x, y, z, w.mix(*DS)) for y in range(y0+1, int(y0+hh))]
    for z, h in ((-3, 8), (-2, 7), (-1, 7), (0, 8), (1, 7), (2, 7), (3, 8)): [w.put(cx+13, y, cz+z, 'gilded_blackstone' if y < y0+h else 'gold_block') for y in range(y0+6, y0+h+1)]
    for x in range(2131+dx, 2141+dx):                  # 계단 둘레 난간
        for z in (2719+dz, 2725+dz): w.put(x, y0+1, z, w.mix('polished_deepslate_wall', 'deepslate_brick_wall'))
    stairs_down(w, 2133+dx, range(2721+dz, 2724+dz), y0, 7, 1); w.put(2134+dx, y0, 2727+dz, 'iron_trapdoor[half=top,open=false]'); return (cx-17, y0, cz)
def gear(w, c, R, ax, tilt=0):                          # 톱니: ax 'x' = 남북으로 선 바퀴
    cx, cy, cz = c
    for a in range(-R-2, R+3):
        for b in range(-R-2, R+3):
            r = np.hypot(a, b); t = np.degrees(np.arctan2(b, a)) % 45
            if r <= R+.3 and (r > R-1.6 or r < 1.6 or min(abs(a), abs(b)) < .6) or (R < r <= R+2 and t < 20):
                x, y, z = (cx+int(round(b*tilt)), cy+b, cz+a) if ax == 'x' else (cx+a, cy+b, cz+int(round(b*tilt)))
                if w.at(x, y, z) in ('air','cave_air') or r <= R: w.put(x, y, z, w.mix(*CU))
def mach_A(w, D):         # 모래에 반쯤 묻힌 사암 탑문 + 녹슨 톱니
    dx, dy, dz = D; cx, z0, ys = 4742+dx, 3146+dz, 63+dy; G = w.g(cx, z0+8)
    n = G-ys
    for i in range(n+1):                               # 계단을 땅까지 이음(남쪽으로)
        for x in range(cx-1, cx+2):
            z = z0+i
            for y in range(ys+i+1, G+8): w.put(x, y, z, 'air')
            w.put(x, ys+i, z, 'sandstone_stairs[facing=south]' if i else 'cut_sandstone')
        for x in (cx-2, cx+2): [w.put(x, y, z0+i, w.mix(*SS)) for y in range(ys+i, G+1)]
    zf = z0+n-1
    for s in (-1, 1):                                  # 탑 둘(안으로 기움), 한쪽은 무너짐
        H_ = 12 if s < 0 else 8
        for y in range(G-1, G+H_+1):
            k = (y-G)//4
            for a in range(3+(0), 10-k):
                for z in range(zf-5+k, zf+2-(k > 1)):
                    if s > 0 and y > G+H_-3 and w.r.random() < .25*(y-G-H_+3)+.1*(a > 6): continue
                    w.put(cx+s*a, y, z, 'chiseled_sandstone' if (y-G) % 6 == 4 and z == zf+1 else w.mix(*SS))
        if s < 0: [w.put(cx+s*a, G+H_+1, z, 'smooth_sandstone_slab[type=bottom]') for a in range(3, 8) for z in range(zf-2, zf+1)]
    for a in range(-3, 4):
        for z in range(zf-3, zf+1): [w.put(cx+a, y, z, 'orange_terracotta' if y == G+7 else w.mix(*SS)) for y in (G+6, G+7, G+8)]
    gear(w, (cx+13, G+3, zf-2), 6, 'z', .45); gear(w, (cx-14, G+1, zf+7), 3, 'x', .4)
    for a, b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)): w.put(cx+a, G+7+b, zf+1, 'oxidized_copper')
    nz = noise((60, 60), 4, 9)                         # 바람에 쌓인 모래
    for x in range(cx-22, cx+23):
        for z in range(zf-14, zf+10):
            if abs(x-cx) <= 2 and z >= zf-1: continue
            d = min(np.hypot(x-cx-6, z-zf+6)/13, np.hypot(x-cx+9, z-zf+5)/10); h = int(round(5.2*max(0, 1-d**1.6)+.5*nz[z-zf+25, x-cx+25]*(d < 1)))
            g = w.g(x, z)
            for y in range(g+1, g+h+1):
                if w.at(x, y, z) == 'air' and not (abs(x-cx) <= 2 and y > G-9 and z > zf-6): w.put(x, y, z, 'sand')
    return (cx, G, zf+1)
def mach_B(w, D):         # 발굴터: 판 구덩이, 사암 바닥 조각, 나무 비계, 드러난 녹슨 기계 조각
    dx, dy, dz = D; cx, z0, ys = 4742+dx, 3146+dz, 63+dy; G = w.g(cx, z0+12); nz = noise((60, 60), 3, 11); cz = z0+9
    for x in range(cx-17, cx+18):
        for z in range(cz-14, cz+15):
            r = np.hypot((x-cx)/15, (z-cz)/11.5)+.07*nz[z-cz+25, x-cx+25]; g = w.g(x, z)
            if r < 1:
                f = max(ys, g-int((1-r)*9)); 
                for y in range(f+1, g+6): w.put(x, y, z, 'air')
                w.put(x, f, z, w.mix('sand','sandstone','smooth_sandstone') if f > ys else w.mix(*SS, 'sand')); [w.put(x, y, z, 'sandstone') for y in range(f-2, f)]
            elif r < 1.28 and abs(x-cx) > 4: [w.put(x, y, z, 'sand') for y in range(g+1, g+1+int((1.3-r)*9))]
    for x in range(cx-5, cx+6):                        # 무덤 문: 구덩이 북쪽 벽
        for y in range(ys, G+4):
            for z in (z0, z0+1):
                if abs(x-cx) <= 1 and ys < y <= ys+4: w.put(x, y, z, 'air')
                elif abs(x-cx) <= 5-(y > G+1)*2: w.put(x, y, z, 'chiseled_sandstone' if abs(x-cx) == 2 else 'orange_terracotta' if y == ys+6 else w.mix(*SS))
    gear(w, (cx+9, G, cz+1), 4, 'x', .35); gear(w, (cx-10, G-1, cz+3), 3, 'z', .5)
    for x in range(cx-13, cx-6): w.put(x, ys+2, cz-5, 'oxidized_cut_copper'); w.put(x, ys+3, cz-5, 'oxidized_cut_copper')
    for x, z in ((cx-9, cz+8), (cx-5, cz+8), (cx-9, cz+11), (cx-5, cz+11)): [w.put(x, y, z, 'spruce_fence') for y in range(ys, G+5)]
    for x in range(cx-10, cx-3):
        for z in range(cz+7, cz+13): w.put(x, G+5, z, 'white_wool' if (x+z) % 5 else 'orange_wool'); w.put(x, G+1, z, 'spruce_planks')
    for x, y, z in ((cx+6, G+1, cz+13), (cx+7, G+1, cz+13), (cx+6, G+2, cz+13), (cx+12, G+1, cz+9)): w.put(x, y, z, 'barrel')
    return (cx, G, cz+13)
def mk(kind, opt, T, pad=190):
    if kind == 'king': dx, dz = T; w = W(2137+dx-pad, 2722+dz-pad, 2137+dx+pad, 2722+dz+pad); gs = [w.g(x+dx, z+dz) for x in range(2122, 2152, 3) for z in range(2708, 2738, 3)]; D = (dx, int(np.median(gs))-71, dz); return w, D, (king_A if opt == 'A' else king_B)(w, D)
    dx, dz = T; w = W(4742+dx-pad, 3150+dz-pad, 4742+dx+pad, 3150+dz+pad); D = (dx, w.g(4742+dx, 3154+dz)-66, dz); return w, D, (mach_A if opt == 'A' else mach_B)(w, D)
if __name__ == '__main__':
    ims = []
    for kind, T, nm in (('king', (1520, -224), '지하 왕묘'), ('mach', (-304, 544), '기계 무덤')):
        for opt in 'AB':
            w, D, (x, y, z) = mk(kind, opt, T); print(nm, opt, '옮김', D, '문 앞', (x, y, z))
            if kind == 'king': cams = ((x-24, y+3, z-13, -62, 0), (x-20, y+20, z+22, -135, 30))
            else: cams = ((x-9, y+3, z+24, -160, 0), (x+22, y+20, z+18, 135, 32))
            for i, (a, b, c, yaw, pit) in enumerate(cams): ims.append(label(eye(w.V, w.o, (a+.5, b+1.6, c+.5), yaw, pit, W=760, Hh=440, far=185), f'{nm} {opt}안 — '+('걸어오면서' if i == 0 else '위에서')))
    grid(ims, 2).save(PRE/'던전옮김_입구안.png')
