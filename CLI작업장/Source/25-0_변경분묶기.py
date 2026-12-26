"""25-0 공동 개발 서버용 변경분 묶기: 기준판(12/15b) ↔ 우리 최종판을 칸마다 견줘 blocks/*.json.xz 로 쓴다. 세계는 모두 읽기만.
python -I -X utf8 25-0_변경분묶기.py <기준 세계> <우리 배포본 세계> <지금 정본 세계 또는 -> <저장소 폴더> <작업 목록 폴더>...
- 맵(0~5999) 밖과 저절로 바뀐 것뿐인 청크(농지 물기·작물 자람·잎 거리·물 얼기·안 바른 구리 녹·잔디↔흙)는 뺀다. 작업 목록에 있는 칸이 든 청크는 빼지 않는다.
- 배포본 뒤에 정본에서 손으로 고친 칸은 HAND(사람 손 말고는 생길 수 없는 바뀜)만 더한다.
"""
import sys, json, lzma, base64, collections, glob
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, b31_io as io
SUB = 'dimensions/minecraft/overworld/region'
GROW = {'farmland', 'grass_block', 'podzol', 'mycelium', 'wheat', 'carrots', 'potatoes', 'beetroots', 'sweet_berry_bush', 'sugar_cane', 'cactus', 'kelp'}
nm = lambda k: k.split('[')[0].replace('minecraft:', '')

def rust(n):
    if 'waxed' in n: return n
    for q in ('oxidized_', 'weathered_', 'exposed_'): n = n.replace(q, '')
    return n.replace('copper_block', 'copper')

def natural(a, b):
    p, q = nm(a), nm(b)
    if p == q: return p in GROW or (p.endswith('_leaves') and a.replace('distance=', '')[-40:] != '' and [s for s in a[:-1].split('[')[1].split(',') if 'distance' not in s] == [s for s in b[:-1].split('[')[1].split(',') if 'distance' not in s])
    return {p, q} in ({'grass_block', 'dirt'}, {'water', 'ice'}) or rust(p) == rust(q)

# 배포 뒤 정본에서 사람이 고친 것으로 보는 바뀜: 이 블록들이 사라지거나 놓인 것
def hand(a, b):
    p, q = nm(a), nm(b)
    if p == q: return p.endswith('_pane')
    return q == 'air' and p not in ('short_grass', 'fern', 'vine', 'snow', 'cave_vines', 'cave_vines_plant', 'sugar_cane', 'cactus') and not p.endswith('_leaves') or \
        p in ('air', 'cave_air') and q not in ('snow', 'vine', 'water', 'lava', 'cave_vines', 'cave_vines_plant', 'sugar_cane', 'cactus', 'short_grass', 'fern', 'kelp', 'air', 'cave_air')

def chunk(p):
    R = io.parse(p)[1]
    return io.chunk_volume(R), {tuple(io.gint(e, q) for q in 'xyz'): e for e in (R['block_entities'][1][1] if 'block_entities' in R else [])}

