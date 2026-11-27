"""3-가. 정본 백업 전체에서 인공 블록이 있는 청크를 훑음(읽기만). 결과 3_인공청크.json: {리전: [[cx, cz, 칸 수, ymin, ymax, {블록: 수}]]}"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from multiprocessing import Pool
from collections import Counter
KEY = ('planks', 'bricks', '_stairs', '_slab', '_fence', '_wall', 'lantern', 'campfire', 'cobblestone', '_door', 'trapdoor', 'chiseled', 'polished_', 'smooth_stone', 'barrel', 'hay_block', '_wool', 'banner', 'bell', 'anvil', 'chain', 'ladder', 'torch', 'glass', 'stripped_', 'cut_', 'copper', 'bookshelf', 'chest', 'crafting', 'furnace', 'carpet', 'iron_bars', 'candle', 'flower_pot', 'scaffolding', 'loom', 'composter', 'cauldron', 'lectern', 'grindstone', 'smoker', 'brewing', 'bed', 'sign', 'pillar', 'tiles', 'concrete', 'deepslate_tile', 'end_rod', 'sea_lantern', 'glowstone', 'shroomlight', 'target', 'beehive', 'decorated_pot', 'armor_stand', 'head', 'skull', 'rail', 'lodestone', 'respawn', 'mud_brick', 'packed_mud', 'quartz', 'purpur', 'prismarine', 'terracotta_glazed', 'fence_gate', 'lightning_rod')
SKIPN = ('mossy_cobblestone_NO',)
def work(f):
    raw = Path(f).read_bytes(); out = []; rx, rz = map(int, Path(f).stem.split('.')[1:3])
    for i in range(1024):
        p = io.payload(raw, i)
        if p is None: continue
        _, root = io.parse(p)
        if 'sections' not in root: continue
        c = Counter(); ymin, ymax = 999, -999
        for s in root['sections'][1][1]:
            if 'block_states' not in s: continue
            bs = s['block_states'][1]; pal = [e['Name'][1][10:] for e in bs['palette'][1][1]]
            hit = [j for j, n in enumerate(pal) if any(k in n for k in KEY)]
            if not hit: continue
            y0 = struct.unpack('>b', s['Y'][1])[0] * 16
            if 'data' not in bs: c[pal[0]] += 4096; ymin = min(ymin, y0); ymax = max(ymax, y0 + 15); continue
            n = len(pal); bits = max(4, (n - 1).bit_length()); per = 64 // bits
            w = np.frombuffer(bs['data'][1], '>u8'); v = ((w[:, None] >> (np.arange(per, dtype=np.uint64) * np.uint64(bits))[None]) & np.uint64((1 << bits) - 1)).ravel()[:4096].astype(np.int32)
            cnt = np.bincount(v, minlength=n); v3 = v.reshape(16, 16, 16)
            for j in hit:
                if cnt[j]:
                    c[pal[j]] += int(cnt[j]); ys = np.nonzero((v3 == j).any((1, 2)))[0]; ymin = min(ymin, y0 + int(ys[0])); ymax = max(ymax, y0 + int(ys[-1]))
        if c: out.append([rx * 32 + i % 32, rz * 32 + i // 32, sum(c.values()), ymin, ymax, dict(c)])
    return Path(f).stem, out
if __name__ == '__main__':
    fs = sorted(str(f) for f in (BK / RG).glob('r.*.mca')); res = {}
    with Pool(6) as pool:
        for k, (st, out) in enumerate(pool.imap_unordered(work, fs)):
            res[st] = out
            if k % 20 == 0: print(k, len(fs), st, len(out), flush=True)
    json.dump(res, open(E / '3_인공청크.json', 'w', encoding='utf8'), ensure_ascii=False)
    print('끝', sum(len(v) for v in res.values()), '청크')
