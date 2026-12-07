"""15-1 맵 전체 검사 모으기(읽기만). Editing/15-1/전체_<태그>/ 타일 결과를 이어 붙여 E1–E9 를 세고 목록을 쓴다.
python -I -X utf8 15-1_분석.py <태그>
결과: QA/15-1/전체_<태그>_요약.json, QA/15-1/전체_<태그>_<종류>.json(좌표 목록), Editing/15-1/모자이크_<태그>.npz"""
import os, sys, json, glob, gzip, struct, collections, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
import b31_io as io, b94_lib as L
WS = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
N = 6000

def boxes():
    name, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
    out = []
    for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
        if 'box' not in e: continue
        d = e['box'][1]; g = lambda k: struct.unpack('>i', d[k][1])[0]
        out.append((min(g('x1'), g('x2')), max(g('x1'), g('x2')), min(g('z1'), g('z2')), max(g('z1'), g('z2')), g('y1'), g('y2')))
    return out

def extra_boxes():
    """기록 밖 15-0 설치분: 가운데 들·뼈·도적·삼각 자리 둘레(설치 json 의 x,z 와 넉넉한 반경)"""
    out = []
    try:
        for r in json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))['자리']:
            rad = 70 if '구멍' in r['자리'] else 45
            out.append((r['x']-rad, r['x']+rad, r['z']-rad, r['z']+rad, -64, 320, r['자리']))
    except Exception as e: print('가운데들 상자 못 읽음', e)
    out.append((2660, 2820, 1860, 2320, -64, 320, '거인 뼈'))
    out.append((4440, 4560, 2930, 3080, -64, 320, '도적 검문소'))
    return out

