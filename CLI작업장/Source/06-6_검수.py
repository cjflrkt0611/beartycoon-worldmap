"""06-6 검수(읽기만). 전 = 백업/06-6(06-6_전판독), 후 = 작업장 월드(06-6_후판독). → QA/06-6_검수.json
1 리전·해시 2 3D 차이(인공 블록·얼음·뼈·물, 바뀐 열 밖 변경) 3 물(흐르는 물·물 아래 빈칸·물 옆 빈칸) 4 뜬 것(새로 뜬 땅 덩어리 12칸↓·뜬 통나무)
5 높이(설계=저장, 제한 ±12/±6, 바뀐 열 밖, 최고) 6 잠금 7 03-1(정상·패드·경로 표본점 높이·경사) 8 바람 고원(몸체 높이·꼭대기·동굴 둘레·다리) 9 눈 바닥↔바이옴(바뀐 열)
실행: python -I Source/06-6_검수.py"""
import sys, json, time, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-6'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
X0, Z0 = 2048, 0
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
COLD = {'snowy_plains', 'snowy_taiga', 'snowy_slopes', 'snowy_beach', 'frozen_peaks', 'jagged_peaks', 'grove', 'ice_spikes', 'frozen_river', 'frozen_ocean', 'deep_frozen_ocean'}
def job(rn):
    from b31_io import REG, BIO, payload, parse, chunk_volume, chunk_biomes
    ra = (BK/rn).read_bytes(); rb = (REGION/rn).read_bytes()
    Z = lambda dt=bool: np.zeros((512, 512), dt)
    o = dict(chg=Z(), art=Z(), terr=Z(), ice=Z(), bone=Z(), wat=Z(), flow=Z(np.int16), wair=Z(np.int16), wspread=Z(np.int16), flog=Z(np.int16), float_=Z(np.int16),
             snowwarm=Z(), coldbare=Z())
    cnt = dict(청크=0, 칸=0, 인공=0, 나무=0, 땅=0, 물=0, 얼음=0, 뼈=0, 새뜬덩어리=0, 새뜬칸=0)
    T = {}
    def tb():
        n = len(REG.names)
        if T.get('n') == n: return T
        nm = REG.names; ks = REG.keys
        T['air'] = np.array([a.endswith('air') for a in nm]); T['wat'] = np.array([a in ('water', 'bubble_column') for a in nm])
        T['flow'] = np.array([a == 'water' and 'level=0' not in k and 'level' in k for a, k in zip(nm, ks)])
        T['log'] = np.array([a.endswith('_log') or a.endswith('_wood') for a in nm]); T['leaf'] = np.array(['leaves' in a for a in nm])
        T['art'] = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
        T['ice'] = np.array([a in ('ice', 'packed_ice', 'blue_ice') for a in nm]); T['bone'] = np.array([a == 'bone_block' for a in nm])
        T['plant'] = np.array([a in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'snow', 'vine', 'glow_lichen') or 'flower' in a or 'tulip' in a or 'bush' in a
                               or a in ('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'lily_of_the_valley', 'leaf_litter', 'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'pink_petals', 'sugar_cane', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'peony', 'rose_bush', 'lilac', 'sunflower', 'cave_vines', 'cave_vines_plant', 'hanging_roots') for a in nm])
        T['terr'] = ~(T['air'] | T['wat'] | T['log'] | T['leaf'] | T['art'] | T['plant']) & ~np.array([a in ('lava',) or 'mushroom_block' in a or a == 'mushroom_stem' for a in nm])
        T['wlog'] = np.array(['waterlogged=true' in k for k in ks])
        T['snowb'] = np.array([a in ('snow_block', 'snow') for a in nm])
        T['n'] = n
        return T
    for i in range(1024):
        pa = payload(ra, i); pb = payload(rb, i)
        if pa is None or pb is None or pa == pb: continue
        va = chunk_volume(parse(pa)[1]); rootb = parse(pb)[1]; vb = chunk_volume(rootb)
        t = tb()
        cx, cz = (i % 32)*16, (i//32)*16
        sl = (slice(cz, cz+16), slice(cx, cx+16))
        d = va != vb
        if not d.any(): continue
        cnt['청크'] += 1; cnt['칸'] += int(d.sum())
        o['chg'][sl] |= d.any(0)
        for k, key in (('art', 'art'), ('ice', 'ice'), ('bone', 'bone'), ('wat', 'wat')):
            dk = d & (t[key][va] | t[key][vb]); o[k][sl] |= dk.any(0)
            cnt[{'art': '인공', 'ice': '얼음', 'bone': '뼈', 'wat': '물'}[k]] += int(dk.sum())
        cnt['나무'] += int((d & (t['log'][va] | t['log'][vb] | t['leaf'][va] | t['leaf'][vb])).sum())
        dg = d & (t['terr'][va] | t['terr'][vb]); o['terr'][sl] |= dg.any(0); cnt['땅'] += int(dg.sum())
        W_ = t['wat'][vb] | (t['wlog'][vb] & ~t['log'][vb]); A_ = t['air'][vb]
        near = nd.binary_dilation(d, iterations=1)
        o['flow'][sl] += (t['flow'][vb] & near & ~t['flow'][va]).sum(0).astype(np.int16)
        o['wair'][sl] += (W_[1:] & A_[:-1] & near[1:]).sum(0).astype(np.int16)
        sp = np.zeros_like(W_)
        sp[:, :, 1:] |= W_[:, :, 1:] & A_[:, :, :-1]; sp[:, :, :-1] |= W_[:, :, :-1] & A_[:, :, 1:]
        sp[:, 1:, :] |= W_[:, 1:, :] & A_[:, :-1, :]; sp[:, :-1, :] |= W_[:, :-1, :] & A_[:, 1:, :]
        o['wspread'][sl] += (sp & near).sum(0).astype(np.int16)
        L_ = t['log'][vb]; La = t['log'][va]; Aa_ = t['air'][va]
        fb = L_[1:-1] & A_[:-2] & near[1:-1]; fa = La[1:-1] & Aa_[:-2] & near[1:-1]
        o['flog'][sl] += np.clip(fb.sum(0).astype(np.int16)-fa.sum(0).astype(np.int16), 0, None)
        # 새로 뜬 땅 덩어리: 청크 안 고체(땅·통나무·잎) 6이웃 덩어리 중 12칸↓, 청크 경계·Y≤40에 안 닿고, 바뀐 칸을 품고, 전에는 없던 것
        for vol, tag in ((vb, 'b'), (va, 'a')):
            sol = t['terr'][vol] | t['log'][vol] | t['leaf'][vol]
            lab, n = nd.label(sol)
            if n == 0: continue
            szs = np.bincount(lab.ravel())
            small = np.nonzero((szs <= 12) & (np.arange(len(szs)) > 0))[0]
            if tag == 'b': fb_ = (lab, small)
            else: fa_ = set(map(tuple, np.argwhere(np.isin(lab, small) & sol)))
        lab, small = fb_
        for k in small:
            m = lab == k
            zz_, yy_ = np.nonzero(m.any(2)); _, xx_ = np.nonzero(m.any(1))
            ys, zs, xs = np.nonzero(m)
            if ys.min() <= 104 or zs.min() == 0 or zs.max() == 15 or xs.min() == 0 or xs.max() == 15: continue
            if not (m & d).any(): continue
            if all((a, b, c) in fa_ for a, b, c in zip(ys, zs, xs)): continue
            if t['leaf'][vb[m]].all(): continue                     # 잎만 덩어리(나무 가장자리)는 따로 셈 안 함
            cnt['새뜬덩어리'] += 1; cnt['새뜬칸'] += int(m.sum()); o['float_'][cz+zs[0], cx+xs[0]] += int(m.sum())
        # 눈 바닥 ↔ 바이옴(바뀐 열의 맨 위 땅)
        bio = chunk_biomes(rootb)
        nonair = ~(t['air'][vb] | t['plant'][vb] & ~t['snowb'][vb])
        for zz in range(16):
            for xx in range(16):
                if not d[:, zz, xx].any(): continue
                col = vb[:, zz, xx]
                ys = np.nonzero(~t['air'][col])[0]
                if not len(ys): continue
                y = int(ys.max())
                if t['leaf'][col[y]] or t['log'][col[y]]: continue
                snowy = t['snowb'][col[y]] or (y > 0 and t['snowb'][col[y-1]] and REG.names[col[y]] == 'snow')
                yp = y if REG.names[col[y]] == 'snow' else y+1          # 비·눈은 맨 위 고체 바로 위 칸 바이옴(눈층은 제 칸)
                n_ = yp//16; b = bio[n_, ((yp % 16)//4)*16+(zz//4)*4+xx//4]
                bn = BIO.names[b].split(':')[-1] if b >= 0 else ''
                base = {'taiga': 0.25, 'old_growth_spruce_taiga': 0.25, 'old_growth_pine_taiga': 0.3, 'windswept_hills': 0.2, 'windswept_forest': 0.2,
                        'windswept_gravelly_hills': 0.2, 'stony_shore': 0.2}.get(bn)
                cold = bn in COLD or (base is not None and base-(yp-64-80)*0.00125 < 0.15)
                if snowy and not cold: o['snowwarm'][cz+zz, cx+xx] = True
    return rn, o, cnt

def main():
    BJ = json.loads((QA/'06-6_백업.json').read_text(encoding='utf8'))['리전']
    out = {}
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    lst = (OUTD/'06-6_변경리전.txt').read_text(encoding='utf8').split()
    saved = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'06-6_저장해시.txt').read_text(encoding='utf8').splitlines() if l}
    REF = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines() if l.startswith('region/')}
    prev = {}
    for f in sorted(QA.glob('*_저장해시.txt'), key=lambda p: p.stat().st_mtime):
        if f.name.startswith('06-6'): continue
        for l in f.read_text(encoding='utf8').splitlines():
            p_ = l.split('\t')
            if len(p_) >= 3 and p_[0].endswith('.mca'): prev[Path(p_[0]).name] = p_[2]
    others = []
    for p in sorted(REGION.glob('*.mca')):
        if p.name in BJ: continue
        hs = hashlib.sha256(p.read_bytes()).hexdigest()
        if hs != prev.get(p.name, REF.get(p.name)): others.append(p.name)
    out['리전'] = dict(바뀐리전수=len(ch), 목록과같음=sorted(ch) == sorted(lst), 저장해시와같음=all(hashlib.sha256((REGION/rn).read_bytes()).hexdigest() == saved[rn] for rn in saved),
                     바뀐리전=ch, 안바뀐리전=[rn for rn in sorted(BJ) if rn not in ch], 백업밖_바뀐리전=others)
    log('리전', out['리전'])
    H, W = 4096, 4096
    M = {k: np.zeros((H, W), bool) for k in ('chg', 'art', 'terr', 'ice', 'bone', 'wat', 'snowwarm')}
    C = {k: np.zeros((H, W), np.int16) for k in ('flow', 'wair', 'wspread', 'flog', 'float_')}
    tot = {}
    with Pool(6) as p:
        for rn, o, cnt in p.imap_unordered(job, ch):
            rx, rz = map(int, rn[2:-4].split('.'))
            sl = (slice(rz*512-Z0, rz*512+512-Z0), slice(rx*512-X0, rx*512+512-X0))
            for k in M: M[k][sl] = o[k]
            for k in C: C[k][sl] = o[k]
            for k, v in cnt.items(): tot[k] = tot.get(k, 0)+v
    log('3D', tot)
    D = np.load(ED/'06-6_설계.npz'); MOD = np.load(ED/'06-6_적용MOD.npy'); NG = D['NG'].astype(np.int32); ITEM = D['ITEM']; CLIFFZ = D['CLIFFZ']; RPMOD = D['RPMOD']
    F = np.load(ED/'06-6_고정잠금.npz')
    Ab = np.load(ED/'06-6_전판독.npz'); Aa = np.load(ED/'06-6_후판독.npz')
    gb = Ab['g'].astype(np.int32); ga = Aa['g'].astype(np.int32)
    NMb = json.loads((ED/'06-6_전이름.json').read_text(encoding='utf8')); NMa = json.loads((ED/'06-6_후이름.json').read_text(encoding='utf8'))
    gnb = np.array(NMb['블록'])[Ab['gid']]; gna = np.array(NMa['블록'])[Aa['gid']]
    AP = json.loads((QA/'06-6_적용_기록.json').read_text(encoding='utf8'))
    TB = np.zeros((H, W), bool)
    for r in AP['묶음'].values():
        for d_ in r['나무']['옮김']:
            x, _, z = d_['자리']; TB[max(0, z-Z0-26):z-Z0+27, max(0, x-X0-26):x-X0+27] = True
    BODY = F['BODY']
    FACEZ = nd.binary_dilation(BODY, iterations=3) & ~nd.binary_erosion(BODY, iterations=3)
    MOD1 = nd.binary_dilation(MOD | RPMOD, iterations=1)
    outside = M['chg'] & ~MOD1 & ~FACEZ
    out['3D'] = dict(합계=tot, 바뀐열밖_변경열=int(outside.sum()), 바뀐열밖_땅인공변경열=int((outside & (M['terr'] | M['art'])).sum()),
                     바뀐열밖_땅인공변경열_나무상자밖=int((outside & (M['terr'] | M['art']) & ~TB).sum()),
                     인공블록변경열=int(M['art'].sum()), 얼음변경열=int(M['ice'].sum()), 뼈변경열=int(M['bone'].sum()), 물변경열=int(M['wat'].sum()))
    for nm, m in (('밖_땅변경_자리예', outside & (M['terr'] | M['art']) & ~TB), ('인공블록변경_자리예', M['art']), ('얼음변경_자리예', M['ice']), ('물변경_자리예', M['wat'])):
        if m.any():
            zz, xx = np.nonzero(m); out['3D'][nm] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:20]]
    log('3D 밖', out['3D'])
    out['물'] = dict(새흐르는물=int(C['flow'].sum()), 물아래빈칸=int(C['wair'].sum()), 물옆빈칸=int(C['wspread'].sum()))
    for k in ('flow', 'wair', 'wspread'):
        if C[k].any():
            zz, xx = np.nonzero(C[k]); out['물'][k+'_자리예'] = [[int(x+X0), int(z+Z0), int(C[k][z, x])] for x, z in list(zip(xx, zz))[:12]]
    out['뜬것'] = dict(새로밑이빈통나무칸=int(C['flog'].sum()), 새로뜬땅덩어리=tot.get('새뜬덩어리', 0), 새로뜬땅칸=tot.get('새뜬칸', 0))
    for k, nm in (('flog', '뜬통나무'), ('float_', '뜬땅')):
        if C[k].any():
            zz, xx = np.nonzero(C[k]); out['뜬것'][nm+'_자리예'] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:15]]
    log('물·뜬것', out['물'], out['뜬것'])
    dh = ga-gb
    out['높이'] = dict(설계와같음_비율=round(float((ga[MOD] == NG[MOD]).mean()), 4), 설계와다름_열=int((ga[MOD] != NG[MOD]).sum()),
                     바뀐열밖_높이변경=int(((ga != gb) & ~MOD & ~FACEZ).sum()), 바뀐열밖_높이변경_나무상자밖=int(((ga != gb) & ~MOD & ~TB & ~FACEZ).sum()),
                     절벽띠_12초과=int((MOD & CLIFFZ & (np.abs(dh) > 12)).sum()), 사면_6초과=int((MOD & ~CLIFFZ & (np.abs(dh) > 6)).sum()),
                     최고높이_바뀐열=int(ga[MOD].max()), 바뀐열=int(MOD.sum()), 윗면만바뀐열=int(RPMOD.sum()))
    k_ = np.unravel_index(np.argmax(np.where(MOD, ga, -999)), ga.shape); out['높이']['최고높이_자리'] = [int(k_[1]+X0), int(k_[0]+Z0)]
    if out['높이']['설계와다름_열']:
        zz, xx = np.nonzero(MOD & (ga != NG)); dd = (ga-NG)[zz, xx]
        out['높이']['다름_분포'] = {str(int(k)): int(v) for k, v in zip(*np.unique(np.clip(dd, -5, 5), return_counts=True))}
        out['높이']['다름_자리예'] = [[int(x+X0), int(z+Z0), int(ga[z, x]), int(NG[z, x])] for z, x in list(zip(zz, xx))[:10]]
    log('높이', out['높이'])
    chg2 = (ga != gb) | (gna != gnb)
    lockc = {'길 노면': F['ROAD'], '인공 블록+6(건물·다리·쉼터)': F['ART6'], '처마 덩어리+8': F['OHK'], '물+6(내륙·바다·폭포)': F['WAT6'] | F['INL6'],
             '툰드라 구조물(성채·얼음 조각)+6': F['STRUCT'], '얼음 블록+12(칼날·빙벽·얼음 호수)': F['ICE12'], '03-1 정상·패드·탐험 요소': F['R31'], '03-1 경로+6': F['ROUTE6'],
             '바람 진입로·공사 흔적(E16)': F['E16'], '로비 스폰·연못·진입로': F['LMK'], '시험 구역': F['TZ'], '백업 밖·월드 밖': F['NOBK'], '바람 고원 몸체(2D 높이)': BODY}
    out['잠금'] = {k: {'높이·윗면변경열': int((chg2 & m).sum()), '3D변경열': int((M['chg'] & m).sum()), '3D땅·인공변경열': int(((M['terr'] | M['art']) & m).sum()),
                     '3D땅·인공변경열_나무상자·고원면띠밖': int(((M['terr'] | M['art']) & m & ~TB & ~FACEZ).sum())} for k, m in lockc.items()}
    for k, m in lockc.items():
        mm = chg2 & m
        if mm.any():
            zz, xx = np.nonzero(mm); out['잠금'][k]['자리예'] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:8]]
    log('잠금', out['잠금'])
    # 03-1
    E = json.loads((ED/'03-1A_탐험_9차.json').read_text(encoding='utf8'))
    rt = {}
    for k in ('주등산로', '샛길1', '샛길2'):
        P_ = [(int(p[0]), int(p[1])) for p in E[k].get('좌표', [])]
        hb_ = [int(gb[z-Z0, x-X0]) for x, z in P_]; ha_ = [int(ga[z-Z0, x-X0]) for x, z in P_]
        stp = [abs(ha_[i+1]-ha_[i]) for i in range(len(ha_)-1)]
        rt[k] = dict(표본점=len(P_), 높이바뀐점=int(sum(a != b for a, b in zip(hb_, ha_))), 이웃점단차최대_후=max(stp) if stp else 0,
                     표본10점=[dict(자리=[x, z], 전=a, 후=b) for (x, z), a, b in list(zip(P_, hb_, ha_))[::max(1, len(P_)//10)]])
    m31 = np.load(ED/'03-1A_설계높이_9차.npy')
    sm = np.zeros((H, W), bool); sm[:2048, 3500-X0:6000-X0] = True
    REG_ = F['REGION']
    out['03-1'] = dict(정상_전=int(gb[920-Z0, 4827-X0]), 정상_후=int(ga[920-Z0, 4827-X0]), 툰드라_바뀐열_최고_후=int(ga[(REG_ == 1) & sm & MOD].max()),
                       반지름24밖_236초과_새칸=int(((REG_ == 1) & MOD & (ga > 236) & (ga > gb)).sum()), 패드상자변경=int((chg2 & F['R31'] & (np.hypot(*np.meshgrid(np.arange(X0, X0+W)-4827, np.arange(Z0, Z0+H)-920)) > 24)).sum()),
                       경로=rt)
    log('03-1', {k: v for k, v in out['03-1'].items() if k != '경로'}, {k: (v['높이바뀐점'], v['이웃점단차최대_후']) for k, v in rt.items()})
    # 바람 고원 몸체: 몸체 칸 높이 변경, 꼭대기, 동굴 둘레 3D 변경
    BL = F['BODYL']
    out['바람고원'] = dict(몸체칸_높이변경=int(((ga != gb) & BODY).sum()), 몸체=[dict(번호=k, 꼭대기_전=int(gb[BL == k].max()), 꼭대기_후=int(ga[BL == k].max())) for k in range(1, int(BL.max())+1)])
    LK = np.load(ED/'06-6_잠금.npz'); gt = LK['gapTop'].astype(np.int32)
    cav = BODY & (gt > -64) & (nd.distance_transform_edt(BODY) >= 5)
    cav14 = nd.distance_transform_edt(~cav) <= 14
    out['바람고원']['동굴열14칸안_3D변경열'] = int((M['chg'] & cav14 & ~MOD1).sum())
    out['바람고원']['동굴열14칸안_3D변경열_나무상자밖'] = int((M['chg'] & cav14 & ~MOD1 & ~TB).sum())
    r93 = F['REGION'] > -1; r93[:] = False; r93[1536:2048, 4608-X0:5120-X0] = True
    out['바람고원']['r.9.3_인공블록변경열'] = int((M['art'] & r93).sum())
    log('바람', out['바람고원'])
    out['눈'] = dict(따뜻한바이옴_눈바닥_바뀐열=int(M['snowwarm'].sum()))
    if M['snowwarm'].any():
        zz, xx = np.nonzero(M['snowwarm']); out['눈']['자리예'] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:12]]
    (QA/'06-6_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
    log('끝')
if __name__ == '__main__':
    main()
