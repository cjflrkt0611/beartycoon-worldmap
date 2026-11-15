"""06-2 검수(읽기만). 전 = 백업/06-2(Editing/06-2_전판독.npz), 후 = 작업장 월드(06-2_후판독.npz). → QA/06-2_검수.json
1 리전·해시 / 2 3D 차이(인공 블록, 바뀐 열 밖 변경) / 3 물(흐르는 물, 물 아래 빈칸, 물 옆 빈칸) / 4 뜬 통나무·뜬 땅
5 높이(설계=저장, 바뀐 열 밖 높이 변경, 최고 높이) / 6 잠금(길·부두·계단, 포니 협곡 붉은 바위·바닥, 마을 부지, 아칼라 호수·폭포)
7 포니 새 해변(법선-중앙 각, 길이, 폭, 비탈, 얕은 물) / 8 옛 서쪽 해변 / 9 아칼라(거울, 면적, 호수) / 10 섬 거리·떨어진 땅 조각
11 입구 방향 / 12 중앙 해역 / 13 항로(폭 5, 수심 6) 이어짐·단면
실행: python -I Source/06-2_검수.py"""
import sys, json, time, hashlib, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-2'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
X0, Z0 = 2560, 4096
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
    o = dict(chg=np.zeros((512, 512), bool), art=np.zeros((512, 512), bool), terr=np.zeros((512, 512), bool),
             flow=np.zeros((512, 512), np.int16), flow0=np.zeros((512, 512), np.int16), wair=np.zeros((512, 512), np.int16), wspread=np.zeros((512, 512), np.int16),
             flog=np.zeros((512, 512), np.int16), fterr=np.zeros((512, 512), np.int16), coral=np.zeros((512, 512), np.int16), coral0=np.zeros((512, 512), np.int16))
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
        T['coral'] = np.array(['coral' in a for a in nm])
        T['plant'] = np.array([a in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'snow') or 'flower' in a or 'tulip' in a or 'coral' in a and not a.endswith('block')
                               or a in ('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'lily_of_the_valley', 'leaf_litter', 'bush', 'firefly_bush', 'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'pink_petals', 'sweet_berry_bush', 'sugar_cane', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'peony', 'rose_bush', 'lilac', 'sunflower') for a in nm])
        T['terr'] = ~(T['air'] | T['wat'] | T['log'] | T['leaf'] | T['art'] | T['plant']) & ~np.array([a in ('lava', 'bubble_column') or 'mushroom_block' in a or a == 'mushroom_stem' for a in nm])
        T['wlog'] = np.array(['waterlogged=true' in k for k in ks])
        T['n'] = n
        return T
    for i in range(1024):
        pa = payload(ra, i); pb = payload(rb, i)
        if pa is None or pb is None: continue
        same = pa == pb
        va = chunk_volume(parse(pa)[1]); vb = va if same else chunk_volume(parse(pb)[1])
        t = tb()
        cx, cz = (i % 32)*16, (i//32)*16
        sl = (slice(cz, cz+16), slice(cx, cx+16))
        o['coral0'][sl] = t['coral'][va].sum(0); o['coral'][sl] = t['coral'][vb].sum(0)
        if same: continue
        d = va != vb
        if not d.any(): continue
        cnt['청크'] += 1; cnt['칸'] += int(d.sum())
        o['chg'][sl] |= d.any(0)
        da = d & (t['art'][va] | t['art'][vb]); o['art'][sl] |= da.any(0); cnt['인공'] += int(da.sum())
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
        Tg = t['terr'][vb]
        ft = Tg[1:-1] & A_[:-2] & A_[2:] & d[1:-1]
        o['fterr'][sl] += ft.sum(0).astype(np.int16)
    return rn, o, cnt

def main():
    from b62 import mirror_global, sym4, sym4_summary, control_field, coast_normals, angle_to
    BJ = json.loads((QA/'06-2_백업.json').read_text(encoding='utf8'))['리전']
    out = {}
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    lst = (OUTD/'06-2_변경리전.txt').read_text(encoding='utf8').split()
    saved = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'06-2_저장해시.txt').read_text(encoding='utf8').splitlines() if l}
    out['리전'] = dict(바뀐리전수=len(ch), 목록과같음=sorted(ch) == sorted(lst), 저장해시와같음=all(hashlib.sha256((REGION/rn).read_bytes()).hexdigest() == saved[rn] for rn in saved),
                     바뀐리전=ch, 안바뀐리전=[rn for rn in sorted(BJ) if rn not in ch])
    log('리전', out['리전'])
    H, W = 1536, 1536
    M = {k: np.zeros((H, W), bool) for k in ('chg', 'art', 'terr')}
    C = {k: np.zeros((H, W), np.int16) for k in ('flow', 'flow0', 'wair', 'wspread', 'flog', 'fterr', 'coral', 'coral0')}
    tot = {}
    with Pool(9) as p:
        for rn, o, cnt in p.imap_unordered(job, sorted(BJ)):
            rx, rz = map(int, rn[2:-4].split('.'))
            sl = (slice((rz-8)*512, (rz-7)*512), slice((rx-5)*512, (rx-4)*512))
            for k in M: M[k][sl] = o[k]
            for k in C: C[k][sl] = o[k]
            for k, v in cnt.items(): tot[k] = tot.get(k, 0)+v
    log('3D', tot)
    D = np.load(ED/'06-2_설계.npz'); MOD = np.load(ED/'06-2_적용MOD.npy'); NG = D['NG'].astype(np.int32); ITEM = D['ITEM']
    Ab = np.load(ED/'06-2_전판독.npz'); Aa = np.load(ED/'06-2_후판독.npz')
    NMb = json.loads((ED/'06-2_전이름.json').read_text(encoding='utf8')); NMa = json.loads((ED/'06-2_후이름.json').read_text(encoding='utf8'))
    gb = Ab['g'].astype(np.int32); ga = Aa['g'].astype(np.int32); flb = Ab['fl'].astype(np.int32); fla = Aa['fl'].astype(np.int32)
    gnb = np.array(NMb['블록'])[Ab['gid']]; gna = np.array(NMa['블록'])[Aa['gid']]
    tnb = np.array(NMb['블록'])[Ab['tid']]; tna = np.array(NMa['블록'])[Aa['tid']]
    bna = np.array(NMa['바이옴'])[Aa['bio']]; bnb = np.array(NMb['바이옴'])[Ab['bio']]
    wb_ = flb > gb; wa_ = fla > ga
    landb = ~wb_ & (gb >= 62); landa = ~wa_ & (ga >= 62)
    YX, YZ = np.meshgrid(np.arange(X0, X0+W), np.arange(Z0, Z0+H))
    MOD1 = nd.binary_dilation(MOD, iterations=1)
    AP = json.loads((QA/'06-2_적용_기록.json').read_text(encoding='utf8'))
    TB = np.zeros((H, W), bool)
    for d_ in AP['나무']['옮김']+AP['나무']['걷음']:
        x, _, z = d_['자리']; TB[max(0, z-Z0-26):z-Z0+27, max(0, x-X0-26):x-X0+27] = True
    outside = M['chg'] & ~MOD1
    out['3D'] = dict(합계=tot, 바뀐열밖_변경열=int(outside.sum()), 바뀐열밖_나무아닌변경열=int((outside & (M['terr'] | M['art'])).sum()),
                     바뀐열밖_변경열_나무상자밖=int((outside & ~TB).sum()), 인공블록변경열=int(M['art'].sum()))
    if (outside & (M['terr'] | M['art'])).any():
        zz, xx = np.nonzero(outside & (M['terr'] | M['art'])); out['3D']['밖_땅변경_자리예'] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:20]]
    if M['art'].any():
        zz, xx = np.nonzero(M['art']); out['3D']['인공블록변경_자리예'] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:20]]
    log('3D 밖', out['3D'])
    out['물'] = dict(흐르는물_후=int(C['flow'].sum()), 흐르는물_전_같은자리=int(C['flow0'].sum()), 물아래빈칸=int(C['wair'].sum()), 물옆빈칸=int(C['wspread'].sum()))
    for k in ('flow', 'wair', 'wspread'):
        if C[k].any():
            zz, xx = np.nonzero(C[k]); out['물'][k+'_자리예'] = [[int(x+X0), int(z+Z0), int(C[k][z, x])] for x, z in list(zip(xx, zz))[:12]]
    out['뜬것'] = dict(뜬통나무칸=int(C['flog'].sum()), 뜬땅칸=int(C['fterr'].sum()))
    for k, nm in (('flog', '뜬통나무'), ('fterr', '뜬땅')):
        if C[k].any():
            zz, xx = np.nonzero(C[k]); out['뜬것'][nm+'_자리예'] = [[int(x+X0), int(z+Z0)] for x, z in list(zip(xx, zz))[:12]]
    log('물·뜬것', out['물'], out['뜬것'])
    # 5 높이
    out['높이'] = dict(설계와같음_비율=round(float((ga[MOD] == NG[MOD]).mean()), 4), 설계와다름_열=int((ga[MOD] != NG[MOD]).sum()),
                     바뀐열밖_높이변경=int(((ga != gb) & ~MOD).sum()), 바뀐열밖_높이변경_나무상자밖=int(((ga != gb) & ~MOD & ~TB).sum()),
                     최고높이_바뀐열=int(ga[MOD].max()), 최고높이_자리=[int(v) for v in np.unravel_index(np.argmax(np.where(MOD, ga, -999)), ga.shape)[::-1]])
    out['높이']['최고높이_자리'] = [out['높이']['최고높이_자리'][0]+X0, out['높이']['최고높이_자리'][1]+Z0]
    if out['높이']['설계와다름_열']:
        zz, xx = np.nonzero(MOD & (ga != NG)); dd = (ga-NG)[zz, xx]
        out['높이']['다름_분포'] = {str(int(k)): int(v) for k, v in zip(*np.unique(np.clip(dd, -5, 5), return_counts=True))}
        out['높이']['다름_항목'] = {str(int(k)): int(v) for k, v in zip(*np.unique(ITEM[zz, xx], return_counts=True))}
    log('높이', out['높이'])
    # 6 잠금
    lab, n = nd.label(landb); sz = nd.sum(landb, lab, range(1, n+1)); ids = [int(i)+1 for i in np.argsort(-sz)[:4]]
    ISL = {}
    for i in ids:
        zz, xx = np.nonzero(lab == i); cx, cz = xx.mean()+X0, zz.mean()+Z0
        ISL[('포니' if cz > 4750 and cx < 3450 else '멜레멜레' if cz > 4750 else '버려진 섬' if cx < 3400 else '아칼라')] = (i, float(cx), float(cz))
    CX = np.mean([v[1] for v in ISL.values()]); CZ = np.mean([v[2] for v in ISL.values()])
    PONI = lab == ISL['포니'][0]; AKA = lab == ISL['아칼라'][0]
    art2 = np.isin(gnb, ['dirt_path', 'stone_brick_stairs', 'spruce_planks', 'spruce_fence']) | np.isin(tnb, ['stone_brick_stairs', 'spruce_planks', 'spruce_fence'])
    terra = np.char.find(gnb.astype(str), 'terracotta') >= 0
    lakes_b = wb_ & np.isin(flb, (69, 77, 85)); lakes_a = wa_ & np.isin(fla, (69, 77, 85))
    chg2 = (ga != gb) | (gna != gnb)
    lockc = dict(길·계단·부두=art2, 포니_협곡붉은바위·바닥=terra & PONI, 마을부지_남서=(YX >= 2840) & (YX <= 2965) & (YZ >= 5145) & (YZ <= 5230),
                 아칼라_호수=lakes_b | lakes_a, 아칼라_호수둘레8=nd.binary_dilation(lakes_b, iterations=8), 아칼라_폭포·물길=(wb_ & (flb > 62) & ~lakes_b) | (np.hypot(YX-3662, YZ-4418) < 32))
    out['잠금'] = {k: {'높이·윗면변경열': int((chg2 & m).sum()), '3D변경열': int((M['chg'] & m).sum())} for k, m in lockc.items()}
    out['잠금']['아칼라_호수수면'] = dict(전={int(v): int(c) for v, c in zip(*np.unique(flb[lakes_b], return_counts=True))}, 후={int(v): int(c) for v, c in zip(*np.unique(fla[lakes_a], return_counts=True))},
                                     같은칸=bool((lakes_a == lakes_b).all()))
    out['잠금']['아칼라_낙차'] = '수면 Y86→78→70→바다63: 8/8/7' if out['잠금']['아칼라_호수수면']['같은칸'] else '바뀜'
    log('잠금', out['잠금'])
    # 7 포니 새 해변
    curve = D['curve']; TT = D['TT']
    PONIa = nd.label(landa)[0]; pid = np.bincount(PONIa[PONI & landa].ravel()).argmax(); PONIa = PONIa == pid
    sand = PONIa & (gna == 'sand') & (ITEM == 1)
    zz, xx, nx, nz = coast_normals(PONIa, 10)
    isb = sand[zz, xx]
    bz_, bx_, bnx, bnz = zz[isb], xx[isb], nx[isb], nz[isb]
    ang = angle_to(bnx, bnz, bx_+X0, bz_+Z0, CX, CZ)
    tt = TT[bz_, bx_]; o_ = np.argsort(tt)
    pts = np.c_[bx_[o_]+X0, bz_[o_]+Z0].astype(float)
    k_ = 9; sm = np.array([pts[max(0, i-k_):i+k_+1].mean(0) for i in range(len(pts))])
    length = float(np.hypot(*np.diff(sm, axis=0).T).sum()) if len(sm) > 1 else 0
    mnx, mnz = bnx.mean(), bnz.mean(); mc = pts.mean(0)
    beach_ang = float(angle_to(np.array([mnx]), np.array([mnz]), mc[0], mc[1], CX, CZ)[0])
    # 단면: 해변을 따라 10칸마다, 물가 칸에서 안쪽(−법선)으로 모래 폭·비탈, 바깥(+법선)으로 얕은 물 폭·항로 수심까지 거리
    prof = []
    for i in range(0, len(o_), max(1, len(o_)//14)):
        j = o_[i]; x0_, z0_ = bx_[j], bz_[j]; ux, uz = bnx[j], bnz[j]
        w = 0
        for s_ in range(1, 60):
            x_, z_ = int(round(x0_-ux*s_)), int(round(z0_-uz*s_))
            if gna[z_, x_] != 'sand' or not landa[z_, x_]: break
            w = s_
        top = int(ga[int(round(z0_-uz*w)), int(round(x0_-ux*w))]); base = int(ga[z0_, x0_])
        sh = 0; reach6 = None
        for s_ in range(1, 80):
            x_, z_ = int(round(x0_+ux*s_)), int(round(z0_+uz*s_))
            if not wa_[z_, x_]: continue
            dep = int(fla[z_, x_]-ga[z_, x_])
            if 1 <= dep <= 3 and reach6 is None: sh = s_
            if dep >= 6 and reach6 is None: reach6 = s_
        prof.append(dict(자리=[int(x0_+X0), int(z0_+Z0)], 법선중앙각=round(float(ang[j]), 1), 모래폭=w+1, 물가Y=base, 모래끝Y=top, 비탈=f'1:{(w+1)/max(1, top-base):.1f}',
                         얕은물폭=sh, 항로수심6까지=reach6))
    out['포니해변'] = dict(중앙=[round(CX, 1), round(CZ, 1)], 모래물가칸=int(isb.sum()), 법선중앙각_중앙값=round(float(np.median(ang)), 1), 최소=round(float(ang.min()), 1), 최대=round(float(ang.max()), 1),
                        비율35이내=round(float((ang <= 35).mean()), 3), 해변전체법선각=round(beach_ang, 1), 길이_물가선=round(length, 1),
                        모래칸=int(sand.sum()), 단면=prof)
    log('포니 해변', {k: v for k, v in out['포니해변'].items() if k != '단면'})
    # 옛 해변 모래 이전 자리
    OB = D['OB']
    out['옛서쪽해변'] = dict(옛모래칸=int(OB.sum()), 남은모래_땅=int((OB & landa & (gna == 'sand')).sum()), 윗면구성={k: int(v) for k, v in zip(*np.unique(gna[OB & landa], return_counts=True))},
                         바이옴={k: int(v) for k, v in zip(*np.unique(bna[OB & landa], return_counts=True))},
                         높이변화={str(int(k)): int(v) for k, v in zip(*np.unique((ga-gb)[OB & landa], return_counts=True))})
    log('옛 해변', out['옛서쪽해변'])
    # 9 아칼라
    cr = (slice(4140-Z0, 4690-Z0), slice(3440-X0, 3970-X0))
    AKAa = nd.label(landa)[0]; aid = np.bincount(AKAa[AKA & landa].ravel()).argmax(); AKAa = AKAa == aid
    inlb = (wb_ & (flb > 62))[cr]; inla = (wa_ & (fla > 62))[cr]
    m0, m1 = AKA[cr], AKAa[cr]
    out['아칼라'] = dict(면적_전=int(AKA.sum()), 면적_후=int(AKAa.sum()), 면적비=round(float(AKAa.sum()/AKA.sum()), 4),
                      윤곽거울IoU_전=mirror_global(m0 | inlb, 180, 360), 윤곽거울IoU_후=mirror_global(m1 | inla, 180, 360),
                      땅만거울IoU_전=mirror_global(m0, 180, 360), 땅만거울IoU_후=mirror_global(m1, 180, 360),
                      sym4_전=sym4_summary(sym4(m0)), sym4_후=sym4_summary(sym4(m1)), sym4_대조=sym4_summary(sym4(control_field(m0.shape, m0.mean()))))
    log('아칼라', out['아칼라'])
    # 10 섬 거리·떨어진 조각
    def isl_masks(landm):
        lb_, n_ = nd.label(landm); szs = nd.sum(landm, lb_, range(1, n_+1))
        big = [int(i)+1 for i in np.argsort(-szs)[:4]]
        small = [(int(szs[i-1]), [int(v) for v in np.argwhere(lb_ == i).mean(0)[::-1]+[X0, Z0]]) for i in range(1, n_+1) if i not in big]
        return lb_, big, small
    dist = {}
    for tag, lm in (('전', landb), ('후', landa)):
        lb_, big, small = isl_masks(lm)
        nm_of = {}
        for i in big:
            zz, xx = np.nonzero(lb_ == i); cx, cz = xx.mean()+X0, zz.mean()+Z0
            nm_of[('포니' if cz > 4750 and cx < 3450 else '멜레멜레' if cz > 4750 else '버려진 섬' if cx < 3400 else '아칼라')] = i
        dd = {}
        for a, b in (('버려진 섬', '아칼라'), ('아칼라', '멜레멜레'), ('멜레멜레', '포니'), ('포니', '버려진 섬')):
            dtb = nd.distance_transform_edt(lb_ != nm_of[b])
            dd[f'{a}–{b}'] = round(float(dtb[lb_ == nm_of[a]].min()), 1)
        dist[tag] = dict(최단거리=dd, 작은땅조각=sorted(small, key=lambda t: -t[0])[:12], 작은땅조각수=len(small))
    out['섬거리'] = dist
    log('섬 거리', dist)
    # 11 입구 방향
    def coast_angle(mask, px, pz, axis=None):
        zz, xx, nx, nz = coast_normals(mask, 10)
        k = np.argmin(np.hypot(xx+X0-px, zz+Z0-pz))
        a = float(angle_to(np.array([nx[k]]), np.array([nz[k]]), xx[k]+X0, zz[k]+Z0, CX, CZ)[0])
        r = dict(해안칸=[int(xx[k]+X0), int(zz[k]+Z0)], 해안법선중앙각=round(a, 1))
        if axis is not None:
            r['부두방향중앙각'] = round(float(angle_to(np.array([axis[0]]), np.array([axis[1]]), px, pz, CX, CZ)[0]), 1)
        return r
    labA = nd.label(landa)[0]
    def mask_of(px, pz):
        return labA == labA[pz-Z0, px-X0]
    BURm = mask_of(3077, 4438) if landa[4438-Z0, 3077-X0] else None
    out['입구'] = {
        '포니 새 해변(해변 전체)': dict(해변전체법선각=out['포니해변']['해변전체법선각'], 지점중앙값=out['포니해변']['법선중앙각_중앙값']),
        '포니 북쪽 부두(3287,4866)': coast_angle(PONIa, 3287, 4874, (0, -1)),
        '버려진 섬 동쪽 부두(3297,4528)': coast_angle(labA == labA[4528-Z0, 3285-X0], 3287, 4528, (1, 0)),
        '아칼라 서쪽 부두1(3507,4551)': coast_angle(AKAa, 3517, 4551, (-1, 0)),
        '아칼라 서남 부두2(3539,4622)': coast_angle(AKAa, 3549, 4622, (-1, 0)),
        '멜레멜레 서쪽 착지 만(3610,5040)': coast_angle(labA == labA[5040-Z0, 3640-X0], 3610, 5040)}
    log('입구', out['입구'])
    # 12 중앙 해역: 네 섬 중심 사각형 안, 모든 섬에서 60칸 넘게 떨어진 물(전 월드 기준으로 고정)
    out['중앙해역_변경열'] = int((MOD & D['CENTRAL']).sum())
    from PIL import Image, ImageDraw
    cen = [ISL[k][1:] for k in ('버려진 섬', '아칼라', '멜레멜레', '포니')]
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([(x-X0, z-Z0) for x, z in cen], fill=1); quad = np.array(im).astype(bool)
    res = {}
    for tag, lm, g_, f_, cor in (('전', landb, gb, flb, C['coral0']), ('후', landa, ga, fla, C['coral'])):
        cs = D['CENTRAL'] & (f_ > g_)                        # 같은 범위(설계 때 전 월드로 정한 중앙 해역)로 전후 비교
        dep = (f_-g_)[cs]
        res[tag] = dict(면적=int(cs.sum()), 수심_최소=int(dep.min()), 수심_평균=round(float(dep.mean()), 1), 수심_최대=int(dep.max()),
                        해저최고Y=int(g_[cs].max()), 산호칸=int(cor[cs].sum()), 바닥위블록_비물=int((cs & (np.char.find((tnb if tag == '전' else tna).astype(str), 'water') < 0) & ((tnb if tag == '전' else tna) != 'air')
                                                                                         & ~np.isin((tnb if tag == '전' else tna), ['seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'sand', 'gravel', 'clay', 'dirt', 'stone'])).sum()))
    out['중앙해역'] = res
    log('중앙 해역', res)
    # 13 항로: 바다(수면 62) 수심 6↑, 폭 5(반지름 2 깎기) 이어짐 — 인접 섬 쌍마다 두 섬 40칸 안에 같은 덩어리가 닿는지
    rt = {}
    for tag, lm, g_, f_ in (('전', landb, gb, flb), ('후', landa, ga, fla)):
        deep = (f_ == 62) & (f_-g_ >= 6)
        er = nd.binary_erosion(deep, structure=np.ones((5, 5), bool))
        lb_, _ = nd.label(er)
        lbI, big, _ = isl_masks(lm)
        nm_of = {}
        for i in big:
            zz, xx = np.nonzero(lbI == i); cx, cz = xx.mean()+X0, zz.mean()+Z0
            nm_of[('포니' if cz > 4750 and cx < 3450 else '멜레멜레' if cz > 4750 else '버려진 섬' if cx < 3400 else '아칼라')] = i
        near = {k: nd.binary_dilation(lbI == i, iterations=60) for k, i in nm_of.items()}
        r = {}
        for a, b in (('버려진 섬', '아칼라'), ('아칼라', '멜레멜레'), ('멜레멜레', '포니'), ('포니', '버려진 섬')):
            la = set(np.unique(lb_[near[a] & er]).tolist())-{0}; lbb = set(np.unique(lb_[near[b] & er]).tolist())-{0}
            r[f'{a}–{b}'] = bool(la & lbb)
        # 포니 새 해변 앞(물가 40칸 안)에서 중앙 해역과 이어지는지
        cz_i, cx_i = int(round(CZ))-Z0, int(round(CX))-X0
        cl = lb_[cz_i, cx_i]
        bw = nd.binary_dilation(sand, iterations=40) & er if tag == '후' else nd.binary_dilation(D['CUT'], iterations=40) & er
        r['포니새해변_앞바다→중앙'] = bool(cl and (lb_[bw] == cl).any())
        rt[tag] = r
    # 단면: 포니 해변 가운데 → 중앙
    mid = out['포니해변']['단면'][len(out['포니해변']['단면'])//2]['자리'] if out['포니해변']['단면'] else [3348, 4990]
    sec = []
    for s_ in range(0, 260, 10):
        t_ = s_/math.hypot(CX-mid[0], CZ-mid[1])
        x_, z_ = int(round(mid[0]+(CX-mid[0])*t_)), int(round(mid[1]+(CZ-mid[1])*t_))
        if not (0 <= x_-X0 < W and 0 <= z_-Z0 < H): break
        sec.append([s_, int(ga[z_-Z0, x_-X0]), int(fla[z_-Z0, x_-X0]-ga[z_-Z0, x_-X0]) if wa_[z_-Z0, x_-X0] else 0])
    rt['단면_포니해변→중앙(거리,해저Y,수심)'] = sec
    out['항로'] = rt
    log('항로', rt)
    (QA/'06-2_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
    log('끝')
if __name__ == '__main__':
    main()
