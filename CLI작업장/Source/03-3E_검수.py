"""03-3E 검수(읽기만): 전/후 판독(2D) + 백업/작업장 3D 대조.
- 잠금: 인공 블록·큰 버섯·잠금 열 가로 통나무 3D 변경 0, 잠금 열(길 노면·시험 구역·랜드마크·고목 24·정상) 2D 변경 0
- 대상 밖: 바뀐 열(MOD) 밖 지면 높이 변경 0
- 물(06-0 규칙 7): 새 물 둘레 물 아래 공기 0, 옆으로 퍼질 칸 0, 흐르는 물 0
- 수계 이어짐(Y66 물 + 굴): 호수 → 분기 → ① 해자 → 늪 / ② 늪, 수면 단면
- 곧은 물가 24↑, 호수 모양(원형·타원), 같은 폭 띠, 06-0 자동 검사(새 급한 단·같은 높이 띠)
- 나무: 뜬 통나무 덩어리·통나무 없는 잎(7칸↑)·묻힌 줄기 전후, 뜬 흙 블록
출력: QA/03-3E_검수.json, Editing/03-3E_검수.npz
실행: python -I Source/03-3E_검수.py"""
import sys, json, time, itertools
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/03-3E'
X0, Z0 = 512, 2048
WL = 66
YT0, YT1 = 48, 200
def tile_job(args):
    tx0, tz0, tx1, tz1 = args
    from b41_vol import load_box, REG
    import b41_vol
    out = {}
    D = np.load(ED/'03-3E_설계.npz')
    KM = np.load(ED/'03-3E_물굴.npz')['KMASK']
    sl2 = (slice(tz0-Z0, tz1-Z0), slice(tx0-X0, tx1-X0))
    rd = D['road']; ring = nd.binary_dilation(rd, iterations=2) & ~rd          # 길 옆 2칸 여유(설계 잠금 여유)는 잠금 대상이 아님. 길 노면 열은 잠금
    MODt = D['MOD'][sl2]; PROTt = (D['PROT'] & ~ring)[sl2] & ~D['ARCH'][sl2]
    WTRt = D['WTR'][sl2]; KMt = KM[sl2]; KEEPt = D['KEEP'][sl2]
    near = nd.binary_dilation(MODt | KMt | KEEPt, iterations=3)
    for tag, src in (('전', BK), ('후', REGION)):
        V = load_box(tx0, tz0, tx1, tz1, YT0, YT1, src=src, fallback=REGION)
        nm = REG.names; ks = REG.keys
        air = np.array([a.endswith('air') for a in nm]); wat = np.array([a in ('water', 'bubble_column') for a in nm])
        flow = np.array([a == 'water' and 'level=0' not in k and 'level=' in k for a, k in zip(nm, ks)])
        lg = np.array([(a.endswith('_log') or a.endswith('_wood')) and not a.startswith('stripped_') for a in nm])
        lf = np.array(['leaves' in a for a in nm])
        PLK = ('grass', 'fern', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac',
               'sunflower', 'bush', 'kelp', 'seagrass', 'sugar_cane', 'mushroom', 'petals', 'leaf_litter', 'carpet', 'sapling', 'vine', 'lichen', 'snow', 'cobweb',
               'dripleaf', 'roots', 'berry', 'eyeblossom', 'firefly', 'wildflowers', 'torch', 'lantern', 'sign', 'button', 'rail', 'banner', 'cocoa', 'bee_nest')
        repl = air | np.array([any(k in a for k in PLK) and a not in ('grass_block', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') and 'leaves' not in a
                               and not a.endswith('_log') for a in nm])
        ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
                  'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
                  'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
                  'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
                  'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
        art = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm]) | np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
        hlog = np.array([(a.endswith('_log') or a.endswith('_wood')) and ('axis=x' in k or 'axis=z' in k) for a, k in zip(nm, ks)])
        terr = ~(air | wat | lg | lf | repl | art) & ~np.array([a == 'lava' for a in nm])
        out[tag] = V
        if tag == '전':
            VB = V
            continue
        VA = V
    # ---- 3D 대조
    nmA = np.array(REG.names, dtype=object)
    chg = VA != VB
    out_st = {}
    out_st['바뀐칸'] = int(chg.sum())
    out_st['인공·버섯블록변경'] = int((chg & art[VB]).sum()) + int((chg & art[VA] & ~art[VB]).sum())
    P3 = np.broadcast_to(PROTt[None], chg.shape)
    treeish = lg[VB] | lf[VB] | lg[VA] | lf[VA] | (np.array([a in ('vine', 'cocoa', 'bee_nest') for a in nm])[VB])
    out_st['잠금열가로통나무변경'] = int((chg & hlog[VB] & P3 & ~lf[VA] & ~lg[VA] & ~air[VA]).sum())
    out_st['잠금열변경칸_나무(옮긴 나무 잎·가지)'] = int((chg & P3 & treeish).sum())
    out_st['잠금열변경칸_나무아님(굴 제외)'] = int((chg & P3 & ~treeish).sum())
    if out_st['잠금열변경칸_나무아님(굴 제외)']:
        y, z, x = np.nonzero(chg & P3 & ~treeish); out_st['잠금열변경예'] = [[int(x[i]+tx0), int(y[i]+YT0), int(z[i]+tz0), str(nmA[VB[y[i], z[i], x[i]]]), str(nmA[VA[y[i], z[i], x[i]]])] for i in range(min(6, len(x)))]
    # 바뀐 칸이 MOD 밖 열에 있는 경우(나무 이동·뜬 잎 정리·물굴·다리 아래 남긴 물만 허용)
    M3 = np.broadcast_to((MODt | KMt | KEEPt)[None], chg.shape)
    oc = chg & ~M3
    out_st['물굴열변경칸'] = int((chg & np.broadcast_to(KMt[None], chg.shape)).sum()); out_st['남긴물열변경칸'] = int((chg & np.broadcast_to(KEEPt[None], chg.shape)).sum())
    out_st['MOD밖변경칸'] = int(oc.sum()); out_st['MOD밖변경_나무아님'] = int((oc & ~treeish).sum())
    if out_st['MOD밖변경_나무아님']:
        y, z, x = np.nonzero(oc & ~treeish); out_st['MOD밖예'] = [[int(x[i]+tx0), int(y[i]+YT0), int(z[i]+tz0), str(nmA[VB[y[i], z[i], x[i]]]), str(nmA[VA[y[i], z[i], x[i]]])] for i in range(min(6, len(x)))]
    # ---- 물(바뀐 열 둘레 3칸)
    aqua = np.array([a in ('seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') or 'waterlogged=true' in k for a, k in zip(nm, ks)])
    floatvox = {}
    for tag, V in (('전', VB), ('후', VA)):
        w = wat[V] | aqua[V]; N3 = np.broadcast_to(near[None], w.shape)
        open_ = repl[V] & ~wat[V] & ~aqua[V]
        below = np.zeros_like(w); below[1:] = open_[:-1]
        side = np.zeros_like(w)
        for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
            r = np.roll(open_, sh, ax)
            if ax == 1: r[:, 0 if sh == 1 else -1] = False
            else: r[:, :, 0 if sh == 1 else -1] = False
            side |= r
        out_st[f'물아래공기_{tag}'] = int((w & below & N3).sum())
        out_st[f'물옆퍼짐칸_{tag}'] = int((w & side & N3).sum())
        out_st[f'흐르는물_{tag}'] = int((flow[V] & N3).sum())
        if tag == '후' and out_st['물옆퍼짐칸_후']:
            y, z, x = np.nonzero(w & side & N3); out_st['퍼짐예'] = [[int(x[i]+tx0), int(y[i]+YT0), int(z[i]+tz0)] for i in range(min(8, len(x)))]
        if tag == '후' and out_st['물아래공기_후']:
            y, z, x = np.nonzero(w & below & N3); out_st['물아래공기예'] = [[int(x[i]+tx0), int(y[i]+YT0), int(z[i]+tz0)] for i in range(min(8, len(x)))]
        # ---- 나무·뜬 블록(바뀐 열 둘레 20칸 창 안)
        L = lg[V]
        lab, n = nd.label(L, structure=np.ones((3, 3, 3), bool))
        if n:
            sup = np.zeros_like(L)
            sup[1:] = L[1:] & (terr[V[:-1]] | art[V[:-1]])
            grounded = np.zeros(n+1, bool); grounded[np.unique(lab[sup])] = True
            # 상자 가장자리에 닿은 덩어리는 판단 안 함
            edge = np.zeros(n+1, bool)
            for sl in (lab[0], lab[-1], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): edge[np.unique(sl)] = True
            # 물 위·물속 줄기도 아래가 물이면 뜸
            fz = nd.binary_dilation(MODt, iterations=20)
            zc = nd.labeled_comprehension(np.broadcast_to(fz[None], L.shape), lab, np.arange(1, n+1), np.any, bool, False)
            fl_ = ~grounded[1:] & ~edge[1:] & zc
            out_st[f'뜬통나무덩어리_{tag}'] = int(fl_.sum())
            fv = np.isin(lab, np.nonzero(fl_)[0]+1)
            floatvox[tag] = (fv, lab, fl_)
            if tag == '후' and '전' in floatvox:
                fvB = floatvox['전'][0]
                new_ = [j for j in np.nonzero(fl_)[0] if not fvB[lab == j+1].all()]
                out_st['새로뜬통나무덩어리'] = len(new_)
                if new_:
                    objs = nd.find_objects(lab)
                    out_st['새로뜬통나무예'] = [[int(objs[j][2].start+tx0), int(objs[j][0].start+YT0), int(objs[j][1].start+tz0), int((lab[objs[j]] == j+1).sum())] for j in new_[:6]]
            if tag == '후' and fl_.any():
                objs = nd.find_objects(lab)
                ex = []
                for j in np.nonzero(fl_)[0][:6]:
                    s_ = objs[j]; ex.append([int(s_[2].start+tx0), int(s_[0].start+YT0), int(s_[1].start+tz0), int((lab[s_] == j+1).sum())])
                out_st['뜬통나무예'] = ex
        else:
            out_st[f'뜬통나무덩어리_{tag}'] = 0
        dist = nd.distance_transform_edt(~L) if L.any() else np.full(L.shape, 99.0)
        F3 = np.broadcast_to(nd.binary_dilation(MODt, iterations=16)[None], L.shape)
        inner = np.zeros(L.shape, bool); inner[:, 12:-12, 12:-12] = True
        out_st[f'통나무먼잎_{tag}'] = int((lf[V] & (dist > 7.5) & F3 & inner).sum())
        # 묻힌 줄기: 통나무 칸 둘레 6칸이 모두 흙·돌
        T_ = terr[V]
        bur = L.copy()
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)): bur &= np.roll(T_, sh, ax)
        out_st[f'묻힌줄기칸_{tag}'] = int((bur & np.broadcast_to(near[None], L.shape)).sum())
        # 뜬 흙 블록: 바뀐 열에서 아래가 공기(물 아님)인 흙·돌
        fb = np.zeros_like(L); fb[1:] = T_[1:] & air[V[:-1]]
        out_st[f'뜬흙블록_{tag}'] = int((fb & np.broadcast_to(MODt[None], L.shape)).sum())
    return (tx0, tz0), out_st

