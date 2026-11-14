"""8차 조사: 기존 툰드라 본체(owner 4)의 겉면 블록·덮개·나무(가문비 크기별)·바이옴을 표본 조사한다. 월드는 읽기만 한다.
출력: Editing/03-1B_툰드라표본.json (겉면·덮개 비율, 높이대별 바이옴, 나무 밀도·크기 분포),
      Editing/03-1B_가문비틀_8차.json (크기별 틀: 작음·중간·큼, 13x13 상자, 2x2 줄기 포함)
실행: python -I Source/03-1B_8차툰드라조사.py"""
import sys, json, struct
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/03-1'
own = np.load(WS/'참고/01_owner_W05.npz')['mask']
g0 = np.load(WS/'Editing/03-1A_현황.npz')['ground']
pm = np.load(WS/'Editing/03-1A_보존마스크3.npz'); pres = pm['preserve']
zz, xx = np.nonzero(own[:2048] == 4)
print('owner4 (Z<2048) 범위 X', xx.min(), xx.max(), 'Z', zz.min(), zz.max(), '칸', len(zz))
zz, xx = np.nonzero(own == 4)
print('owner4 전체 범위 X', xx.min(), xx.max(), 'Z', zz.min(), zz.max(), '칸', len(zz))

def biome_unpack(bc):
    pal = [e for e in bc['palette'][1][1]]
    if len(pal) == 1 or 'data' not in bc: return np.full(64, 0, np.int32), pal
    bits = max(1, int(np.ceil(np.log2(len(pal))))); per = 64//bits
    words = np.frombuffer(bc['data'][1], '>u8').astype(np.uint64); idx = np.arange(64)
    vals = (words[idx//per] >> ((idx % per)*bits).astype(np.uint64)) & np.uint64((1 << bits)-1)
    return vals.astype(np.int32), pal

SURF = {}; COVER = {}; BIO_BY_H = {}; BIO_ALL = {}
TREES = []; TPL = []
ncol = 0; nchunk = 0; area_cols = 0
rng = np.random.default_rng(5)
regs = sorted({(x//512, z//512) for z, x in zip(*np.nonzero(own[::64, ::64] == 4)) for x, z in [(x*64, z*64)]})
regs = [(rx, rz) for rx, rz in {(int(x)*64//512, int(z)*64//512) for z, x in zip(*np.nonzero(own[::64, ::64] == 4))}]
regs.sort()
print('리전', regs)
for rx, rz in regs:
    p = REGION/f'r.{rx}.{rz}.mca'
    raw = (BK/p.name).read_bytes() if (BK/p.name).exists() else p.read_bytes()
    for i in range(0, 1024, 2):
        cx, cz = rx*32+i % 32, rz*32+i//32
        oz, ox = cz*16+8, cx*16+8
        if oz >= own.shape[0] or ox >= own.shape[1] or own[oz, ox] != 4: continue
        if pres[min(oz, 2047), ox] and oz < 2048: continue           # 성채·칼날·길 등 인공부는 빼고
        b = payload(raw, i)
        if b is None: continue
        _, root = parse(b); v = chunk_volume(root); nchunk += 1
        names = REG.names
        nm = np.array(names, dtype=object)
        isair = np.array([n.endswith('air') for n in names])
        istree = np.array([('leaves' in n) or n.endswith('_log') or n.endswith('_wood') for n in names])
        islog = np.array([n.endswith('_log') or n.endswith('_wood') for n in names])
        isplant = np.array([n in ('snow', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'sweet_berry_bush', 'dead_bush') or 'flower' in n or 'tulip' in n or n in ('poppy', 'dandelion') for n in names])
        isfl = np.array([n in ('water', 'lava') for n in names])
        solid = ~isair[v] & ~istree[v] & ~isplant[v] & ~isfl[v]
        g = np.where(solid.any(0), 383-np.argmax(solid[::-1], 0), -1)
        wet = isfl[v].any(0)
        for lz in range(16):
            for lx in range(16):
                if g[lz, lx] < 0 or wet[lz, lx]: continue
                if g[lz, lx]+1 < 384 and isfl[v[g[lz, lx]+1, lz, lx]]: continue
                s = names[v[g[lz, lx], lz, lx]]; c = names[v[g[lz, lx]+1, lz, lx]]
                if c == 'snow':
                    lay = REG.props[v[g[lz, lx]+1, lz, lx]].get('layers', '1'); c = f'snow[{lay}]'
                SURF[s] = SURF.get(s, 0)+1; COVER[c] = COVER.get(c, 0)+1; ncol += 1
        # 바이옴(지면 높이의 섹션 셀)
        secs = {struct.unpack('>b', s_['Y'][1])[0]: s_ for s_ in root['sections'][1][1]}
        for lz in range(0, 16, 4):
            for lx in range(0, 16, 4):
                y = int(g[lz, lx])-64 if g[lz, lx] >= 0 else 64
                sy = y//16
                if sy not in secs or 'biomes' not in secs[sy]: continue
                vals, pal = biome_unpack(secs[sy]['biomes'][1])
                k = ((y % 16)//4)*16+(lz//4)*4+lx//4
                bn = pal[vals[k]]
                hb = f'{(y//20)*20}-{(y//20)*20+19}'
                BIO_BY_H.setdefault(hb, {}); BIO_BY_H[hb][bn] = BIO_BY_H[hb].get(bn, 0)+1; BIO_ALL[bn] = BIO_ALL.get(bn, 0)+1
        # 나무: 줄기 밑동(통나무 아래가 통나무·잎이 아님)
        logm = islog[v]; leafm = np.array(['leaves' in n for n in names])[v]
        bases = logm[1:] & ~logm[:-1] & ~leafm[:-1]
        for (yb, lz, lx) in zip(*np.nonzero(bases)):
            yb += 1
            col = logm[yb:, lz, lx]; th = int(np.argmin(col)) if not col.all() else len(col)
            if th < 3: continue
            # 2x2 줄기?
            two = any(all(logm[yb, lz+a, lx+b_] for a, b_ in ((0, 0), (0, dx), (dz, 0), (dz, dx))) for dz in (-1, 1) for dx in (-1, 1)
                      if 0 <= lz+dz < 16 and 0 <= lx+dx < 16)
            TREES.append(dict(x=int(cx*16+lx), z=int(cz*16+lz), y=int(yb-64), 줄기=th, 굵은줄기=bool(two), 이름=names[v[yb, lz, lx]]))
            # 틀: 13x13 상자 안 한 그루(상자 가장자리에 안 닿고, 다른 줄기 없음)
            if len(TPL) < 400 and 6 <= lz <= 9 and 6 <= lx <= 9:
                pass
        area_cols += 256
# 틀은 청크 경계를 넘을 수 있어 리전 단위로 다시 읽는다(별도 루프, 표본 나무 위치 기준)
print('청크', nchunk, '겉면 열', ncol, '나무', len(TREES))
def vol_at(x0, z0, w):
    """(x0,z0) 시작 w×w 기둥 볼륨 [y,z,x]"""
    out = np.full((384, w, w), AIR, np.int32); cache = {}
    for cz in range(z0//16, (z0+w-1)//16+1):
        for cx in range(x0//16, (x0+w-1)//16+1):
            nmr = f'r.{cx//32}.{cz//32}.mca'
            if nmr not in cache: cache[nmr] = (BK/nmr).read_bytes() if (BK/nmr).exists() else (REGION/nmr).read_bytes()
            b = payload(cache[nmr], 32*(cz % 32)+cx % 32)
            if b is None: continue
            _, root = parse(b); v = chunk_volume(root)
            for lz in range(16):
                for lx in range(16):
                    gz_, gx_ = cz*16+lz-z0, cx*16+lx-x0
                    if 0 <= gz_ < w and 0 <= gx_ < w: out[:, gz_, gx_] = v[:, lz, lx]
    return out
sp = [t for t in TREES if t['이름'] == 'spruce_log']
ths = np.array([t['줄기'] for t in sp])
q = np.percentile(ths, [33, 66]) if len(ths) else [6, 9]
CLS = {'작음': [t for t in sp if t['줄기'] <= q[0]], '중간': [t for t in sp if q[0] < t['줄기'] <= q[1]], '큼': [t for t in sp if t['줄기'] > q[1]]}
names_cache = None
for cname, lst in CLS.items():
    rng.shuffle(lst); got = 0
    for t in lst:
        if got >= 5: break
        Wb = 15; x0, z0 = t['x']-7, t['z']-7
        v = vol_at(x0, z0, Wb); names = REG.names
        logm = np.array([n == 'spruce_log' for n in names])[v]; leafm = np.array([n == 'spruce_leaves' for n in names])[v]
        y0 = t['y']+64
        sub = (logm | leafm)[y0:y0+50]
        lab, n = ndi.label(sub, structure=np.ones((3, 3, 3)))
        k = lab[0, 7, 7]
        if k == 0: continue
        comp = lab == k
        if comp[:, 0, :].any() or comp[:, -1, :].any() or comp[:, :, 0].any() or comp[:, :, -1].any(): continue
        nlog = int((comp & logm[y0:y0+50]).sum()); nleaf = int((comp & leafm[y0:y0+50]).sum())
        if nleaf < 15 or nlog < 3: continue
        # 다른 나무와 붙은 성분(줄기 2개 이상)은 버림
        basecols = comp[0] & logm[y0]
        if basecols.sum() not in (1, 4): continue
        blocks = [[int(xx_-7), int(yy_), int(zz_-7), REG.keys[int(v[y0+yy_, zz_, xx_])]] for (yy_, zz_, xx_) in zip(*np.nonzero(comp))]
        hgt = int(np.nonzero(comp.any((1, 2)))[0].max()+1)
        rad = int(max(max(abs(b_[0]), abs(b_[2])) for b_ in blocks))
        TPL.append(dict(크기=cname, 위치=[t['x'], t['y'], t['z']], 줄기=t['줄기'], 굵은줄기=t['굵은줄기'], 높이=hgt, 반지름=rad, 통나무=nlog, 잎=nleaf, 블록=blocks)); got += 1
tot = max(sum(SURF.values()), 1)
out = dict(설명='툰드라 본체(owner 4, 보존 마스크 칸 제외) 청크 표본(리전마다 청크 하나 걸러)', 청크=nchunk, 겉면열=ncol,
           겉면비율={k: round(v_/tot*100, 2) for k, v_ in sorted(SURF.items(), key=lambda t: -t[1])[:25]},
           덮개비율={k: round(v_/tot*100, 2) for k, v_ in sorted(COVER.items(), key=lambda t: -t[1])[:20]},
           바이옴={k: v_ for k, v_ in sorted(BIO_ALL.items(), key=lambda t: -t[1])}, 높이대별바이옴=dict(sorted(BIO_BY_H.items())),
           나무=dict(그루=len(TREES), 밀도_그루per1000칸=round(len(TREES)/max(ncol, 1)*1000, 2), 종류={n: sum(t['이름'] == n for t in TREES) for n in {t['이름'] for t in TREES}},
                   가문비줄기높이_p10_33_50_66_90=[int(np.percentile(ths, p)) for p in (10, 33, 50, 66, 90)] if len(ths) else None,
                   굵은줄기비율=round(float(np.mean([t['굵은줄기'] for t in sp]))*100, 1) if sp else None, 크기경계=[float(q[0]), float(q[1])]),
           틀요약=[{k: v_ for k, v_ in t.items() if k != '블록'} for t in TPL])
(WS/'Editing/03-1B_툰드라표본.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
(WS/'Editing/03-1B_가문비틀_8차.json').write_text(json.dumps(dict(틀=TPL), ensure_ascii=False), encoding='utf8')
print(json.dumps(out, ensure_ascii=False)[:4000])
