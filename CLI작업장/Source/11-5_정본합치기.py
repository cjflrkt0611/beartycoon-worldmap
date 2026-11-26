"""11-5 바람 고원 변경(작업장 전→후 차이)만 정본 리전 위에 얹어 새 리전을 스크래치에 만든다.
정본·작업장은 읽기만. 사용: merge115.py <출력폴더>
규칙: d = 후≠전 칸 → 후 값. 그 밖은 정본 값.
  d 칸에 새로 생긴 흙길 → 잔디(09-2 정리: 정본엔 흙길 없음), 새 짧은/큰 풀 → 공기.
  합친 뒤 눈 층·풀·꽃이 공기/물 위에 떠 있으면 공기로(정본에만 있던 덮개가 낮아진 땅 위에 뜨는 것).
  유체 틱은 정본 것 중 d 칸 것 빼고 + 후의 d 칸 것. 블록 엔티티도 같은 방식. 바이옴은 후≠전 섹션만 후 값.
  높이 지도 WORLD_SURFACE 다시, 나머지 높이 지도·빛은 지워 게임이 다시 계산."""
import sys, os, json, collections, hashlib
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(ROOT / 'Source'))
import b31_io as io

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
D = 'dimensions/minecraft/overworld/region'
P_DIR = Path(os.environ['APPDATA']) / '.minecraft/saves/BearTycoon_W07_건축배치' / D
B_DIR = ROOT / '백업/11-5'
N_DIR = ROOT / '월드/BearTycoon_W07_6000' / D
REGS = ['r.9.2', 'r.9.3', 'r.9.4', 'r.10.2', 'r.10.3']
R = io.REG
G = lambda n: R.get(n)
GRASS = R.get('grass_block', snowy='false')

def base(i): return io.REG.keys[i].split('[')[0][10:]

PLANT = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy',
         'azure_bluet', 'allium', 'lily_of_the_valley', 'sweet_berry_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass',
         'bush', 'firefly_bush', 'wildflowers', 'leaf_litter', 'pink_petals'}
AIRS = {'air', 'cave_air', 'void_air', 'water'}

def ppos(e): return io.gint(e, 'y') + 64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16

st = collections.Counter(); newkinds = collections.Counter(); fixed = collections.Counter()
report = {}
for r in REGS:
    rp = (P_DIR / f'{r}.mca').read_bytes(); rb = (B_DIR / f'{r}.mca').read_bytes(); rn = (N_DIR / f'{r}.mca').read_bytes()
    patches = {}
    for i in range(1024):
        pb, pn = io.payload(rb, i), io.payload(rn, i)
        if pb is None or pn is None: continue
        if pb == pn: continue
        _, rootB = io.parse(pb); nameN, rootN = io.parse(pn)
        B = io.chunk_volume(rootB); N = io.chunk_volume(rootN)
        d = N != B
        bioB, bioN = io.chunk_biomes(rootB), io.chunk_biomes(rootN)
        bdiff = not np.array_equal(bioB, bioN)
        if not d.any() and not bdiff: continue
        pp = io.payload(rp, i)
        if pp is None: st['정본 청크 없음'] += 1; continue
        name, root = io.parse(pp)
        P = io.chunk_volume(root)
        new = P.copy(); new[d] = N[d]
        for k, v in collections.Counter(base(x) for x in np.unique(N[d], return_counts=False)).items(): pass
        u, c = np.unique(N[d], return_counts=True)
        for a, b in zip(u, c): newkinds[base(a)] += int(b)
        # 새 흙길 → 잔디, 새 풀 → 공기
        names = np.array([base(k) for k in range(len(R.keys))])
        nm = names[new]
        m = d & (nm == 'dirt_path'); new[m] = GRASS; fixed['흙길→잔디'] += int(m.sum())
        m = d & np.isin(nm, ['short_grass', 'tall_grass']); new[m] = io.AIR; fixed['풀→공기'] += int(m.sum())
        # 뜬 덮개(눈 층·풀·꽃): 아래 칸이 공기/물
        for _ in range(3):
            nm = np.array([base(k) for k in range(len(R.keys))])[new]
            below = np.zeros_like(d); below[1:] = np.isin(nm[:-1], list(AIRS))
            m = np.isin(nm, list(PLANT)) & below
            if not m.any(): break
            fixed['뜬 덮개→공기'] += int(m.sum()); new[m] = io.AIR
        ch = new != P
        if not ch.any() and not bdiff: continue
        st['청크'] += 1; st['바뀐 칸'] += int(ch.sum())
        # 틱·블록 엔티티
        for tag in ('fluid_ticks', 'block_ticks', 'block_entities'):
            keep = []
            if tag in root:
                et, arr = root[tag][1]; keep = [e for e in arr if not ch[ppos(e)]]
            add = []
            if tag in rootN:
                etn, arrn = rootN[tag][1]; add = [e for e in arrn if d[ppos(e)] and new[ppos(e)] == N[ppos(e)]]
            st[tag + ' 뺌'] += (len(root[tag][1][1]) if tag in root else 0) - len(keep); st[tag + ' 더함'] += len(add)
            if tag in root or add: root[tag] = (9, (10, keep + add))
        if bdiff:
            io.store_biomes(root, bioN, io.chunk_biomes(root)); st['바이옴 바뀐 청크'] += 1
        io.store_volume(root, new, P)
        air = np.isin(np.array([base(k) for k in range(len(R.keys))]), ['air', 'cave_air', 'void_air'])
        na = ~air[new]; t_ = 384 - np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        for s in root['sections'][1][1]:
            for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
        root['isLightOn'] = (1, b'\x00')
        patches[i] = io.serialize(name, root)
    io.write_region(OUT / f'{r}.mca', rp, patches)
    report[r] = dict(청크=len(patches), 해시=hashlib.sha256((OUT / f'{r}.mca').read_bytes()).hexdigest())
    print(r, report[r], flush=True)
print('통계', dict(st)); print('고친 것', dict(fixed))
print('후 값 종류 상위', newkinds.most_common(25))
(OUT / '_합치기기록.json').write_text(json.dumps(dict(리전=report, 통계=st, 고친것=fixed, 후값=newkinds.most_common(40)), ensure_ascii=False, indent=1), encoding='utf8')