def work(a):
    fn, B, O, N, out, mine = a; rn = fn[:-4]; rx, rz = map(int, rn[2:].split('.')); raw = [(Path(w)/SUB/fn).read_bytes() if w and (Path(w)/SUB/fn).exists() else b'' for w in (B, O, N)]
    r = collections.Counter(); pal = {}; P = lambda g: pal.setdefault(int(g), len(pal)); chunks = {}; bes = []; hands = []
    for i in range(1024):
        cx, cz = rx*32+i % 32, rz*32+i//32
        if not (0 <= cx < 375 and 0 <= cz < 375): continue
        b, o, n = (io.payload(q, i) if len(q) >= 8192 else None for q in raw)
        if b is None or o is None: r['청크 없음'] += b != o; continue
        if b == o and (n is None or n == o): continue
        (vb, eb), (vo, eo) = chunk(b), chunk(o); v = vo.copy(); eb, e = dict(eb), dict(eo)
        if n is not None and n != o:
            vn, en = chunk(n); d = np.nonzero(vn != vo)
            for y, z, x in zip(*d):
                ka, kb = io.REG.keys[vo[y, z, x]], io.REG.keys[vn[y, z, x]]
                if hand(ka, kb):
                    q = (cx*16+int(x), int(y)-64, cz*16+int(z)); v[y, z, x] = vn[y, z, x]; e.pop(q, None); hands.append((*q, ka, kb))
                    if q in en: e[q] = en[q]
        d = vb != v; idx = np.flatnonzero(d)
        for y, z, x in np.argwhere(d & np.isin(v, [g for g in np.unique(v[d]) if nm(io.REG.keys[g]).endswith('_banner')])):      # 깃발은 블록 엔티티가 있어야 보이는데 우리 세계에 빠진 것이 있어 채운다
            q = (cx*16+int(x), int(y)-64, cz*16+int(z))
            if q not in e: e[q] = {'components': (10, {}), 'keepPacked': (1, b'\0'), **{k: (3, w.to_bytes(4, 'big', signed=True)) for k, w in zip('xyz', q)}, 'id': (8, 'minecraft:banner')}; r['채운 깃발'] += 1
        for q in set(eb) | set(e):
            if eb.get(q) != e.get(q): assert d[q[1]+64, q[2] & 15, q[0] & 15], ('블록은 같은데 속 내용만 다름', q)
        if not len(idx): continue
        A, C = vb.reshape(-1)[idx], v.reshape(-1)[idx]; u = np.unique(np.stack([A, C], 1), axis=0)
        if (cx, cz) not in mine and all(natural(io.REG.keys[p], io.REG.keys[q]) for p, q in u): r['뺀 청크'] += 1; r['뺀 칸'] += len(idx); continue
        cut = np.flatnonzero((np.diff(idx) != 1) | (np.diff(A) != 0) | (np.diff(C) != 0))+1; s = np.append(0, cut); t = np.append(cut, len(idx)); runs = []; last = 0
        for p, q in zip(s.tolist(), t.tolist()): runs += [int(idx[p])-last, q-p, P(A[p]), P(C[p])]; last = int(idx[p])+q-p
        chunks[f'{cx},{cz}'] = runs; r['칸'] += len(idx); r['청크'] += 1
        for q in sorted(e):
            if d[q[1]+64, q[2] & 15, q[0] & 15]: bes.append([*q, base64.b64encode(io.serialize('', e[q])).decode()])
    if chunks:
        names = [io.REG.keys[g] for g in pal]
        d = dict(region=rn, palette=names, chunks=chunks, block_entities=bes); r['블록 엔티티'] = len(bes); r['리전'] = 1
        with lzma.open(Path(out)/'blocks'/f'{rn}.json.xz', 'wt', encoding='utf8', preset=9) as f: json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
    return dict(r), hands

def authored(dirs):
    """작업 목록(x,y,z,전,후 또는 npz의 c)에 나온 청크"""
    S = set(); n = 0
    for d in dirs:
        for f in glob.glob(d+'/**/*.json', recursive=True):
            try: L = json.load(open(f, encoding='utf8'))
            except Exception: continue
            if isinstance(L, list) and L and isinstance(L[0], dict) and {'x', 'z', '후'} <= set(L[0]): S |= {(int(q['x']) >> 4, int(q['z']) >> 4) for q in L if q.get('전') != q.get('후')}; n += 1
        for f in glob.glob(d+'/**/*.npz', recursive=True):
            try: z = np.load(f); c = z['c']
            except Exception: continue
            if c.ndim == 2 and c.shape[1] == 3: S |= set(map(tuple, np.unique(c[:, [0, 2]] >> 4, axis=0).tolist())); n += 1
    print('작업 목록 파일', n, '청크', len(S)); return S

if __name__ == '__main__':
    B, O, N, out, *dirs = sys.argv[1:]; N = '' if N == '-' else N; (Path(out)/'blocks').mkdir(parents=True, exist_ok=True)
    for f in (Path(out)/'blocks').glob('*.xz'): f.unlink()
    mine = authored(dirs); T = collections.Counter(); H = []; fs = sorted({p.name for w in (B, O) for p in (Path(w)/SUB).glob('r.*.mca')}, key=lambda f: -(Path(O)/SUB/f).stat().st_size if (Path(O)/SUB/f).exists() else 0)
    with ProcessPoolExecutor(10) as ex:
        for r, h in ex.map(work, [(f, B, O, N, out, mine) for f in fs]): T.update(r); H += h
    print(dict(T)); print('배포 뒤 손으로 고친 칸', len(H)); [print(' ', *q) for q in sorted(H)]
