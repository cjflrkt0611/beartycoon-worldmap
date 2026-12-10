"""검토4 p10: 게임 확인 /tp 자리 판독(정본 지금): 발밑 블록, 머리 위 2칸, 바이옴, 하늘 트임. + 성문에서 거인 뼈 시선(전/후). 읽기만."""
import os, sys, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
io = rd.io
PASS = {'air', 'cave_air', 'short_grass', 'fern', 'tall_grass', 'large_fern', 'leaf_litter', 'bush', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy',
        'azure_bluet', 'short_dry_grass', 'tall_dry_grass', 'wildflowers', 'pink_petals', 'moss_carpet', 'pale_moss_carpet', 'snow'}
BAD_FEET = {'water', 'lava', 'air'}
C = [('빈1 구멍 테두리 밖에서 동쪽(마루·바위 무더기·둑)', 3290, 2300, -90),
     ('빈1 벼랑 마루 안쪽 오목한 곳에서 동쪽(둑이 가장 큰 곳)', 3345, 2305, -90),
     ('빈1 못1 남동쪽 낮은 땅에서 서북서(벼랑 면·못1)', 3480, 2420, 100),
     ('빈1 북쪽 골 안에서 남남동(골·골 바닥 칠 줄)', 3270, 2165, -22),
     ('빈1 벼랑 남쪽 끝 밑에서 북쪽(벼랑 남쪽·못2·바위)', 3330, 2640, 180),
     ('빈1 못2 동쪽 물가에서 서쪽(못 바닥 점토 무리·벼랑)', 3410, 2462, 90),
     ('빈2 망루 동쪽 땅에서 동쪽(구릉 다섯)', 2010, 2175, -90),
     ('빈2 남쪽 성문 앞에서 북쪽(가운데 구릉 +16)', 2320, 2585, 180),
     ('빈2 서쪽 구릉 세 개가 한 줄인지(북서 구릉 위에서 남쪽)', 2129, 2055, 0)]


def biome_at(x, y, z):
    f = rd.AR/f'r.{x//512}.{z//512}.mca'; raw = rd.raw(f)
    p = io.payload(raw, ((z % 512)//16)*32+(x % 512)//16); root = io.parse(p)[1]; b = io.chunk_biomes(root)
    n = (y+64)//16; i = (((y % 16)//4) << 4) | (((z % 16)//4) << 2) | ((x % 16)//4)
    return io.BIO.names[b[n, i]].replace('minecraft:', '') if b[n, i] >= 0 else '?'


out = []
for lab, x0, z0, yaw in C:
    V, (RX, RZ) = rd.read_box(x0-6, z0-6, x0+6, z0+6, 'after'); Lt = rd.luts(); nm = Lt['nm']
    best = None
    for r in range(0, 7):
        for dz in range(-r, r+1):
            for dx in range(-r, r+1):
                if max(abs(dx), abs(dz)) != r: continue
                x, z = x0+dx, z0+dz; col = V[:, z-RZ, x-RX]
                top = int(np.nonzero(~Lt['air'][col])[0].max())
                # 맨 위가 덮개면 그 밑
                y = top
                while nm[col[y]] in PASS and y > 0: y -= 1
                feet = nm[col[y]]
                if feet in BAD_FEET or Lt['leaf'][col[y]] or Lt['log'][col[y]] or Lt['art'][col[y]]: continue
                h1, h2 = nm[col[y+1]], nm[col[y+2]]
                if h1 not in PASS or h2 not in PASS: continue
                sky = bool(Lt['air'][col[y+3:]].all() or all(nm[c] in PASS for c in col[y+1:]))
                best = (x, y-63, z, feet, h1, h2, sky); break
            if best: break
        if best: break
    x, y, z, feet, h1, h2, sky = best
    out.append(dict(곳=lab, tp=f'/tp @s {x} {y} {z} {yaw} 0', 발밑=feet, 머리2칸=[h1, h2], 하늘트임=sky, 바이옴=biome_at(x, y, z)))
# 성문 → 거인 뼈 시선
V, (RX, RZ) = rd.read_box(2690, 2080, 2770, 2160, 'after'); Lt = rd.luts()
bone = Lt['nm'][V] == 'bone_block'; yy, zz, xx = np.nonzero(bone)
bt = dict(최고Y=int(yy.max()-64), 자리=[int(xx[yy.argmax()]+RX), int(zz[yy.argmax()]+RZ)])
mb = np.load(rd.HERE/'p2_빈2_지도.npz'); X0, Z0 = [int(v) for v in mb['origin']]
m1 = np.load(rd.HERE/'p2_빈1_지도.npz'); X1, Z1 = [int(v) for v in m1['origin']]
def ground(st, x, z):
    for m, A, B in ((mb, X0, Z0), (m1, X1, Z1)):
        G = m['GY'+st]
        if 0 <= z-B < G.shape[0] and 0 <= x-A < G.shape[1]: return int(G[z-B, x-A])
    return None
los = {}
for gname, gx, gz in (('남쪽 성문(2320,2585)', 2320, 2585), ('성문(2401,2557)', 2401, 2557)):
    for st in ('b', 'a'):
        ey = ground(st, gx, gz)+1+1.62; tx, tz = bt['자리']; ty = bt['최고Y']+1
        d = math.hypot(tx-gx, tz-gz); tang = (ty-ey)/d; worst = -9; wpt = None
        for t in np.arange(3, d-5, 1.0):
            x, z = int(gx+(tx-gx)*t/d), int(gz+(tz-gz)*t/d); g = ground(st, x, z)
            if g is None: continue
            a = (g+1-ey)/t
            if a > worst: worst = a; wpt = (x, z, g+1)
        los[f'{gname}_{"전" if st == "b" else "후"}'] = dict(뼈꼭대기각=round(tang, 4), 땅최고각=round(worst, 4), 뼈꼭대기보임=bool(tang > worst), 가장가리는곳=wpt,
                                                         뼈가보이는높이칸=round(float((tang-worst)*d), 1))
res = dict(자리=out, 거인뼈=bt, 시선=los)
json.dump(res, open(rd.HERE/'p10_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=0))
