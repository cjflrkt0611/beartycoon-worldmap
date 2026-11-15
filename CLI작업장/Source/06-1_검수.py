"""06-1 검수(읽기만). 전 = 백업/06-1, 후 = 작업장 월드. → QA/06-1_검수.json
1 바뀐 리전 = 목록, 해시 / 2 3D 차이(청크 바이트가 다른 청크만 풀어서): 바뀐 칸 종류, 인공 블록 변경, 바뀐 열 밖 변경
3 물: 흐르는 물, 물 아래 빈칸, 물 옆 빈칸(퍼짐) — 바뀐 열과 둘레 1칸 / 4 뜬 통나무(줄기 밑이 빈칸), 뜬 땅 블록
5 2D: 설계 높이와 저장 높이 일치, 잠금(길 노면·시험 구역·랜드마크·고목·정상·동굴 6칸·화산·03-1) 변경, 바뀐 열 최고 높이
6 항목 지표(저장 월드 기준): T1 원뿔, T2 해안 주기성·육지, T3·T4 도장·꺾임, 곧은 절벽, T12 3D 높이눈
실행: python -I Source/06-1_검수.py"""
import sys, json, time, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-1'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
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
    rx, rz = map(int, rn[2:-4].split('.'))
    o = dict(chg=np.zeros((512, 512), bool), art=np.zeros((512, 512), bool), tree=np.zeros((512, 512), bool), terr=np.zeros((512, 512), bool),
             flow=np.zeros((512, 512), np.int16), wair=np.zeros((512, 512), np.int16), wspread=np.zeros((512, 512), np.int16),
             flog=np.zeros((512, 512), np.int16), fterr=np.zeros((512, 512), np.int16))
    cnt = dict(청크=0, 칸=0, 인공=0, 나무=0, 땅=0, 물=0, 풀=0)
    T = {}
    def tb():
        n = len(REG.names)
        if T.get('n') == n: return T
        nm = REG.names; ks = REG.keys
        T['air'] = np.array([a.endswith('air') for a in nm]); T['wat'] = np.array([a == 'water' for a in nm])
        T['flow'] = np.array([a == 'water' and 'level=0' not in k and 'level' in k for a, k in zip(nm, ks)])
        T['log'] = np.array([a.endswith('_log') or a.endswith('_wood') for a in nm]); T['leaf'] = np.array(['leaves' in a for a in nm])
        T['art'] = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
        T['plant'] = np.array([a in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'snow') or 'flower' in a or 'tulip' in a
                               or a in ('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'lily_of_the_valley', 'leaf_litter', 'bush', 'firefly_bush', 'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'pink_petals', 'sweet_berry_bush', 'sugar_cane', 'brown_mushroom', 'red_mushroom', 'moss_carpet') for a in nm])
        T['terr'] = ~(T['air'] | T['wat'] | T['log'] | T['leaf'] | T['art'] | T['plant']) & ~np.array([a in ('lava', 'bubble_column') or 'mushroom_block' in a or a == 'mushroom_stem' for a in nm])
        T['wlog'] = np.array(['waterlogged=true' in k for k in ks])
        T['n'] = n
        return T
    for i in range(1024):
        pa = payload(ra, i); pb = payload(rb, i)
        if pa == pb or pa is None or pb is None: continue
        va = chunk_volume(parse(pa)[1]); vb = chunk_volume(parse(pb)[1])
        d = va != vb
        if not d.any(): continue
        t = tb()
        cnt['청크'] += 1; cnt['칸'] += int(d.sum())
        cx, cz = (i % 32)*16, (i//32)*16
        sl = (slice(cz, cz+16), slice(cx, cx+16))
        o['chg'][sl] |= d.any(0)
        da = d & (t['art'][va] | t['art'][vb]); o['art'][sl] |= da.any(0); cnt['인공'] += int(da.sum())
        dt = d & (t['log'][va] | t['log'][vb] | t['leaf'][va] | t['leaf'][vb]); o['tree'][sl] |= dt.any(0); cnt['나무'] += int(dt.sum())
        dg = d & (t['terr'][va] | t['terr'][vb]); o['terr'][sl] |= dg.any(0); cnt['땅'] += int(dg.sum())
        cnt['물'] += int((d & (t['wat'][va] | t['wat'][vb])).sum()); cnt['풀'] += int((d & (t['plant'][va] | t['plant'][vb])).sum())
        # 물 검사(후, 바뀐 칸 둘레): 흐르는 물, 물 아래 빈칸, 물 옆 빈칸(같은 높이, 이 청크 안)
        W_ = t['wat'][vb] | (t['wlog'][vb] & ~t['log'][vb])
        A_ = t['air'][vb]
        near = nd.binary_dilation(d, iterations=1)
        o['flow'][sl] += (t['flow'][vb] & near).sum(0).astype(np.int16)
        wa = W_[1:] & A_[:-1] & near[1:]; o['wair'][sl] += wa.sum(0).astype(np.int16)
        sp = np.zeros_like(W_)
        sp[:, :, 1:] |= W_[:, :, 1:] & A_[:, :, :-1]; sp[:, :, :-1] |= W_[:, :, :-1] & A_[:, :, 1:]
        sp[:, 1:, :] |= W_[:, 1:, :] & A_[:, :-1, :]; sp[:, :-1, :] |= W_[:, :-1, :] & A_[:, 1:, :]
        o['wspread'][sl] += (sp & near).sum(0).astype(np.int16)
        # 뜬 통나무: 통나무 밑이 빈칸(바뀐 칸 둘레만), 뜬 땅: 땅 블록 아래·위 모두 빈칸(1칸짜리 뜬 블록)
        # 뜬 통나무: 세로 줄기(아래가 빈칸이고 위도 통나무)만 — 가지(가로 통나무)·전에도 같던 것은 뺌
        L_ = t['log'][vb]; La = t['log'][va]; Aa_ = t['air'][va]
        fb = L_[1:-1] & A_[:-2] & L_[2:] & near[1:-1]
        fa = La[1:-1] & Aa_[:-2] & La[2:] & near[1:-1]
        o['flog'][sl] += np.clip(fb.sum(0).astype(np.int16)-fa.sum(0).astype(np.int16), 0, None)
        Tg = t['terr'][vb]
        ft = Tg[1:-1] & A_[:-2] & A_[2:] & d[1:-1]
        o['fterr'][sl] += ft.sum(0).astype(np.int16)
    return rn, o, cnt
def main():
    BJ = json.loads((QA/'06-1_백업.json').read_text(encoding='utf8'))['리전']
    out = {}
    # 1 바뀐 리전
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    lst = (OUTD/'06-1_변경리전.txt').read_text(encoding='utf8').split()
    saved = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'06-1_저장해시.txt').read_text(encoding='utf8').splitlines() if l}
    out['리전'] = dict(바뀐리전수=len(ch), 목록과같음=sorted(ch) == sorted(lst), 저장해시와같음=all(hashlib.sha256((REGION/rn).read_bytes()).hexdigest() == saved[rn] for rn in saved),
                     r_9_3_안씀=('r.9.3.mca' not in ch), 바뀐리전=ch)
    log('리전', out['리전']['바뀐리전수'], out['리전']['목록과같음'])
    H, W = 5120, 4096
    M = {k: np.zeros((H, W), bool) for k in ('chg', 'art', 'tree', 'terr')}
    C = {k: np.zeros((H, W), np.int16) for k in ('flow', 'wair', 'wspread', 'flog', 'fterr')}
    tot = {}
    with Pool(8) as p:
        for rn, o, cnt in p.imap_unordered(job, ch):
            rx, rz = map(int, rn[2:-4].split('.'))
            sl = (slice(rz*512, rz*512+512), slice(rx*512, rx*512+512))
            for k in M: M[k][sl] = o[k]
            for k in C: C[k][sl] = o[k]
            for k, v in cnt.items(): tot[k] = tot.get(k, 0)+v
    log('3D', tot)
    D = np.load(ED/'06-1_설계.npz'); F = np.load(ED/'06-1_고정잠금.npz'); L = np.load(ED/'06-1_잠금.npz')
    MOD = D['MOD']; NG = D['NG'].astype(np.int32); ITEM = D['ITEM']; CAVE6 = D['CAVE6']
    Ab = np.load(ED/'06-1_전판독.npz'); Aa = np.load(ED/'06-1_후판독.npz')
    NMb = json.loads((ED/'06-1_전이름.json').read_text(encoding='utf8')); NMa = json.loads((ED/'06-1_후이름.json').read_text(encoding='utf8'))
    gb = Ab['g'].astype(np.int32); ga = Aa['g'].astype(np.int32)
    gnb = np.array(NMb['블록'])[Ab['gid']]; gna = np.array(NMa['블록'])[Aa['gid']]
    MOD1 = nd.binary_dilation(MOD, iterations=1)
    # 나무 상자(옮긴 나무 둘레) 안 변경은 대상 안으로 봄
    AP = json.loads((QA/'06-1_적용_기록.json').read_text(encoding='utf8'))
    TB = np.zeros((H, W), bool)
    for d_ in AP['나무']['옮김']+AP['나무']['걷음']:
        x, _, z = d_['자리']; TB[max(0, z-26):z+27, max(0, x-26):x+27] = True
    outside = M['chg'] & ~MOD1
    out['3D'] = dict(합계=tot, 바뀐열밖_변경열=int(outside.sum()), 바뀐열밖_나무아닌변경열=int((outside & (M['terr'] | M['art'])).sum()),
                     바뀐열밖_변경열_나무상자밖=int((outside & ~TB).sum()), 인공블록변경열=int(M['art'].sum()))
    if M['art'].any():
        zz, xx = np.nonzero(M['art']); out['3D']['인공블록변경_자리예'] = [[int(x), int(z)] for x, z in list(zip(xx, zz))[:20]]
    log('3D 밖', out['3D'])
    # 3 물, 4 뜬 것
    out['물'] = dict(흐르는물=int(C['flow'].sum()), 물아래빈칸=int(C['wair'].sum()), 물옆빈칸=int(C['wspread'].sum()))
    for k in ('flow', 'wair', 'wspread'):
        if C[k].any():
            zz, xx = np.nonzero(C[k]); out['물'][k+'_자리예'] = [[int(x), int(z), int(C[k][z, x])] for x, z in list(zip(xx, zz))[:12]]
    # 전(백업) 같은 자리 비교용: 물 옆 빈칸은 원래 있던 것과 구분 어려움 → 자리 예로 확인
    out['뜬것'] = dict(뜬통나무칸=int(C['flog'].sum()), 뜬땅칸=int(C['fterr'].sum()))
    if C['flog'].any():
        zz, xx = np.nonzero(C['flog']); out['뜬것']['뜬통나무_자리예'] = [[int(x), int(z)] for x, z in list(zip(xx, zz))[:12]]
    if C['fterr'].any():
        zz, xx = np.nonzero(C['fterr']); out['뜬것']['뜬땅_자리예'] = [[int(x), int(z)] for x, z in list(zip(xx, zz))[:12]]
    log('물·뜬것', out['물'], out['뜬것'])
    # 5 2D
    T2AOK = (ITEM == 2) & F['SNOW31']
    road = gnb == 'dirt_path'
    XX, ZZ = np.meshgrid(np.arange(W), np.arange(H))
    lockc = dict(길노면=road, 시험구역=F['TZ'], 랜드마크_T1언덕제외=F['LMK'] & ~(ITEM == 1), 고목24=np.hypot(XX-1125, ZZ-2745) <= 24, 정상9=(np.abs(XX-1748) <= 4) & (np.abs(ZZ-3792) <= 4),
                 동굴6칸=CAVE6, 화산본체미니화산=F['VOLC'], 설산03_1_T2a해안띠제외=F['SNOW31'] & ~T2AOK, 내륙물_0026=F['INLAND'], 구조물6=F['ART6'])
    chg2 = (ga != gb) | (gna != gnb)
    out['잠금'] = {k: {'높이·윗면변경열': int((chg2 & m).sum()), '3D변경열': int((M['chg'] & m).sum())} for k, m in lockc.items()}
    out['잠금']['T2a_03-1범위_해안띠_변경열'] = int((chg2 & T2AOK).sum())
    log('잠금', out['잠금'])
    landa = ~((Aa['fl'] > Aa['g']) & ~Aa['flv'])
    out['높이'] = dict(설계와같음_비율=round(float((ga[MOD] == NG[MOD]).mean()), 4), 설계와다름_열=int((ga[MOD] != NG[MOD]).sum()),
                     바뀐열밖_높이변경=int(((ga != gb) & ~MOD).sum()), 바뀐열밖_높이변경_나무상자밖=int(((ga != gb) & ~MOD & ~TB).sum()),
                     최고높이_바뀐열=int(ga[MOD].max()), 최고높이_자리=[int(v) for v in np.unravel_index(np.argmax(np.where(MOD, ga, -999)), ga.shape)[::-1]])
    if out['높이']['설계와다름_열']:
        zz, xx = np.nonzero(MOD & (ga != NG)); dd = (ga-NG)[zz, xx]
        out['높이']['다름_분포'] = {str(int(k)): int(v) for k, v in zip(*np.unique(np.clip(dd, -5, 5), return_counts=True))}
    log('높이', out['높이'])
    (QA/'06-1_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
    log('끝')
if __name__ == '__main__':
    main()