def mosaic(tag):
    f = WS/f'Editing/15-1/모자이크_{tag}.npz'
    if f.exists():
        d = np.load(f, allow_pickle=False); return {k: d[k] for k in d.files}
    D = WS/f'Editing/15-1/전체_{tag}'; M = {}; names = []; nid = {}; bn = []; bid = {}
    def g(n, tab, lst):
        if n not in tab: tab[n] = len(lst); lst.append(n)
        return tab[n]
    for p in sorted(D.glob('t_*.npz')):
        _, tx, tz = p.stem.split('_'); tx = int(tx); tz = int(tz); d = np.load(p)
        re = np.array([g(str(n), nid, names) for n in d['names']], np.int16); rb = np.array([g(str(n), bid, bn) for n in d['bnames']], np.int16)
        for k in d.files:
            if k in ('names', 'bnames'): continue
            a = d[k]
            if k == 'gbio': a = rb[a]
            if k not in M: M[k] = np.zeros((6144, 6144) if a.shape[0] == 256 else (1536, 1536), a.dtype)
            if k in ('top', 'ab', 'sf'): a = re[a]
            if a.shape[0] == 64: M[k][tz//4:tz//4+64, tx//4:tx//4+64] = a; continue     # 4칸 해상도 지도
            M[k][tz:tz+256, tx:tx+256] = a
    for k in list(M):
        M[k] = M[k][:N, :N] if M[k].shape[0] == 6144 else M[k][:N//4, :N//4]
    M['names'] = np.array(names); M['bnames'] = np.array(bn)
    np.savez_compressed(f, **M); return M

def main():
    tag = sys.argv[1]; D = WS/f'Editing/15-1/전체_{tag}'; QA = WS/'QA/15-1'; QA.mkdir(parents=True, exist_ok=True)
    M = mosaic(tag); nm = list(M['names']); I = {n: i for i, n in enumerate(nm)}
    ids = lambda *ns: [I[n] for n in ns if n in I]
    BX = boxes(); EX = extra_boxes()
    inbox = np.zeros((N, N), bool); inbox8 = np.zeros((N, N), bool)
    for b in BX + EX:
        x0, x1, z0, z1 = b[:4]; inbox[max(0, z0):z1+1, max(0, x0):x1+1] = True; inbox8[max(0, z0-8):z1+9, max(0, x0-8):x1+9] = True
    road = np.isin(M['top'], ids('dirt_path')) | np.isin(M['sf'], ids('dirt_path'))
    try:
        r15 = np.load(WS/'Editing/15-0/길/길칸.npz'); o = r15['origin']; R = r15['ROAD']; rz0, rx0 = int(o[1]), int(o[0])
        # 배열 방향: [z, x] 로 가정(3000×4800 = z×x)
        road[rz0:rz0+R.shape[0], rx0:rx0+R.shape[1]] |= R[:N-rz0, :N-rx0]
    except Exception as e: print('15-0 길칸 못 읽음', e)
    try:
        r14 = np.load(WS/'Editing/14-2/길칸.npz'); o = r14['origin']; R = r14['ROAD']; rz0, rx0 = int(o[1]), int(o[0])
        road[rz0:rz0+R.shape[0], rx0:rx0+R.shape[1]] |= R[:N-rz0, :N-rx0]
    except Exception as e: print('14-2 길칸 못 읽음', e)
    road2 = ndi.binary_dilation(road, iterations=3)
    art3 = ndi.binary_dilation(M['art'], iterations=3)
    S = {'타일': len(glob.glob(str(D/'t_*.json')))}
    # ---------- E1 E2 E3 E9 (3차원, 타일 json) ----------
    E1 = []; E2 = []; E3 = []; E9 = 0
    for p in sorted(D.glob('t_*.json')):
        d = json.load(open(p, encoding='utf8')); E1 += d.get('E1', []); E2 += d.get('E2', []); E3 += d.get('E3', []); E9 += d.get('E9', 0)
    def where(e):
        x, z = e['x'], e['z']
        if not (0 <= x < N and 0 <= z < N): return '맵 밖'
        if inbox[z, x]: return '건물·설치 상자 안'
        if art3[z, x]: return '인공 3칸 안'
        return '자연'
    def kind1(e):
        c = e['comp']; ks = set(c)
        if ks <= {'leaf'}: return '잎만'
        if ks <= {'leaf', 'log'}: return '나무(줄기 포함)'
        if ks <= {'plant'}: return '풀·꽃만'
        if ks <= {'fluid'}: return '물만'
        if 'art' in ks: return '인공 포함'
        return '땅·돌'
    for e in E1: e['곳'] = where(e); e['종류'] = kind1(e)
    for e in E2: e['곳'] = where(e)
    for e in E3: e['곳'] = where(e)
    S['E1'] = {'무리': len(E1), '칸': sum(e['n'] for e in E1), '곳×종류': {f'{a}|{b}': c for (a, b), c in collections.Counter((e['곳'], e['종류']) for e in E1).most_common()},
               '크기': {k: v for k, v in sorted(collections.Counter('1' if e['n'] == 1 else ('2-9' if e['n'] < 10 else ('10-200' if e['n'] <= 200 else '201+')) for e in E1).items())}}
    S['E2'] = {'무리': len(E2), '칸': sum(e['n'] for e in E2), '곳': dict(collections.Counter(e['곳'] for e in E2)), '아래가 빔 칸': sum(e['down'] for e in E2), '원천 칸': sum(e['src'] for e in E2),
               '유체': dict(collections.Counter(e['blk'] for e in E2))}
    S['E3'] = {'무리': len(E3), '칸': sum(e['n'] for e in E3), '곳': dict(collections.Counter(e['곳'] for e in E3)), '블록': dict(collections.Counter(e['blk'] for e in E3))}
    S['E9_Y319닿은열'] = E9
    json.dump(E1, open(QA/f'전체_{tag}_E1.json', 'w', encoding='utf8'), ensure_ascii=False)
    json.dump(E2, open(QA/f'전체_{tag}_E2.json', 'w', encoding='utf8'), ensure_ascii=False)
    json.dump(E3, open(QA/f'전체_{tag}_E3.json', 'w', encoding='utf8'), ensure_ascii=False)
    # ---------- E4 1칸 구멍·돌출 (12-21 기준: 5×5 둘레 면 맞춤 잔차 ≤0.6, 가운데 잔차 ≥0.9, 깊이 ≤2) ----------
    H = M['hg'].astype(np.float32); valid = M['have'] & (M['hg'] > -60)
    fluidcol = M['hf'] >= M['hg']
    ring = [(dx, dz) for dx in range(-2, 3) for dz in range(-2, 3) if max(abs(dx), abs(dz)) == 2]
    inner = [(dx, dz) for dx in range(-1, 2) for dz in range(-1, 2) if (dx, dz) != (0, 0)]
    sh = lambda a, dx, dz: np.roll(np.roll(a, -dz, 0), -dx, 1)
    a0 = sum(sh(H, dx, dz) for dx, dz in ring)/16.0
    bx = sum(dx*sh(H, dx, dz) for dx, dz in ring)/44.0; bz = sum(dz*sh(H, dx, dz) for dx, dz in ring)/44.0
    rres = sum(np.abs(sh(H, dx, dz)-(a0+bx*dx+bz*dz)) for dx, dz in ring)/16.0
    ires = np.max([np.abs(sh(H, dx, dz)-(a0+bx*dx+bz*dz)) for dx, dz in inner], axis=0)
    c = H-a0
    tree1 = ndi.binary_dilation(M['tree'], iterations=1)
    nearfl = ndi.binary_dilation(fluidcol, iterations=2)
    bad = ~valid | inbox8 | art3 | road2 | tree1 | nearfl | (M['gap'] > 0)
    bad[:2] = bad[-2:] = True; bad[:, :2] = bad[:, -2:] = True
    hole = (c <= -0.9) & (c >= -2.5) & (rres <= 0.6) & (ires < 0.6) & ~bad
    bump = (c >= 0.9) & (c <= 2.5) & (rres <= 0.6) & (ires < 0.6) & ~bad
    E4 = []
    for kind, m in (('구멍', hole), ('돌출', bump)):
        zz, xx = np.nonzero(m)
        for z, x in zip(zz, xx):
            E4.append(dict(종류=kind, x=int(x), z=int(z), y=int(M['hg'][z, x]), 목표=int(round(float(a0[z, x]))), 지표=nm[M['top'][z, x]], 위=nm[M['ab'][z, x]]))
    S['E4'] = {'구멍': int(hole.sum()), '돌출': int(bump.sum()), '지표': dict(collections.Counter(e['지표'] for e in E4).most_common(12))}
    json.dump(E4, open(QA/f'전체_{tag}_E4.json', 'w', encoding='utf8'), ensure_ascii=False)
    # ---------- E5 잔디 위 반점 (경사<0.3, 물가 12칸 밖, 둘레 잔디 85%↑) ----------
    grass = np.isin(M['top'], ids('grass_block'))
    gz, gx = np.gradient(ndi.uniform_filter(H, 5)); slope = np.hypot(gz, gx)
    water12 = ndi.binary_dilation(fluidcol, iterations=12)
    spot_mat = ids('dirt', 'coarse_dirt', 'gravel', 'sand', 'rooted_dirt', 'red_sand')
    sp = np.isin(M['top'], spot_mat) & valid & ~fluidcol & ~M['snowtop']
    lab, n = ndi.label(sp, np.ones((3, 3), bool)); E5 = []
    if n:
        idx = np.arange(1, n+1); area = ndi.sum(sp, lab, idx).astype(int); sl = ndi.find_objects(lab)
        for lb in np.nonzero(area <= 19)[0]+1:
            s = sl[lb-1]; z0, z1, x0, x1 = max(0, s[0].start-3), s[0].stop+3, max(0, s[1].start-3), s[1].stop+3
            mm = lab[z0:z1, x0:x1] == lb; rg = ndi.binary_dilation(mm, iterations=2) & ~mm
            if not rg.any() or grass[z0:z1, x0:x1][rg].mean() < 0.85: continue
            if slope[z0:z1, x0:x1][mm].mean() >= 0.3 or water12[z0:z1, x0:x1][mm].any() or bad[z0:z1, x0:x1][mm].any(): continue
            if M['tree'][z0:z1, x0:x1][ndi.binary_dilation(mm, iterations=1)].any(): continue   # 나무 밑동 둘레(흙 노출 자연)
            zz, xx = np.nonzero(mm)
            E5.append(dict(x=int(x0+xx[0]), z=int(z0+zz[0]), y=int(M['hg'][z0+zz[0], x0+xx[0]]), n=int(mm.sum()), 재질=nm[M['top'][z0+zz[0], x0+xx[0]]],
                           칸=[[int(x0+a), int(z0+b), int(M['hg'][z0+b, x0+a])] for b, a in zip(zz, xx)]))
    S['E5'] = {'반점': len(E5), '칸': sum(e['n'] for e in E5), '재질': dict(collections.Counter(e['재질'] for e in E5))}
    json.dump(E5, open(QA/f'전체_{tag}_E5.json', 'w', encoding='utf8'), ensure_ascii=False)
    # ---------- E8 바이옴 눈비 불일치 (4칸 해상도) ----------
    snowtop4 = M['snowtop'][1::4, 1::4]
    green = np.isin(M['sf'], ids('grass_block', 'short_grass', 'tall_grass', 'fern', 'oak_leaves', 'dark_oak_leaves', 'jungle_leaves', 'acacia_leaves', 'mangrove_leaves', 'azalea_leaves', 'flowering_azalea_leaves', 'moss_block', 'moss_carpet', 'bush', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy'))[1::4, 1::4]
    v4 = valid[1::4, 1::4]
    hisn = M['hisnow'] & v4 & ~snowtop4
    S['E8'] = {'눈 안 쌓인 땅 위 어딘가에서 눈(4칸 열)': int(hisn.sum()), '그중 풀·잎 위': int((hisn & green).sum()),
               '눈 바닥인데 지면 바이옴 비(4칸 열)': int((snowtop4 & M['rain_g'] & v4).sum())}
    E8 = []
    for kind, m in (('높이 눈(풀·잎 위)', hisn & green), ('눈 바닥 비', snowtop4 & M['rain_g'] & v4)):
        lab, n = ndi.label(m, np.ones((3, 3)))
        for i, s in enumerate(ndi.find_objects(lab), 1):
            mm = lab[s] == i; zz, xx = np.nonzero(mm); z4, x4 = s[0].start+zz[0], s[1].start+xx[0]
            E8.append(dict(종류=kind, x=int(x4*4+1), z=int(z4*4+1), 열4=int(mm.sum()), 바이옴=str(M['bnames'][M['gbio'][z4, x4]])))
    S['E8_무리'] = dict(collections.Counter(e['종류'] for e in E8))
    S['E8_바이옴'] = {f"{a}|{b}": c for (a, b), c in collections.Counter((e['종류'], e['바이옴']) for e in E8).most_common(12)}
    json.dump(E8, open(QA/f'전체_{tag}_E8.json', 'w', encoding='utf8'), ensure_ascii=False)
    json.dump(S, open(QA/f'전체_{tag}_요약.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps(S, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
