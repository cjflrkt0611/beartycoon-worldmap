"""06-4 뜬 블록 찾기 2(읽기만): 단계 백업과 지금 작업장이 다른 청크에서, 땅 블록(풀·잎·통나무·물·눈층·인공 제외)을 6면 이어 묶은 덩어리 중
땅과 이어지지 않은 작은 덩어리(12칸 이하)를 찾고, 그 덩어리에 그 단계 백업과 다른 칸이 있으면 '그 단계 뒤에 생긴 뜬 블록'으로 본다.
덩어리 둘레(위·옆·아래)가 공기·풀·잎·물 무엇이든 땅에 닿지 않으면 뜬 것으로 본다(사방이 공기인 칸 포함).
대상: 03-3E·06-1·06-3 각 백업 리전 전부(뒤 단계가 바꾼 것도 잡힘) × 그 단계 백업. 출력 QA/06-4_뜬블록2.json
실행: python -I Source/06-4_뜬블록찾기2.py [모두] [06-4]  (06-4: 이번 단계 백업 대비 저장 월드 → QA/06-4_후_뜬블록*.json)"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
OUTD = WS/'산출물'; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
STAGES = ['06-4'] if '06-4' in sys.argv else ['03-3E', '06-1', '06-3']
MODE = '모두' if '모두' in sys.argv else '땅'
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
def terr_of(REG):
    nm = REG.names
    air = np.array([a.endswith('air') for a in nm]); wat = np.array([a in ('water', 'bubble_column', 'lava') for a in nm])
    log_ = np.array([a.endswith('_log') or a.endswith('_wood') or a.endswith('_stem') for a in nm]); leaf = np.array(['leaves' in a or a in ('vine',) for a in nm])
    art = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
    plant = np.array([a in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'snow', 'glow_lichen') or 'flower' in a or 'tulip' in a
                      or a in ('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'lily_of_the_valley', 'leaf_litter', 'bush', 'firefly_bush', 'wildflowers',
                               'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'pink_petals', 'sweet_berry_bush', 'sugar_cane', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'peony',
                               'rose_bush', 'lilac', 'sunflower', 'cactus', 'cactus_flower', 'lily_pad', 'cobweb', 'pointed_dripstone', 'hanging_roots', 'closed_eyeblossom', 'open_eyeblossom') for a in nm])
    mush = np.array(['mushroom_block' in a for a in nm])
    if MODE == '모두': return ~(air | wat | plant)
    return ~(air | wat | log_ | leaf | art | plant | mush)

def job(args):
    st, rn = args
    from b31_io import REG, payload, parse, chunk_volume
    cur = (REGION/rn).read_bytes(); bk = (WS/f'백업/{st}/{rn}').read_bytes()
    rx, rz = map(int, rn.split('.')[1:3])
    vols = {}
    def vol(cx, cz):
        k = (cx, cz)
        if k not in vols:
            if cx//32 != rx or cz//32 != rz: vols[k] = None
            else:
                pl = payload(cur, 32*(cz % 32)+cx % 32); vols[k] = None if pl is None else chunk_volume(parse(pl)[1])
        return vols[k]
    out = []
    for i in range(1024):
        pa = payload(cur, i); pb = payload(bk, i)
        if pa is None or pb is None or pa == pb: continue
        cx, cz = rx*32+i % 32, rz*32+i//32
        vb = chunk_volume(parse(pb)[1]); va = vol(cx, cz)
        d = va != vb
        if not d.any(): continue
        box = np.ones((384, 48, 48), bool)   # 없는 이웃 = 땅(뜬 것으로 잡지 않음)
        T = None
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                v = vol(cx+dx, cz+dz)
                if v is None: continue
                T = terr_of(REG)
                box[:, (dz+1)*16:(dz+2)*16, (dx+1)*16:(dx+2)*16] = T[v]
        T = terr_of(REG)
        lab, n = nd.label(box)
        if n == 0: continue
        sz = np.bincount(lab.ravel())
        edge = set(np.unique(np.r_[lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel(), lab[0].ravel()]))
        small = [j for j in range(1, n+1) if sz[j] <= 12 and j not in edge]
        if not small: continue
        cen = lab[:, 16:32, 16:32]
        dpad = d
        for j in small:
            m = cen == j
            if not m.any(): continue
            whole = lab == j
            # 덩어리의 가장 낮은 칸이 가운데 청크에 있을 때만 센다(중복 방지)
            ys, zs, xs = np.nonzero(whole)
            k0 = int(np.lexsort((xs, zs, ys))[0])
            if not (16 <= zs[k0] < 32 and 16 <= xs[k0] < 32): continue
            if not (m & dpad).any(): continue
            cells = [[int(cx*16+x-16), int(y)-64, int(cz*16+z-16), REG.keys[int(va[y, z-16, x-16])] if 16 <= z < 32 and 16 <= x < 32 else '?'] for y, z, x in zip(ys, zs, xs)]
            out.append(dict(단계=st, 리전=rn, 칸수=int(sz[j]), 칸=cells,
                            백업=[REG.keys[int(vb[c[1]+64, c[2] % 16, c[0] % 16])] if (c[0]//16, c[2]//16) == (cx, cz) else '?' for c in cells]))
    return st, rn, out

def main():
    jobs = []
    for st in STAGES:
        for rn in sorted(q.name for q in (WS/f'백업/{st}').glob('r.*.mca')):
            if (WS/f'백업/{st}/{rn}').exists() and rn != 'r.9.3.mca': jobs.append((st, rn))
    t0 = time.time(); res = []
    with Pool(8) as pool:
        for st, rn, out in pool.imap_unordered(job, jobs):
            res += out
            if out: print(st, rn, len(out), f'{time.time()-t0:.0f}s', flush=True)
    # 같은 자리를 여러 단계가 잡으면 가장 늦은 단계(그 단계 백업에 없던 것)로
    seen = {}
    for r in sorted(res, key=lambda r: STAGES.index(r['단계'])):
        key = tuple(r['칸'][0][:3])
        seen[key] = r
    fin = list(seen.values())
    summ = {}
    for r in fin: summ.setdefault(r['단계'], {}); summ[r['단계']][r['리전']] = summ[r['단계']].get(r['리전'], 0)+r['칸수']
    (QA/(('06-4_뜬블록2' if STAGES != ['06-4'] else '06-4_후_뜬블록')+('.json' if MODE == '땅' else '_모두.json'))).write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 덩어리=fin, 단계별칸=summ), ensure_ascii=False, indent=1), encoding='utf8')
    print('덩어리', len(fin), json.dumps(summ, ensure_ascii=False))
    for r in fin: print(r['단계'], r['리전'], r['칸수'], r['칸'][:3], r['백업'][:3])

if __name__ == '__main__':
    main()
