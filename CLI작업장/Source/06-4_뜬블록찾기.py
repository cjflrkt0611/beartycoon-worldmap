"""06-4 뜬 블록 찾기(읽기만): 지금 작업장 월드에서 사방(6면)이 공기인 땅 블록을 찾고, 각 단계 백업과 비교해 '그 단계 전에는 없던 것'을 가린다.
대상 리전 = 03-3E·06-1·06-3 변경리전 합 + 동굴① 리전(r.8.3).
단계 백업에서 같은 자리 블록이 다르면 '그 단계가 만든 것'. 가장 이른 단계 백업에도 같은 블록이 있으면 원래부터 있던 것(손대지 않음).
출력: QA/06-4_뜬블록.json
실행: python -I Source/06-4_뜬블록찾기.py [모두]"""
import sys, json, time
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
OUTD = WS/'산출물'; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
STAGES = ['03-3E', '06-1', '06-3']          # 시간 순
MODE = '모두' if '모두' in sys.argv else '땅'   # 모두: 잎·통나무·인공 블록도 고체로 셈

def terr_table(REG):
    nm = REG.names
    bad_kw = ('leaves', '_log', '_wood', '_stem', 'planks', 'stairs', '_slab', 'fence', 'door', 'torch', 'lantern', 'rail', 'glass', 'sign', 'carpet', 'vine',
              'flower', 'grass', 'fern', 'bush', 'sapling', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'lily', 'rose', 'peony', 'lilac',
              'sunflower', 'kelp', 'seagrass', 'cane', 'berry', 'mushroom', 'petals', 'dripleaf', 'azalea', 'eyeblossom', 'litter', 'roots', 'lichen', 'coral',
              'snow', 'cobweb', 'chain', 'bars', 'button', 'plate', 'ladder', 'bed', 'banner', 'head', 'skull', 'campfire', 'fire', 'light', 'candle', 'pointed_dripstone',
              'hay', 'wool', 'brick', 'chest', 'barrel', 'scaffold', 'bell', 'pot', 'trapdoor', 'lever', 'web', 'cactus', 'bamboo', 'propagule', 'spore')
    keep = ('grass_block', 'snow_block', 'powder_snow', 'mud_bricks')
    return np.array([(a in keep) or not (a.endswith('air') or a in ('water', 'lava', 'bubble_column') or any(k in a for k in bad_kw)) for a in nm])

def scan(rn):
    from b31_io import REG, AIR, payload, parse, chunk_volume
    raw = (REGION/rn).read_bytes()
    rx, rz = map(int, rn.split('.')[1:3])
    vols = {}
    for i in range(1024):
        pl = payload(raw, i)
        if pl is None: continue
        _, root = parse(pl)
        vols[(rx*32+i % 32, rz*32+i//32)] = chunk_volume(root).astype(np.int32)
    nm = REG.names
    DECO = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'bush', 'leaf_litter', 'firefly_bush', 'glow_lichen', 'vine')
    isair = np.array([a.endswith('air') or a in DECO or any(k in a for k in ('flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'petals', 'eyeblossom', 'sapling', 'mushroom') ) and not a.endswith('_block') and a != 'mushroom_stem' for a in nm])
    terr = terr_table(REG) if MODE == '땅' else ~isair & ~np.array([a in ('water', 'lava', 'bubble_column') for a in nm])
    cands = []
    for (cx, cz), v in vols.items():
        A = isair[v]; Tm = terr[v]
        P = np.ones((386, 18, 18), bool); P[1:-1, 1:-1, 1:-1] = A
        for (dx, dz, sl_src, sl_dst) in ((-1, 0, (slice(None), slice(None), slice(15, 16)), (slice(1, -1), slice(1, -1), slice(0, 1))),
                                         (1, 0, (slice(None), slice(None), slice(0, 1)), (slice(1, -1), slice(1, -1), slice(17, 18))),
                                         (0, -1, (slice(None), slice(15, 16), slice(None)), (slice(1, -1), slice(0, 1), slice(1, -1))),
                                         (0, 1, (slice(None), slice(0, 1), slice(None)), (slice(1, -1), slice(17, 18), slice(1, -1)))):
            nv = vols.get((cx+dx, cz+dz))
            if nv is not None: P[sl_dst] = isair[nv][sl_src]
        iso = Tm & P[:-2, 1:-1, 1:-1] & P[2:, 1:-1, 1:-1] & P[1:-1, :-2, 1:-1] & P[1:-1, 2:, 1:-1] & P[1:-1, 1:-1, :-2] & P[1:-1, 1:-1, 2:]
        iso[0] = False; iso[-1] = False
        for y, z, x in zip(*np.nonzero(iso)):
            cands.append((int(cx*16+x), int(y)-64, int(cz*16+z), REG.keys[int(v[y, z, x])]))
    # 리전 경계 청크 이웃(다른 리전)은 공기로 보지 않고 그대로 후보 → 아래에서 확인
    out = []
    for (x, y, z, k) in cands:
        rec = dict(자리=[x, y, z], 블록=k)
        for st in STAGES:
            bk = WS/f'백업/{st}/{rn}'
            if not bk.exists(): continue
            braw = bk.read_bytes()
            pl = payload(braw, 32*((z//16) % 32)+(x//16) % 32)
            if pl is None: rec[st] = None; continue
            _, root = parse(pl)
            bv = chunk_volume(root)
            rec[st] = REG.keys[int(bv[y+64, z % 16, x % 16])]
        out.append(rec)
    return rn, out

def main():
    regs = set()
    for st in STAGES:
        regs |= set((OUTD/f'{st}_변경리전.txt').read_text(encoding='utf8').split())
    regs.add('r.8.3.mca')
    regs = sorted(r for r in regs if r != 'r.9.3.mca' and (REGION/r).exists())
    t0 = time.time(); res = {}
    with Pool(8) as pool:
        for rn, out in pool.imap_unordered(scan, regs):
            res[rn] = out; print(rn, len(out), f'{time.time()-t0:.0f}s', flush=True)
    new = []; old = 0; olds = []
    for rn in sorted(res):
        for r in res[rn]:
            made = [st for st in STAGES if st in r and r[st] != r['블록']]
            r['리전'] = rn
            if made: r['만든단계'] = made[-1] if False else made[0]; new.append(r)
            else: old += 1; olds.append(r)
    # 만든 단계: 백업에 없던 가장 늦은 단계(그 뒤 단계 백업에는 이미 있음)
    for r in new:
        seq = [st for st in STAGES if st in r]
        last_absent = [st for st in seq if r[st] != r['블록']]
        r['만든단계'] = last_absent[-1]
    by = {}
    for r in new: by.setdefault(r['만든단계'], []).append(r)
    summ = {st: {} for st in by}
    for st, lst in by.items():
        for r in lst: summ[st][r['리전']] = summ[st].get(r['리전'], 0)+1
    (QA/('06-4_뜬블록.json' if MODE == '땅' else '06-4_뜬블록_모두.json')).write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전수=len(regs), 원래부터=old, 새것=new, 원래부터목록=olds, 단계별=summ), ensure_ascii=False, indent=1), encoding='utf8')
    print('원래부터', old, '새것', len(new), json.dumps(summ, ensure_ascii=False))

if __name__ == '__main__':
    main()
