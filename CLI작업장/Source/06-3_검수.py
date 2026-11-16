"""06-3 검수(읽기만). 전 = 백업/06-3(Editing/06-3_전판독.npz), 후 = 작업장 월드(06-3_후판독.npz). → QA/06-3_검수.json
1 리전·해시(바뀐 리전 = 목록, 저장 해시, 백업 밖·r.9.3 안 바뀜) / 2 3D 차이(인공 블록, 바뀐 열 밖 변경) / 3 물(흐르는 물, 물 아래 빈칸, 물 옆 빈칸)
4 뜬 통나무·뜬 땅 / 5 높이(설계=저장, 바뀐 열 밖 높이 변경, 최고 높이) / 6 잠금(구조물·길·고원·아치·화석·사막 외벽·03-1 이름 밖·NW 연결·능선)
실행: python -I Source/06-3_검수.py"""
import sys, json, time, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-3'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
X0, Z0 = 3072, 0
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
def job(rn):
    from b31_io import REG, payload, parse, chunk_volume
    ra = (BK/rn).read_bytes(); rb = (REGION/rn).read_bytes()
    o = dict(chg=np.zeros((512, 512), bool), art=np.zeros((512, 512), bool), terr=np.zeros((512, 512), bool), ice=np.zeros((512, 512), bool), bone=np.zeros((512, 512), bool),
             flow=np.zeros((512, 512), np.int16), flow0=np.zeros((512, 512), np.int16), wair=np.zeros((512, 512), np.int16), wspread=np.zeros((512, 512), np.int16),
             flog=np.zeros((512, 512), np.int16), fterr=np.zeros((512, 512), np.int16))
    cnt = dict(청크=0, 칸=0, 인공=0, 나무=0, 땅=0, 물=0, 풀=0, 얼음조각=0, 뼈=0)
    T = {}
    def tb():
        n = len(REG.names)
        if T.get('n') == n: return T
        nm = REG.names; ks = REG.keys
        T['air'] = np.array([a.endswith('air') for a in nm]); T['wat'] = np.array([a == 'water' for a in nm])
        T['flow'] = np.array([a == 'water' and 'level=0' not in k and 'level' in k for a, k in zip(nm, ks)])
        T['log'] = np.array([a.endswith('_log') or a.endswith('_wood') for a in nm]); T['leaf'] = np.array(['leaves' in a for a in nm])
        T['art'] = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
        T['ice'] = np.array([a in ('packed_ice', 'blue_ice') for a in nm]); T['bone'] = np.array([a == 'bone_block' for a in nm])
        T['plant'] = np.array([a in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'snow') or 'flower' in a or 'tulip' in a
                               or a in ('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'lily_of_the_valley', 'leaf_litter', 'bush', 'firefly_bush', 'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'pink_petals', 'sweet_berry_bush', 'sugar_cane', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'peony', 'rose_bush', 'lilac', 'sunflower', 'cactus', 'cactus_flower') for a in nm])
        T['terr'] = ~(T['air'] | T['wat'] | T['log'] | T['leaf'] | T['art'] | T['plant']) & ~np.array([a in ('lava', 'bubble_column') or 'mushroom_block' in a or a == 'mushroom_stem' for a in nm])
        T['wlog'] = np.array(['waterlogged=true' in k for k in ks])
        T['n'] = n
        return T
    for i in range(1024):
        pa = payload(ra, i); pb = payload(rb, i)
        if pa is None or pb is None or pa == pb: continue
        va = chunk_volume(parse(pa)[1]); vb = chunk_volume(parse(pb)[1])
        t = tb()
        cx, cz = (i % 32)*16, (i//32)*16
        sl = (slice(cz, cz+16), slice(cx, cx+16))
        d = va != vb
        if not d.any(): continue
        cnt['청크'] += 1; cnt['칸'] += int(d.sum())
        o['chg'][sl] |= d.any(0)
        da = d & (t['art'][va] | t['art'][vb]); o['art'][sl] |= da.any(0); cnt['인공'] += int(da.sum())
        di = d & t['ice'][va]; o['ice'][sl] |= di.any(0); cnt['얼음조각'] += int(di.sum())
        db = d & (t['bone'][va] | t['bone'][vb]); o['bone'][sl] |= db.any(0); cnt['뼈'] += int(db.sum())
        dt = d & (t['log'][va] | t['log'][vb] | t['leaf'][va] | t['leaf'][vb]); cnt['나무'] += int(dt.sum())
        dg = d & (t['terr'][va] | t['terr'][vb]); o['terr'][sl] |= dg.any(0); cnt['땅'] += int(dg.sum())
        cnt['물'] += int((d & (t['wat'][va] | t['wat'][vb])).sum()); cnt['풀'] += int((d & (t['plant'][va] | t['plant'][vb])).sum())
        W_ = t['wat'][vb] | (t['wlog'][vb] & ~t['log'][vb]); A_ = t['air'][vb]
        near = nd.binary_dilation(d, iterations=1)
        o['flow'][sl] += (t['flow'][vb] & near).sum(0).astype(np.int16)
        o['flow0'][sl] += (t['flow'][va] & near).sum(0).astype(np.int16)
        wa = W_[1:] & A_[:-1] & near[1:]; o['wair'][sl] += wa.sum(0).astype(np.int16)
        sp = np.zeros_like(W_)
        sp[:, :, 1:] |= W_[:, :, 1:] & A_[:, :, :-1]; sp[:, :, :-1] |= W_[:, :, :-1] & A_[:, :, 1:]
        sp[:, 1:, :] |= W_[:, 1:, :] & A_[:, :-1, :]; sp[:, :-1, :] |= W_[:, :-1, :] & A_[:, 1:, :]
        o['wspread'][sl] += (sp & near).sum(0).astype(np.int16)
        L_ = t['log'][vb]; La = t['log'][va]; Aa_ = t['air'][va]
        fb = L_[1:-1] & A_[:-2] & L_[2:] & near[1:-1]; fa = La[1:-1] & Aa_[:-2] & La[2:] & near[1:-1]
        o['flog'][sl] += np.clip(fb.sum(0).astype(np.int16)-fa.sum(0).astype(np.int16), 0, None)
        Tg = t['terr'][vb]; Tga = t['terr'][va]
        ft = Tg[1:-1] & A_[:-2] & A_[2:] & d[1:-1]
        ft0 = Tga[1:-1] & Aa_[:-2] & Aa_[2:] & d[1:-1]
        o['fterr'][sl] += np.clip(ft.sum(0).astype(np.int16)-ft0.sum(0).astype(np.int16), 0, None)
    return rn, o, cnt

def main():
    BJ = json.loads((QA/'06-3_백업.json').read_text(encoding='utf8'))['리전']
    out = {}
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    lst = (OUTD/'06-3_변경리전.txt').read_text(encoding='utf8').split()
    saved = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'06-3_저장해시.txt').read_text(encoding='utf8').splitlines() if l}
    REF = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines() if l.startswith('region/')}
    # 백업 밖 리전이 이번 단계에서 바뀌지 않았는지(앞 단계 저장해시 또는 기준 목록과 같음)
    prev = {}
    for f in sorted(QA.glob('*_저장해시.txt'), key=lambda p: p.stat().st_mtime):
        if f.name.startswith('06-3'): continue
        for l in f.read_text(encoding='utf8').splitlines():
            p_ = l.split('\t')
            if len(p_) >= 3 and p_[0].endswith('.mca'): prev[Path(p_[0]).name] = p_[2]
    others = []
    for p in sorted(REGION.glob('*.mca')):
        if p.name in BJ: continue
        hs = hashlib.sha256(p.read_bytes()).hexdigest()
        if hs != prev.get(p.name, REF.get(p.name)) and hs != REF.get(p.name): others.append(p.name)
    out['리전'] = dict(바뀐리전수=len(ch), 목록과같음=sorted(ch) == sorted(lst), 저장해시와같음=all(hashlib.sha256((REGION/rn).read_bytes()).hexdigest() == saved[rn] for rn in saved),
                     바뀐리전=ch, 안바뀐리전=[rn for rn in sorted(BJ) if rn not in ch], 백업밖_바뀐리전=others,
                     r93_해시=hashlib.sha256((REGION/'r.9.3.mca').read_bytes()).hexdigest(), r93_기준과같음=hashlib.sha256((REGION/'r.9.3.mca').read_bytes()).hexdigest() in (REF.get('r.9.3.mca'), prev.get('r.9.3.mca')))
    log('리전', out['리전'])
    H, W = 4608, 3072
    M = {k: np.zeros((H, W), bool) for k in ('chg', 'art', 'terr', 'ice', 'bone')}
    C = {k: np.zeros((H, W), np.int16) for k in ('flow', 'flow0', 'wair', 'wspread', 'flog', 'fterr')}
    tot = {}
    with Pool(8) as p:
        for rn, o, cnt in p.imap_unordered(job, sorted(BJ)):
            rx, rz = map(int, rn[2:-4].split('.'))
            sl = (slice(rz*512-Z0, rz*512+512-Z0), slice(rx*512-X0, rx*512+512-X0))
            for k in M: M[k][sl] = o[k]
            for k in C: C[k][sl] = o[k]
            for k, v in cnt.items(): tot[k] = tot.get(k, 0)+v
    log('3D', tot)
    D = np.load(ED/'06-3_설계.npz'); MOD = np.load(ED/'06-3_적용MOD.npy'); NG = D['NG'].astype(np.int32); ITEM = D['ITEM']
    F = np.load(ED/'06-3_고정잠금.npz'); L = np.load(ED/'06-3_잠금.npz')
    Ab = np.load(ED/'06-3_전판독.npz'); Aa = np.load(ED/'06-3_후판독.npz')
    NMb = json.loads((ED/'06-3_전이름.json').read_text(encoding='utf8')); NMa = json.loads((ED/'06-3_후이름.json').read_text(encoding='utf8'))
    gb = Ab['g'].astype(np.int32); ga = Aa['g'].astype(np.int32)
    gnb = np.array(NMb['블록'])[Ab['gid']]; gna = np.array(NMa['블록'])[Aa['gid']]
    MOD1 = nd.binary_dilation(MOD, iterations=1)
    AP = json.loads((QA/'06-3_적용_기록.json').read_text(encoding='utf8'))
    TB = np.zeros((H, W), bool)
    for d_ in AP['나무']['옮김']+AP['나무']['걷음']:
        x, _, z = d_['자리']; TB[max(0, z-Z0-26):z-Z0+27, max(0, x-X0-26):x-X0+27] = True
    outside = M['chg'] & ~MOD1
    out['3D'] = dict(합계=tot, 바뀐열밖_변경열=int(outside.sum()), 바뀐열밖_나무아닌변경열=int((outside & (M['terr'] | M['art'])).sum()),
                     바뀐열밖_변경열_나무상자밖=int((outside & ~TB).sum()), 인공블록변경열=int(M['art'].sum()), 얼음조각변경열=int(M['ice'].sum()), 뼈변경열=int(M['bone'].sum()))
    for nm, m in (('밖_땅변경_자리예', outside & (M['terr'] | M['art'])), ('인공블록변경_자리예', M['art']), ('얼음변경_자리예', M['ice']), ('뼈변경_자리예', M['bone'])):
        if m.any():
            zz, xx = np.nonzero(m); out['3D'][nm] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:20]]
    log('3D 밖', out['3D'])
    out['물'] = dict(흐르는물_후=int(C['flow'].sum()), 흐르는물_전_같은자리=int(C['flow0'].sum()), 물아래빈칸=int(C['wair'].sum()), 물옆빈칸=int(C['wspread'].sum()))
    for k in ('flow', 'wair', 'wspread'):
        if C[k].any():
            zz, xx = np.nonzero(C[k]); out['물'][k+'_자리예'] = [[int(x+X0), int(z+Z0), int(C[k][z, x])] for x, z in list(zip(xx, zz))[:12]]
    out['뜬것'] = dict(뜬통나무칸=int(C['flog'].sum()), 새로뜬땅칸=int(C['fterr'].sum()))
    for k, nm in (('flog', '뜬통나무'), ('fterr', '뜬땅')):
        if C[k].any():
            zz, xx = np.nonzero(C[k]); out['뜬것'][nm+'_자리예'] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:12]]
    log('물·뜬것', out['물'], out['뜬것'])
    out['높이'] = dict(설계와같음_비율=round(float((ga[MOD] == NG[MOD]).mean()), 4), 설계와다름_열=int((ga[MOD] != NG[MOD]).sum()),
                     바뀐열밖_높이변경=int(((ga != gb) & ~MOD).sum()), 바뀐열밖_높이변경_나무상자밖=int(((ga != gb) & ~MOD & ~TB).sum()),
                     최고높이_바뀐열=int(ga[MOD].max()))
    k_ = np.unravel_index(np.argmax(np.where(MOD, ga, -999)), ga.shape); out['높이']['최고높이_자리'] = [int(k_[1]+X0), int(k_[0]+Z0)]
    if out['높이']['설계와다름_열']:
        zz, xx = np.nonzero(MOD & (ga != NG)); dd = (ga-NG)[zz, xx]
        out['높이']['다름_분포'] = {str(int(k)): int(v) for k, v in zip(*np.unique(np.clip(dd, -5, 5), return_counts=True))}
        out['높이']['다름_항목'] = {str(int(k)): int(v) for k, v in zip(*np.unique(ITEM[zz, xx], return_counts=True))}
    log('높이', out['높이'])
    # 잠금
    chg2 = (ga != gb) | (gna != gnb)
    ROAD = F['ROAD']
    XX, ZZ = np.meshgrid(np.arange(X0, X0+W), np.arange(Z0, Z0+H))
    NWC = (XX >= 4690) & (XX < 4820) & (ZZ >= 1230) & (ZZ < 1370)
    named = ((XX >= 3300) & (XX < 5000) & (ZZ < 420)) | ((XX >= 4640) & (XX < 5160) & (ZZ >= 290) & (ZZ < 1240)) | ((XX >= 4960) & (XX < 5440) & (ZZ >= 910) & (ZZ < 1260))
    lockc = {'길 노면(dirt_path·사암 길)': ROAD, '구조물(인공 블록)+6': F['ART6'], '툰드라 구조물(성채·얼음 조각·돌벽돌 다리)+6': F['STRUCT'], '바람 고원 6몸체+24': F['PLAT'],
             '처마 덩어리(아치·동굴 입구)+8·아치 구멍': F['OHK'] & (ITEM != 5) | (F['OHK'] & (L['gapTop'] > -64) & ((gb-L['gapTop']) <= 80)),
             '화석(뼈)+6': nd.binary_dilation(L['bone'], iterations=6), '사막 외벽·피라미드(Y86↑)+4(T9 이음매 빼고)': F['DES'] & (ITEM != 5),
             '03-1 범위(이름 짚은 T2c·T6 상자 밖)': F['SNOW31'] & ~named, '산맥 끝 패드→NW 고원 연결': NWC, '백업 밖 리전·r.9.3+8·월드 밖': F['NOBK'],
             '내륙 물+6': nd.binary_dilation(F['INLAND'], iterations=6)}
    out['잠금'] = {k: {'높이·윗면변경열': int((chg2 & m).sum()), '3D변경열': int((M['chg'] & m).sum()), '3D땅·인공변경열': int(((M['terr'] | M['art']) & m).sum())} for k, m in lockc.items()}
    for k, m in lockc.items():
        mm = chg2 & m
        if mm.any():
            zz, xx = np.nonzero(mm); out['잠금'][k]['자리예'] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:8]]
    # 능선(설계 때 잠근 최고점 ±12) 높이 변경
    DJ = json.loads((QA/'06-3_설계.json').read_text(encoding='utf8'))
    out['잠금']['산맥능선(설계 표본점)'] = [dict(자리=[x, z], 전=int(gb[z-Z0, x-X0]), 후=int(ga[z-Z0, x-X0])) for x, z, _ in DJ['항목']['T6산맥']['능선']]
    log('잠금', out['잠금'])
    out['바이옴'] = dict(바뀐열_바이옴바뀜=int(((Ab['bio'] != Aa['bio']) & MOD).sum()) if NMb['바이옴'] == NMa['바이옴'] else '이름표 다름')
    (QA/'06-3_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
    log('끝')
if __name__ == '__main__':
    main()
