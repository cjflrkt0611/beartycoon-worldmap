"""정본 사본 전체 리전에서 뜬 땅 덩어리(2–200칸, 6면 연결, 아래 땅과 안 이어짐) 찾기 — 읽기만."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
RG = Path(r'C:\Users\처리\AppData\Local\Temp\claude\38cc650df89c5242\a7603fd1-8044-47b4-aaf4-68e87003ad76\scratchpad\정본분석사본\dimensions\minecraft\overworld\region')
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar','bars','block_of','_block' )
KEEP_BLOCK = {'snow_block','moss_block','packed_mud','magma_block','mud','bone_block','dripstone_block','coal_block','pale_moss_block','sculk'}
PLANT_KW=('flower','tulip','grass','fern','bush','vine','kelp','seagrass','coral','lily','sugar_cane','bamboo','mushroom','petals','dripleaf','roots','azalea','lichen','eyeblossom','leaf_litter','cactus','moss_carpet','cobweb','pointed_dripstone','poppy','dandelion','allium','bluet','daisy','cornflower','orchid','peony','lilac','rose','sunflower','sapling','berry','wheat','carrots','potatoes','beetroots','hay','torchflower','pitcher','frogspawn','snow')
def isterr(n):
    if n.endswith('air') or n in ('water','lava','bubble_column','light','fire','soul_fire'): return False
    if n=='snow_block' or n in KEEP_BLOCK: return True
    if 'leaves' in n or n.endswith('_log') or n.endswith('_wood') or n.endswith('_stem') or 'mushroom_block' in n: return False
    if n in ('short_grass','tall_grass','grass') or any(k in n for k in PLANT_KW): return False
    if any(k in n for k in ART_KW): return False
    return True
def job(fn):
    import b31_io as io
    rx, rz = map(int, fn.split('.')[1:3])
    raw = (RG/fn).read_bytes()
    Y0, Y1 = -16, 320
    T = np.zeros((Y1-Y0, 512, 512), bool); ID = {}
    lut = np.zeros(0, bool)
    for i in range(1024):
        pl = io.payload(raw, i)
        if pl is None: continue
        v = io.chunk_volume(io.parse(pl)[1])[Y0+64:Y1+64]
        if len(io.REG.names) > len(lut):
            lut = np.array([isterr(n) for n in io.REG.names])
        cz, cx = divmod(i, 32)
        T[:, cz*16:cz*16+16, cx*16:cx*16+16] = lut[v]
    lab, n = nd.label(T)
    if n == 0: return fn, []
    sz = np.bincount(lab.ravel())
    # 리전 가장자리·맨 아래에 닿는 덩어리는 제외
    edge = set(np.unique(np.r_[lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel(), lab[0].ravel()]))
    out = []
    objs = nd.find_objects(lab)
    for j in range(1, n+1):
        if not (2 <= sz[j] <= 200) or j in edge: continue
        sl = objs[j-1]
        ys, zs, xs = sl
        out.append(dict(칸=int(sz[j]), x=int(rx*512+xs.start), z=int(rz*512+zs.start), y=int(Y0+ys.start), 폭=[xs.stop-xs.start, ys.stop-ys.start, zs.stop-zs.start]))
    return fn, out
if __name__ == '__main__':
    from multiprocessing import Pool
    fns = sorted(p.name for p in RG.glob('r.*.mca'))
    t0 = time.time(); allc = []
    with Pool(5) as pool:
        for fn, out in pool.imap_unordered(job, fns):
            allc += out; print(fn, len(out), round(time.time()-t0), flush=True)
    json.dump(allc, open(Path(os.path.dirname(os.path.abspath(__file__)))/'floating.json', 'w', encoding='utf8'), ensure_ascii=False)
    print('끝', len(allc), round(time.time()-t0))