def main():
    t0 = time.time()
    def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
    D = np.load(ED/'03-3E_설계.npz'); A = np.load(ED/'03-3E_전판독.npz'); B = np.load(ED/'03-3E_후판독.npz')
    NA = json.loads((ED/'03-3E_전이름.json').read_text(encoding='utf8')); NB = json.loads((ED/'03-3E_후이름.json').read_text(encoding='utf8'))
    H, W = D['MOD'].shape
    XS = np.arange(X0, X0+W); ZS = np.arange(Z0, Z0+H); XX, ZZ = np.meshgrid(XS, ZS)
    nA = np.array(NA['블록']); nB = np.array(NB['블록']); bA = np.array(NA['바이옴']); bB = np.array(NB['바이옴'])
    gA = A['g'].astype(int); gB = B['g'].astype(int); fA = A['fl'].astype(int); fB = B['fl'].astype(int)
    gidA = nA[A['gid']]; gidB = nB[B['gid']]; covA = nA[A['cov']]; covB = nB[B['cov']]; bioA = bA[A['bio']]; bioB = bB[B['bio']]
    MOD = D['MOD'] | np.load(ED/'03-3E_물굴.npz')['KMASK'] | D['KEEP']; WTR = D['WTR']; PROT = D['PROT']; ARCH = D['ARCH']; road = D['road']
    OUT = {}
    chg2 = (gA != gB) | (gidA != gidB) | (covA != covB) | (fA != fB)
    OUT['2D바뀐열'] = int(chg2.sum()); OUT['2D바뀐열_MOD밖'] = int((chg2 & ~MOD).sum())
    OUT['지면높이변경_MOD밖'] = int(((gA != gB) & ~MOD).sum())
    if OUT['지면높이변경_MOD밖']:
        z, x = np.nonzero((gA != gB) & ~MOD); OUT['지면높이변경_MOD밖예'] = [[int(x[i]+X0), int(z[i]+Z0), int(gA[z[i], x[i]]), int(gB[z[i], x[i]]), str(gidA[z[i], x[i]]), str(gidB[z[i], x[i]])] for i in range(min(10, len(x)))]
    ring2 = nd.binary_dilation(road, iterations=2) & ~road
    OUT['잠금열2D변경(굴·길옆여유 제외)'] = int((chg2 & PROT & ~ARCH & ~ring2).sum())
    OUT['잠금열2D변경_지면높이·블록(덮개 제외)'] = int((((gA != gB) | (gidA != gidB) | (fA != fB)) & PROT & ~ARCH & ~ring2).sum())
    OUT['길노면변경'] = int((road & ((gA != gB) | (gidA != gidB))).sum())
    B1 = np.load(ED/'05-0B1_경계.npz'); TZ = np.zeros((H, W), bool); TZ[:, :2128-X0] = B1['시험구역'][Z0-1968:Z0+H-1968, X0:2128]
    lm = np.load(ED/'05-0B1_설계.npz')['LMK']; LMK = np.zeros((H, W), bool); LMK[:, :2128-X0] = lm[Z0-1968:Z0+H-1968, X0:2128]
    OUT['시험구역변경'] = int((chg2 & TZ).sum()); OUT['랜드마크변경'] = int((chg2 & LMK).sum())
    OUT['고목24변경'] = int((chg2 & (np.hypot(XX-1125, ZZ-2745) <= 24)).sum())
    OUT['정상(1748,3792)변경'] = int((chg2 & (np.abs(XX-1748) <= 8) & (np.abs(ZZ-3792) <= 8)).sum())
    KM = np.load(ED/'03-3E_물굴.npz')['KMASK']
    Lk = np.load(ED/'03-3E_잠금.npz')
    floor = Lk['art'] & (np.hypot(XX-1785, ZZ-3840) <= 60) & (gA <= 68)
    OUT['보스바닥(포장 열)2D변경'] = int((chg2 & floor).sum())
    OUT['물굴열2D변경'] = int((chg2 & KM).sum()); OUT['물굴_인공블록열'] = int((KM & Lk['art']).sum())
    MOD = MOD | KM | D['KEEP']
    # 높이 변경이 물 24칸 밖 = 0
    dW = D['dW']
    hc = (gA != gB) & ~WTR & ~((fA > gA))
    dOLD = nd.distance_transform_edt(~D['OLD'])
    OUT['높이변경_새물24칸밖(옛물·옛둑띠14·늪둑 제외)'] = int((hc & (dW > 24) & ~D['FILL'] & ~D['SWAMPNEW'] & (dOLD > 15)).sum())
    # ---- 물 지도(후): 물 있는 열 + 굴
    wA = (fA > gA) & ~A['flv']; wB = ((fB > gB) & ~B['flv']) | ARCH
    w66 = (wB & (fB == WL)) | ARCH
    lab, n = nd.label(w66)
    def lab_at(x, z):
        r = 6
        sub = lab[z-Z0-r:z-Z0+r+1, x-X0-r:x-X0+r+1]; v = sub[sub > 0]
        return int(np.bincount(v).argmax()) if len(v) else 0
    def on_line(key, frac):
        C = D[key]; c = C[int(frac*(len(C)-1))]; return (int(round(c[0])), int(round(c[1])))
    sw = wB & (XX >= 1350) & (XX <= 2200) & (ZZ >= 4100) & (ZZ <= 4800) & (lab > 0)
    sw_lab = int(np.bincount(lab[sw]).argmax())
    zz_, xx_ = np.nonzero(sw & (lab == sw_lab)); swpt = (int(xx_[len(xx_)//2]+X0), int(zz_[len(zz_)//2]+Z0))
    PTS = {'호수가운데': (1490, 2930), '샘습지': (1478, 2752), '본류출구': (1591, 3091), '본류중간': on_line('CT', 0.5), '길아래굴(북쪽고리길)': (1680, 3360),
           '분기여울': (1689, 3413), '①갈래중간': on_line('CB1', 0.5), '①협곡안(새 물길)': (1783, 3684), '②갈래중간': on_line('CB2', 0.5), '②길굽이굴': (1545, 3955),
           '②하구': on_line('CB2', 0.98), '늪(가장 큰 물)': swpt}
    # 해자: 보스 바닥 둘레 물
    ring = wB & (np.hypot(XX-1785, ZZ-3830) >= 22) & (np.hypot(XX-1785, ZZ-3830) <= 40)
    OUT['해자물칸(r22–40)'] = int(ring.sum())
    if ring.any():
        z, x = np.nonzero(ring); lv = np.unique(fB[ring], return_counts=True); OUT['해자수면'] = {int(a): int(b) for a, b in zip(*lv)}
        PTS['①해자'] = (int(x[len(x)//2]+X0), int(z[len(z)//2]+Z0))
    PTS.pop('①해자', None)
    PTS['협곡남쪽물길끝(늪 쪽)'] = (1790, 4050)
    conn = {k: lab_at(*p) for k, p in PTS.items()}
    OUT['이어짐_2D_라벨'] = {k: [v, list(PTS[k])] for k, v in conn.items()}
    main_lab = conn['호수가운데']
    OUT['이어짐_2D_호수덩어리와다른곳'] = [k for k, v in conn.items() if v != main_lab or v == 0]
    # 3D: 협곡·해자 구간(포장 밑·물굴 포함) 물 칸 6방향 이어짐
    from b41_vol import load_box
    bx0, bz0, bx1, bz1 = 1700, 3640, 1860, 4080
    V3 = load_box(bx0, bz0, bx1, bz1, 58, 68, src=REGION, fallback=None)
    from b31_io import REG as _R
    w3 = np.array([a == 'water' or a in ('seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') for a in _R.names])[V3]
    l3, n3 = nd.label(w3)
    P3 = {'①새 물길(A)': (1783, 3684), '기존 협곡 물길(B)': (1796, 3740), '해자 북서(C)': (1738, 3806), '해자 동(D)': (1822, 3850), '해자 남서(E)': (1760, 3902),
          '남쪽 물길(F)': (1784, 3940), '늪 입구': (1790, 4050)}
    def l3_at(x, z):
        sub = l3[:, z-bz0-3:z-bz0+4, x-bx0-3:x-bx0+4]; v = sub[sub > 0]
        return int(np.bincount(v).argmax()) if len(v) else 0
    c3 = {k: l3_at(*p) for k, p in P3.items()}
    OUT['이어짐_3D_협곡해자'] = c3
    OUT['이어짐_3D_끊긴곳'] = [k for k, v in c3.items() if v != c3['①새 물길(A)'] or v == 0]
    # ① 해자 → 늪: 해자 링 물이 늪과 같은 덩어리인지
    # 수면 단면(중심선 위 4칸마다 수면 Y)
    prof = {}
    for nm_, key in (('본류', 'CT'), ('갈래1', 'CB1'), ('갈래2', 'CB2')):
        C = D[key]; ys = []
        for i in range(0, len(C), 4):
            x, z = int(round(C[i][0])), int(round(C[i][1]))
            sub = (slice(z-Z0-2, z-Z0+3), slice(x-X0-2, x-X0+3))
            vv = np.where(wB[sub] & ~ARCH[sub], fB[sub], -1)
            ys.append(int(vv.max()) if (vv >= 0).any() else (WL if ARCH[sub].any() else -1))
        prof[nm_] = ys
        OUT[f'수면_{nm_}'] = dict(최소=min(y for y in ys if y >= 0) if any(y >= 0 for y in ys) else None, 최대=max(ys), 물없는점=sum(1 for y in ys if y < 0), 오름=int(sum(1 for a, b in zip(ys, ys[1:]) if a >= 0 and b > a)))
    # ---- 곧은 물가·모양·폭
    from b33e import straight_runs, width_profile
    from b41_lib import shape_metrics
    selN = nd.binary_dilation(WTR | D['SWAMPNEW'], iterations=3)
    def runs_box(Wm, sel):
        zz, xx = np.nonzero(sel); s_ = (slice(zz.min(), zz.max()+1), slice(xx.min(), xx.max()+1))
        r = straight_runs(Wm[s_], sel[s_])
        return [(l, d_, (int(x_+s_[1].start+X0), int(z_+s_[0].start+Z0))) for l, d_, (z_, x_) in r]
    OUT['곧은물가24_후(새 물·늪둑 둘레)'] = runs_box(wB, selN)[:20]
    OUT['곧은물가24_전(같은 범위)'] = runs_box(wA, selN)[:20]
    LK = D['LAKE'] | D['SPR']
    lkB = wB & nd.binary_dilation(LK, iterations=1)
    lb, nl = nd.label(lkB); sz = np.bincount(lb.ravel()); sz[0] = 0; lkB = lb == sz.argmax()
    sl = nd.find_objects(lkB.astype(int))[0]
    OUT['호수모양_후'] = shape_metrics(lkB[sl])
    for nm_, key in (('본류', 'CT'), ('갈래1', 'CB1'), ('갈래2', 'CB2')):
        wp = width_profile(wB, D[key], X0, Z0)
        OUT[f'폭_{nm_}'] = dict(최소=int(wp.min()), 최대=int(wp.max()), 표준편차=round(float(wp.std()), 2), 같은폭최장연속칸=int(max(len(list(gr)) for _, gr in itertools.groupby(wp)))*4)
    # ---- 06-0 자동 검사(바뀐 열 둘레): 새 급한 단, 같은 높이 띠, 네모 도장
    def lstep(Hh, land):
        o = np.zeros(Hh.shape, np.int32)
        d = np.abs(np.diff(Hh, axis=0))*(land[:-1] & land[1:]); o[:-1] = np.maximum(o[:-1], d); o[1:] = np.maximum(o[1:], d)
        d = np.abs(np.diff(Hh, axis=1))*(land[:, :-1] & land[:, 1:]); o[:, :-1] = np.maximum(o[:, :-1], d); o[:, 1:] = np.maximum(o[:, 1:], d)
        return o
    sel = nd.binary_dilation(MOD, iterations=2)
    sA = lstep(gA, ~wA); sB = lstep(gB, ~wB)
    SL = np.maximum(3, nd.maximum_filter(sA, 5))
    OUT['단높이_전(바뀐열둘레) p50/p99/최대'] = [float(np.percentile(sA[sel], 50)), float(np.percentile(sA[sel], 99)), int(sA[sel].max())]
    OUT['단높이_후(바뀐열둘레) p50/p99/최대'] = [float(np.percentile(sB[sel], 50)), float(np.percentile(sB[sel], 99)), int(sB[sel].max())]
    nb = sel & (sB >= 4) & (sB > SL) & ~ARCH & ~nd.binary_dilation(road, iterations=2)
    OUT['새급한단(4칸↑, 둘레 원래 최대 초과)'] = int(nb.sum())
    if nb.any():
        lb2, n2 = nd.label(nd.binary_dilation(nb, iterations=2)); OUT['새급한단자리'] = [[int(s[1].start+X0), int(s[0].start+Z0), int(s[1].stop+X0), int(s[0].stop+Z0)] for s in nd.find_objects(lb2)[:10]]
    # 곧은 절단(땅 높이 등고선 직선 24↑): 높이 바뀐 땅 열의 등고선
    landB = ~wB
    ml = MOD & landB & (gA != gB)
    cont = np.zeros((H, W), bool)
    for lv in range(60, 200, 2):
        m = (gB >= lv) & landB
        e = m & ~nd.binary_erosion(m) & ml
        cont |= e
    sr = straight_runs(cont | ~nd.binary_dilation(ml, iterations=1), nd.binary_dilation(ml, iterations=1) & cont) if ml.any() else []
    OUT['등고선곧은줄24_후(높이 바꾼 땅)'] = [(l, d_, (int(x_+X0), int(z_+Z0))) for l, d_, (z_, x_) in sr[:10]]
    # 같은 높이 넓은 판(평탄화): 높이 바꾼 땅 열 중 9×9 창 안 높이가 모두 같은 칸
    flat = (nd.maximum_filter(np.where(ml, gB, -999), 9) == nd.minimum_filter(np.where(ml, gB, 9999), 9)) & nd.binary_erosion(ml, iterations=4)
    flatA = (nd.maximum_filter(np.where(ml, gA, -999), 9) == nd.minimum_filter(np.where(ml, gA, 9999), 9)) & nd.binary_erosion(ml, iterations=4)
    OUT['9×9같은높이판_후/전(높이 바꾼 땅)'] = [int((flat & (gB > WL)).sum()), int((flatA & (gA > WL)).sum())]
    # 바이옴
    OUT['바이옴_새물'] = {str(k): int(v) for k, v in zip(*np.unique(bioB[WTR & wB], return_counts=True))}
    OUT['바이옴_메운곳'] = {str(k): int(v) for k, v in zip(*np.unique(bioB[D['FILL']], return_counts=True))}
    OUT['지면_메운곳'] = {str(k): int(v) for k, v in sorted(zip(*np.unique(gidB[D['FILL']], return_counts=True)), key=lambda t: -t[1])[:8]}
    OUT['덮개_메운곳'] = {str(k): int(v) for k, v in sorted(zip(*np.unique(covB[D['FILL']], return_counts=True)), key=lambda t: -t[1])[:8]}
    OUT['바닥_새물'] = {str(k): int(v) for k, v in sorted(zip(*np.unique(gidB[WTR & wB & ~ARCH], return_counts=True)), key=lambda t: -t[1])[:8]}
    log('2D 끝')
    # ---- 3D 타일
    Mbig = nd.binary_dilation(MOD, iterations=20)
    tiles = []
    for tz in range(Z0, Z0+H, 128):
        for tx in range(X0, X0+W, 128):
            if Mbig[tz-Z0:tz-Z0+128, tx-X0:tx-X0+128].any(): tiles.append((tx, tz, tx+128, tz+128))
    log('타일', len(tiles))
    agg = {}; ex = {}
    with Pool(6) as pool:
        for (k, st) in pool.imap_unordered(tile_job, tiles):
            for kk, vv in st.items():
                if isinstance(vv, list): ex.setdefault(kk, []).extend(vv[:4])
                else: agg[kk] = agg.get(kk, 0)+vv
    OUT['3D'] = agg; OUT['3D예'] = {k: v[:12] for k, v in ex.items()}
    log('3D', agg)
    (QA/'03-3E_검수.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
    np.savez_compressed(ED/'03-3E_검수.npz', w66=w66, wA=wA, wB=wB, lab=lab)
    log('끝')
if __name__ == '__main__':
    main()
