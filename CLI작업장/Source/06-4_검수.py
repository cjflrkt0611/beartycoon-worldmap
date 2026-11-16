"""06-4 검수(읽기만, 저장 월드 재판독 기준) → QA/06-4_검수.json
1 리전: 바뀐 리전 = 목록, 저장 해시, 백업 밖 리전 변경 0
2 3D 변경 열: 편집 열(+2) · 불 안전 덮개 · 뜬 블록 · 높이 눈 바이옴 밖 변경 0, 잠금(FB) 변경 0, 인공 블록 변경 0, 길 노면 변경 0
3 용암(화산 상자 3D): 흐르는 용암 수, 새 용암 원천 여부, 용암 아래 빈칸, 옆으로 퍼질 칸(빈칸 아래가 용암이 아님), 폭포 받이 칸, 줄기별 용암면 Y·끊김
4 물–용암 최소 거리(가로), 5 새 용암 6칸(3D) 안 불 붙는 블록, 6 각도·고리 지표, 7 둑·전이 폭 띠 검사, 8 06-0 규칙 6 자동 검사(편집 둘레), 9 뜬 블록·높이 눈 결과 모음
실행: python -I Source/06-4_검수.py"""
import sys, json, time, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-4'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BJ = json.loads((QA/'06-4_백업.json').read_text(encoding='utf8'))['리전']
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
def job(rn):
    from b31_io import REG, payload, parse, chunk_volume, chunk_biomes
    ra = (REGION/rn).read_bytes(); rb = (BK/rn).read_bytes()
    rx, rz = map(int, rn.split('.')[1:3])
    o = dict(chg=np.zeros((512, 512), bool), art=np.zeros((512, 512), bool), road=np.zeros((512, 512), bool), bio=np.zeros((512, 512), bool))
    cnt = dict(청크=0, 칸=0, 인공=0, 바이옴칸=0)
    for i in range(1024):
        pa = payload(ra, i); pb = payload(rb, i)
        if pa is None or pb is None or pa == pb: continue
        _, A_ = parse(pa); _, B_ = parse(pb)
        va = chunk_volume(A_); vb = chunk_volume(B_)
        nm = REG.names
        art = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm]); road = np.array([a == 'dirt_path' for a in nm])
        cx, cz = (i % 32)*16, (i//32)*16; sl = (slice(cz, cz+16), slice(cx, cx+16))
        d = va != vb
        ba = chunk_biomes(A_); bb = chunk_biomes(B_)
        if (ba != bb).any():
            cnt['바이옴칸'] += int((ba != bb).sum())
            dd = (ba != bb).reshape(24, 4, 4, 4).any((0, 1))
            o['bio'][sl] |= np.kron(dd, np.ones((4, 4), bool))
        if not d.any(): continue
        cnt['청크'] += 1; cnt['칸'] += int(d.sum())
        o['chg'][sl] |= d.any(0)
        da = d & (art[va] | art[vb]); o['art'][sl] |= da.any(0); cnt['인공'] += int(da.sum())
        o['road'][sl] |= (d & (road[va] | road[vb])).any(0)
    return rn, o, cnt
def main():
    out = {}
    # 1 리전
    REF = {}
    for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
    saved = {}
    for l in (QA/'06-4_저장해시.txt').read_text(encoding='utf8').splitlines():
        p_ = l.split('\t'); saved[p_[0][7:]] = p_[2]
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    ch = [rn for rn in sorted(BJ) if sha(REGION/rn) != BJ[rn]['백업해시']]
    lst = (OUTD/'06-4_변경리전.txt').read_text(encoding='utf8').split()
    others = [p.name for p in sorted(REGION.glob('*.mca')) if p.name not in BJ and REF.get(p.name) is not None and sha(p) != REF[p.name]]
    out['리전'] = dict(바뀐리전수=len(ch), 목록과같음=sorted(ch) == sorted(lst), 저장해시와같음=all(sha(REGION/rn) == saved[rn] for rn in saved), 바뀐리전=ch,
                     백업밖_기준목록과다른리전=others, r93_기준과같음=sha(REGION/'r.9.3.mca') == REF.get('r.9.3.mca'))
    log('리전', out['리전'])
    # 2 3D 변경 열
    H, W = 6144, 6144
    M = {k: np.zeros((H, W), bool) for k in ('chg', 'art', 'road', 'bio')}
    tot = {}
    with Pool(8) as p:
        for rn, o, cnt in p.imap_unordered(job, sorted(BJ)):
            rx, rz = map(int, rn.split('.')[1:3]); sl = (slice(rz*512, rz*512+512), slice(rx*512, rx*512+512))
            for k in M: M[k][sl] = o[k]
            for k, v in cnt.items(): tot[k] = tot.get(k, 0)+v
    D = np.load(ED/'06-4_설계.npz'); K = np.load(ED/'06-4_잠금.npz')
    Hw, Ww = D['CH'].shape
    ZONE = np.zeros((H, W), bool); ZONE[:Hw, :Ww] = D['ZONE']
    FZ = np.zeros((H, W), bool); FZ[:Hw, :Ww] = (D['DCH'] <= 7)
    FB = np.zeros((H, W), bool); FB[:Hw, :Ww] = K['FB']
    FLT = json.loads((QA/'06-4_적용_기록.json').read_text(encoding='utf8'))['뜬블록']['대상']
    FM = np.zeros((H, W), bool)
    for r in FLT:
        for (x, y, z) in r['칸']: FM[z, x] = True
    allowed = nd.binary_dilation(ZONE, iterations=2) | FZ | FM
    outside = M['chg'] & ~allowed
    out['3D'] = dict(합계=tot, 바뀐열=int(M['chg'].sum()), 허용밖_변경열=int(outside.sum()), 잠금FB_변경열=int((M['chg'] & FB & ~ZONE).sum()),
                     인공블록변경열=int(M['art'].sum()), 길노면변경열=int(M['road'].sum()), 바이옴변경열=int(M['bio'].sum()))
    if outside.any():
        zz, xx = np.nonzero(outside); out['3D']['허용밖_자리예'] = [[int(x), int(z)] for x, z in list(zip(xx, zz))[:20]]
    log('3D', out['3D'])
    # 3 용암(3D 상자)
    from b41_vol import load_box, clear_cache
    from b31_io import REG
    CHm = D['CH']; zz, xx = np.nonzero(CHm)
    bx0, bx1, bz0, bz1 = int(xx.min())-12, int(xx.max())+13, int(zz.min())-12, int(zz.max())+13
    y0, y1 = 40, 112
    clear_cache(); VA = load_box(bx0, bz0, bx1, bz1, y0, y1, src=REGION, fallback=None)
    clear_cache(); VB = load_box(bx0, bz0, bx1, bz1, y0, y1, src=BK, fallback=REGION)
    log('상자', (bx0, bz0, bx1, bz1, y0, y1))
    nm = REG.names; ks = REG.keys
    PLANTN = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'bush', 'leaf_litter', 'firefly_bush')
    air = np.array([a.endswith('air') for a in nm]); lav = np.array([a == 'lava' for a in nm]); wat = np.array([a in ('water', 'bubble_column') for a in nm])
    flow = np.array([a == 'lava' and 'level=0' not in k for a, k in zip(nm, ks)])
    plant = np.array([a in PLANTN or any(k in a for k in ('flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'petals', 'sapling', 'eyeblossom')) for a in nm])
    repl = air | plant
    flam = np.array([(a.endswith('_log') or a.endswith('_wood') or 'leaves' in a or 'planks' in a or 'wool' in a or 'carpet' in a or a in ('vine', 'hay_block', 'bookshelf', 'bee_nest', 'dried_kelp_block', 'scaffolding')) for a in nm]) | (plant & ~np.array([a == 'snow' for a in nm]))
    def lava_stats(V, region2d=None):
        L_ = lav[V]; R_ = repl[V]
        # 각 칸 아래(자기 포함)로 첫 비공기 블록이 용암인지
        fb_ = np.zeros(V.shape, bool); cur = np.zeros(V.shape[1:], bool)
        for y in range(V.shape[0]):
            cur = np.where(R_[y], cur, L_[y]); fb_[y] = cur
        below_air = np.zeros(V.shape, bool); below_air[1:] = L_[1:] & R_[:-1]
        spill = np.zeros(V.shape, bool); fall = np.zeros(V.shape, bool)
        for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
            Rn = np.roll(R_, sh, axis=ax); Fn = np.roll(fb_, sh, axis=ax)
            e = L_ & Rn
            spill |= e & ~Fn; fall |= e & Fn
        for a in (spill, fall, below_air):
            a[:, 0] = a[:, -1] = False; a[:, :, 0] = a[:, :, -1] = False
        if region2d is not None:
            m = region2d[None]; spill &= m; fall &= m; below_air &= m; L2 = L_ & m; fl_ = flow[V] & m
        else: L2 = L_; fl_ = flow[V]
        return dict(용암칸=int(L2.sum()), 흐르는용암=int(fl_.sum()), 용암아래빈칸=int(below_air.sum()), 옆으로퍼질칸=int(spill.sum()), 폭포받이옆칸=int(fall.sum())), spill, below_air
    newlav = lav[VA] & ~lav[VB]
    near2d = nd.binary_dilation(newlav.any(0), iterations=4)
    sa, spA, baA = lava_stats(VA, near2d); sb, _, _ = lava_stats(VB, near2d)
    sa_all, spAll, _ = lava_stats(VA); sb_all, _, _ = lava_stats(VB)
    out['용암'] = dict(새용암칸=int(newlav.sum()), 새용암_흐르는것=int((flow[VA] & newlav).sum()), 새용암둘레_후=sa, 새용암둘레_전=sb, 상자전체_후=sa_all, 상자전체_전=sb_all)
    for nm_, m in (('옆으로퍼질칸_자리예', spA), ('용암아래빈칸_자리예', baA)):
        if m.any():
            yy, zz2, xx2 = np.nonzero(m); out['용암'][nm_] = [[int(x+bx0), int(y+y0), int(z+bz0)] for y, z, x in list(zip(yy, zz2, xx2))[:20]]
    if spAll.any():
        yy, zz2, xx2 = np.nonzero(spAll); out['용암']['상자전체_퍼질칸_자리예'] = [[int(x+bx0), int(y+y0), int(z+bz0)] for y, z, x in list(zip(yy, zz2, xx2))[:20]]
    # 줄기별 용암면(중심선 점의 맨 위 용암 Y)
    SJ = json.loads((QA/'06-4_설계.json').read_text(encoding='utf8'))
    topl = np.where(lav[VA].any(0), y0+VA.shape[0]-1-np.argmax(lav[VA][::-1], axis=0), -999)
    reach = {}
    for k, v in SJ['줄기'].items():
        seq = []; miss = 0
        for (x, z) in v['중심선']:
            ty = int(topl[z-bz0, x-bx0]) if (0 <= z-bz0 < topl.shape[0] and 0 <= x-bx0 < topl.shape[1]) else -999
            if ty == -999: miss += 1; continue
            if not seq or seq[-1] != ty: seq.append(ty)
        reach[k] = dict(용암면_순서=seq, 중심선점=len(v['중심선']), 용암없는점=miss, 설계용암면=v['용암면'])
    out['줄기'] = reach
    # 이어짐(2D, 8이웃): 저장 월드 용암
    lav2 = lav[VA].any(0); lab, n = nd.label(lav2, structure=np.ones((3, 3)))
    ids = sorted(set(lab[newlav.any(0)].tolist()))
    out['이어짐'] = dict(새용암이_든_덩어리=len(ids), 덩어리=[dict(칸=int((lab == i).sum()), 새칸=int(((lab == i) & newlav.any(0)).sum())) for i in ids])
    log('용암', out['용암'], out['이어짐'])
    # 5 불 붙는 블록(새 용암 3D 6칸)
    dist = nd.distance_transform_edt(~newlav)
    fz3 = (dist <= 6.0) & flam[VA]
    out['불'] = dict(새용암6칸안_불붙는블록=int(fz3.sum()), 전_같은자리=int(((dist <= 6.0) & flam[VB]).sum()))
    if fz3.any():
        yy, zz2, xx2 = np.nonzero(fz3); out['불']['자리예'] = [[int(x+bx0), int(y+y0), int(z+bz0), nm[VA[y, z, x]]] for y, z, x in list(zip(yy, zz2, xx2))[:20]]
    # 기존 용암(이은 웅덩이 포함) 6칸 안 불 붙는 블록(참고)
    dist2 = nd.distance_transform_edt(~lav[VA])
    out['불']['상자안_모든용암6칸안_불붙는블록'] = int(((dist2 <= 6.0) & flam[VA]).sum())
    log('불', out['불'])
    del dist, dist2
    # 4 물–용암 거리
    Aa = np.load(ED/'06-4_후판독.npz'); water = (Aa['fl'] > Aa['g']) & ~Aa['flv']
    WDa = nd.distance_transform_edt(~water)
    nl2 = np.zeros(water.shape, bool); nl2[bz0:bz1, bx0:bx1] = newlav.any(0)
    w3 = wat[VA].any(0); wd3 = nd.distance_transform_edt(~w3)
    out['물'] = dict(새용암_물까지_최소_가로=round(float(WDa[nl2].min()), 1), 새용암_물까지_최소_상자3D물기준=round(float(wd3[newlav.any(0)].min()), 1),
                    새용암_16칸안_칸=int((WDa[nl2] < 16).sum()))
    log('물', out['물'])
    # 6 각도·고리
    CX, CZ = 1072, 1104
    nz, nx = np.nonzero(nl2)
    ang = np.rad2deg(np.arctan2(nz-CZ, nx-CX)) % 360
    hist = np.bincount((ang//1).astype(int), minlength=360) > 0
    hh = np.r_[hist, hist]; best = cur = 0
    for v in hh:
        cur = cur+1 if v else 0; best = max(best, cur)
    gaps = []
    run = 0
    for i in range(360):
        if not hist[i]: run += 1
        elif run: gaps.append((i-run, run)); run = 0
    rad = np.hypot(nz-CZ, nx-CX)
    out['각도고리'] = dict(덮은각도_1도칸합=int(hist.sum()), 최장연속=int(min(best, 360)), 빈각도구간=[dict(시작=int(a), 폭=int(b)) for a, b in gaps if b < 300],
                       반지름_평균=round(float(rad.mean()), 1), 표준편차=round(float(rad.std()), 1), 고리지표_표준편차나누기평균=round(float(rad.std()/rad.mean()), 3))
    log('각도·고리', out['각도고리'])
    # 7 둑·전이 띠: 중심선 따라 재질 띠 바깥 끝 거리(양쪽)가 ±2 안에서 64칸 넘게 이어지는지
    Ba = np.array(json.loads((ED/'06-4_후이름.json').read_text(encoding='utf8'))['블록'])[Aa['gid']]
    Bb = np.array(json.loads((ED/'06-4_전이름.json').read_text(encoding='utf8'))['블록'])[np.load(ED/'06-4_전판독.npz')['gid']]
    newmat = (Ba != Bb) & np.isin(Ba, ['basalt', 'blackstone', 'tuff', 'magma_block', 'obsidian', 'smooth_basalt']) & ~nl2     # 이번에 윗면이 바뀐 둑·전이 재질만
    dch = D['DCH'].astype(np.float32)
    ring = {}
    for k in ('E', 'S', 'W', 'W2'):
        P = np.array(SJ['줄기'][k]['중심선'], float)
        wds = []
        for j in range(1, len(P)-1):
            t = P[j+1]-P[j-1]; t /= np.hypot(*t)+1e-9; nrm = np.array([-t[1], t[0]])
            side = []
            for sgn in (1, -1):
                e = 0
                for s_ in range(1, 22):
                    x, z = (P[j]+sgn*nrm*s_).round().astype(int)
                    if newmat[z, x]: e = s_
                side.append(e)
            wds.append(side)
        wds = np.array(wds)
        runs = []
        for sd in (0, 1):
            col = wds[:, sd]; best_ = 0
            for a in range(len(col)):
                lo = hi = col[a]; b = a
                while b < len(col) and max(hi, col[b])-min(lo, col[b]) <= 4:
                    lo = min(lo, col[b]); hi = max(hi, col[b]); b += 1
                best_ = max(best_, b-a)
            runs.append(best_*10)       # 중심선 점 간격 10칸
        ring[k] = dict(띠바깥끝거리_범위=[int(wds.min()), int(wds.max())], 평균=round(float(wds.mean()), 1), 같은폭_최장이어짐칸_양쪽=runs)
    out['둑전이띠'] = ring
    log('띠', ring)
    # 8 06-0 규칙 6 자동 검사(편집 둘레 +24, 잠금 FB 밖)
    from b61 import straight_cliffs, stamp_edges, flat_plates
    Ab = np.load(ED/'06-4_전판독.npz')
    sel = nd.binary_dilation(D['ZONE'], iterations=24) & ~K['FB']
    rule6 = {}
    for tag, S in (('전', Ab), ('후', Aa)):
        g = S['g'].astype(np.int32); fl = S['fl'].astype(np.int32)
        gs = np.where(S['flv'] & (fl > g), fl, g)
        cl = straight_cliffs(gs, sel, step=4, minlen=24); stt = stamp_edges(gs, sel, 1, 3, 12)
        rule6[tag] = dict(곧은절벽24=len(cl), 곧은절벽_자리예=[c for _, _, c in cl[:5]], 도장테두리12=len(stt), 도장24=sum(1 for a, _, _ in stt if a >= 24), 같은높이판9=int(flat_plates(gs, sel).sum()))
    out['규칙6_편집둘레'] = rule6
    log('규칙6', rule6)
    # 9 모음
    for nmj in ('06-4_후_뜬블록.json', '06-4_후_뜬블록_모두.json', '06-4_높이눈_후.json', '06-4_로더_표본.json'):
        p = QA/nmj
        if p.exists():
            j = json.loads(p.read_text(encoding='utf8'))
            out[nmj] = j.get('단계별칸', j) if 'tp' not in nmj else j
    (QA/'06-4_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    log('끝')
if __name__ == '__main__':
    main()
