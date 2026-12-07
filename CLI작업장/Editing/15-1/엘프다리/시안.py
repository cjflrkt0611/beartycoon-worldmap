"""15-1 엘프 통나무 다리 시안(정본 읽기만). 그림 + plan json + 판독 수치.
python -I -X utf8 시안.py"""
import sys, json, random
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 그림도구 as G  # noqa: E402

PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-1')
d = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-0\길\길칸.npz')  # 배열 [z, x], origin = [x0, z0]
OX, OZ = (int(v) for v in d['origin']); ROAD = d['ROAD']; RH = d['RH']
road = lambda x, z: bool(ROAD[z-OZ, x-OX])
REP = {}


def save_plan(S, name):
    p = S.plan()
    (HERE/f'plan_{name}.json').write_text(json.dumps(p, ensure_ascii=False, indent=0), encoding='utf-8')
    return len(p)


def check_head(S, cells, need=2):
    """시안 발판 위 need칸이 비었는지(시안 칸 포함)."""
    bad = []
    for (x, y, z) in cells:
        for k in range(1, need+1):
            n = S.nm(x, y+k, z)
            if n not in G.AIRS and n not in G.SOFT and n != 'lantern' and 'fence' not in n: bad.append((x, y+k, z, n))
    return bad


# ---------------- 1. 분기 여울 ----------------
def site1(variant):
    S = G.Site(1678, 3404, 1720, 3438)
    W = 66  # 수면 블록 높이(판독)
    cxs = {3415: 1698, 3416: 1698, 3417: 1698, 3418: 1698, 3419: 1698, 3420: 1697, 3421: 1697, 3422: 1697,
           3423: 1696, 3424: 1696, 3425: 1696, 3426: 1696, 3427: 1696}
    wet = lambda x, z: S.world_key(x, W, z).startswith('minecraft:water') and S.world_key(x, W+1, z) in ('minecraft:air',)
    rows = [z for z in sorted(cxs) if any(wet(cxs[z]+i, z) for i in (-1, 0, 1))]
    zs, ze = rows[0], rows[-1]
    info = dict(물줄=f'z{zs}–{ze}', 물폭=ze-zs+1, 수면블록Y=W)
    rnd = random.Random(15011)
    walk = []
    if variant == 'A':
        # 통나무 세 줄(짙은 참나무 둘 + 가문비 하나), 양 끝 계단, 동쪽 덧댄 통나무(길이 짧게), 이끼 몇 칸
        for z in range(zs, ze+1):
            c = cxs[z]
            for i, m in ((-1, 'dark_oak_log'), (0, 'dark_oak_log'), (1, 'spruce_log')):
                if i == -1 and z in (zs+2, zs+3): m = 'stripped_dark_oak_log'   # 껍질 벗겨진 토막
                S.set(c+i, W+1, z, f'{m}[axis=z]'); walk.append((c+i, W+1, z))
        for z, f in ((zs-1, 'south'), (ze+1, 'north')):
            c = cxs[z]
            for i in (-1, 0, 1):
                assert not wet(c+i, z), ('계단 자리가 물', c+i, z)
                S.set(c+i, W+1, z, f'dark_oak_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]'); walk.append((c+i, W+1, z))
        # 동쪽 덧댄 굵은 통나무(가운데 4칸만, 굵기 변화)
        for z in range(zs+1, ze-1):
            S.set(cxs[z]+2, W+1, z, 'dark_oak_log[axis=z]')
        # 이끼 깔개 3칸(무작위, 한쪽 치우침)
        for z in rnd.sample(range(zs, ze+1), 3):
            S.set(cxs[z]-1, W+2, z, 'moss_carpet')
        # 랜턴 기둥 둘: 북쪽 끝 동쪽, 남쪽 끝 서쪽(엇갈림)
        for (x, z) in ((cxs[zs-1]+2, zs-1), (cxs[ze+1]-2, ze+1)):
            assert not wet(x, z)
            y0 = S.top(x, z, W+3)[0]
            S.set(x, y0+1, z, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
            S.set(x, y0+2, z, 'lantern[hanging=false,waterlogged=false]')
        desc = '통나무 세 줄(짙은 참나무 2 + 가문비 1)을 물 위 Y67에 눕힘, 양 끝 짙은 참나무 계단, 동쪽에 짧은 덧댄 통나무, 이끼 깔개, 엇갈린 랜턴 기둥 둘'
    else:
        # B: 판자 반블록 발판(폭 3) + 양옆 통나무 보 + 울타리 난간(틈 있음) + 끝 랜턴
        for z in range(zs-1, ze+2):
            c = cxs[z]
            for i in (-1, 0, 1):
                S.set(c+i, W+1, z, 'spruce_slab[type=bottom,waterlogged=false]'); walk.append((c+i, W+1, z))
            for i, m in ((-2, 'dark_oak_log'), (2, 'dark_oak_log' if z % 4 else 'spruce_log')):
                S.set(c+i, W+1, z, f'{m}[axis=z]')
        gaps = {zs+1, ze-1}
        for z in range(zs-1, ze+2):
            c = cxs[z]
            for i in (-2, 2):
                if i == 2 and z in gaps: continue
                if i == -2 and z == zs+3: continue
                S.set(c+i, W+2, z, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
        S.set(cxs[zs-1]+2, W+3, zs-1, 'lantern[hanging=false,waterlogged=false]')
        S.set(cxs[ze+1]-2, W+3, ze+1, 'lantern[hanging=false,waterlogged=false]')
        # 울타리 이음 계산
        fix_fences(S)
        desc = '가문비 반블록 발판 폭 3(길보다 반 칸 높음), 양옆 짙은 참나무 보(통나무, 꺾임 따라 굽음), 울타리 난간(틈 둘), 끝 랜턴 둘'
    nplan = save_plan(S, f'1_{variant}')
    head = check_head(S, walk)
    # 물길: Y66 물 칸이 그대로인지
    wet_changed = sum(1 for (x, y, z) in S.over if y <= W and S.world_key(x, y, z).startswith('minecraft:water'))
    out = PV/f'엘프다리_1_{variant}.png'
    G.sheet(S, (1682, 3406, 1714, 3434), 60, 72, f'1 분기 여울 — 시안 {variant}',
            [desc, f'물 위 길이 {ze-zs+1}칸(z{zs}–{ze}), 수면 Y66(물 1칸 깊이), 길 높이 Y66 흙길(발 Y67). 바뀔 칸 {nplan}',
             '물 칸(Y66 이하)은 건드리지 않음: 다리 바닥은 물 위 Y67'], out, road=road, view=['sw', 'ne'], a=22, irect=(1688, 3410, 1708, 3431))
    REP[f'1_{variant}'] = dict(info, 칸=nplan, 머리위막힘=head, 물칸변경=wet_changed, 그림=str(out))


def fix_fences(S):
    for (x, y, z), st in list(S.over.items()):
        if 'fence[' not in st: continue
        p = {}
        for dname, dx, dz in (('east', 1, 0), ('west', -1, 0), ('south', 0, 1), ('north', 0, -1)):
            n = S.nm(x+dx, y, z+dz)
            p[dname] = 'true' if ('fence' in n or (n not in G.AIRS and n not in G.SOFT and 'lantern' not in n and n != 'water' and '_slab' not in n)) else 'false'
        name = st.split('[')[0]
        S.over[(x, y, z)] = name+'['+','.join(f'{k}={p[k]}' for k in ('east', 'north', 'south'))+',waterlogged=false,west='+p['west']+']'


# ---------------- 2. 고리길 밑 굴 ----------------
def site2():
    S = G.Site(1660, 3344, 1700, 3380)
    # 굴 판독: z3359–3369에서 물 위 빈칸 + 지붕
    tun = {}
    for z in range(3356, 3373):
        for x in range(1670, 1692):
            if S.world_key(x, 66, z).startswith('minecraft:water'):
                ys = [y for y in range(67, 80) if S.nm(x, y, z) not in G.AIRS]
                if ys and ys[0] > 70: tun[(x, z)] = (ys[0], max(y for y in range(67, 80) if S.nm(x, y, z) not in G.AIRS))
    zr = sorted({z for (x, z) in tun}); zn, zsouth = zr[0], zr[-1]
    xn = sorted(x for (x, z) in tun if z == zn); xsouth = sorted(x for (x, z) in tun if z == zsouth)
    roof_n = min(tun[(x, zn)][0] for x in xn); roof_s = min(tun[(x, zsouth)][0] for x in xsouth)
    info = dict(굴_z=f'{zn}–{zsouth}', 굴길이=zsouth-zn+1, 북입구x=f'{xn[0]}–{xn[-1]}', 남입구x=f'{xsouth[0]}–{xsouth[-1]}',
                북지붕밑Y=roof_n, 남지붕밑Y=roof_s, 지붕두께=f'{tun[(xn[0], zn)][1]-tun[(xn[0], zn)][0]+1}')
    # 시안 A: 입구 두 곳에 통나무 테(인방 + 양옆 기둥), 북쪽 길 가장자리 울타리 난간 + 랜턴
    for zz, xs_, ry in ((zn, xn, roof_n), (zsouth, xsouth, roof_s)):
        for x in xs_:
            if S.nm(x, ry-1, zz) in G.AIRS: S.set(x, ry-1, zz, 'dark_oak_log[axis=x]')
        for x in (xs_[0]-1, xs_[-1]+1):
            for y in range(67, ry):
                n = S.nm(x, y, zz)
                if n == 'water': continue
                S.set(x, y, zz, 'dark_oak_log[axis=y]')
    # 북쪽 입구 위 길 가장자리 난간(합류부 서쪽 2칸은 비움)
    for x in xn+[xn[-1]+1]:
        y = S.top(x, zn, 90)[0]
        S.set(x, y+1, zn, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
    xl = xn[-1]+1; yl = S.top(xl, zn, 90)[0]
    S.set(xl, yl+1, zn, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
    S.set(xl, yl+2, zn, 'lantern[hanging=false,waterlogged=false]')
    fix_fences(S)
    nplan = save_plan(S, '2_A')
    wet_changed = sum(1 for (x, y, z) in S.over if S.world_key(x, y, z).startswith('minecraft:water'))
    # 굴 안 머리 위: 물 위 빈칸 수(가운데)
    out = PV/'엘프다리_2_A.png'
    G.sheet(S, (1664, 3348, 1696, 3376), 60, 80, '2 고리길 밑 굴 — 지금 길이 흙 지붕 위로 이미 이어짐 · 시안 A(입구 통나무 테 + 난간)',
            [f'굴 z{zn}–{zsouth}(길이 {zsouth-zn+1}), 물 Y65–66, 굴 안 빈칸 Y67–{roof_n-1}, 지붕 흙 2칸(Y75–76) 위에 R8 흙길(발 Y77)',
             f'시안 A: 두 입구에 짙은 참나무 인방·기둥(지붕 밑, 물 칸 안 건드림), 북쪽 입구 위 길 가장자리 울타리 + 랜턴. 바뀔 칸 {nplan}'],
            out, road=road, view=['nw', 'se'], a=17, irect=(1668, 3350, 1694, 3376))
    REP['2_A'] = dict(info, 칸=nplan, 물칸변경=wet_changed, 그림=str(out))


# ---------------- 3·4·5 지금 모습(다리 이미 있음/이어짐) ----------------
def now(site, rect, ylo, yhi, title, lines, view='se'):
    S = G.Site(*rect)
    out = PV/f'엘프다리_{site}_지금.png'
    G.sheet(S, rect, ylo, yhi, title, lines, out, road=road, view=view)
    REP[f'{site}_지금'] = dict(그림=str(out))
    return S


if __name__ == '__main__':
    site1('A'); site1('B'); site2()
    S3 = now(3, (1776, 3784, 1812, 3816), 58, 76, '3 해자 통로 북 — 지금 모습(석조 통로가 이미 있음)',
             ['R8 길 끝(z3792, 자갈 둑 Y66)에서 자갈 둑을 따라 남쪽으로 걸어 제단 돌벽돌 바닥(Y67)에 바로 닿음',
              '돌벽돌 바닥(z3809–3811) 밑으로 해자 물(Y65–66)이 그대로 흐름 = 설정집의 석조 다리. 통나무 다리 불필요'])
    S5 = now(5, (1772, 3886, 1806, 3916), 58, 76, '5 해자 통로 남 — 지금 모습(석조 통로가 이미 있음)',
             ['제단 돌벽돌 바닥(Y67)에서 남쪽 땅(Y66)으로 바로 이어짐. 서쪽은 강, 동쪽은 해자 물길',
              '새 길(R8)은 여기까지 오지 않음. 통나무 다리 불필요'])
    S4 = now(4, (1528, 3940, 1564, 3972), 60, 76, '4 길 굽이 밑 굴 — 지금 모습(흙 지붕 다리로 이미 이어짐)',
             ['강(폭 약 10, 물 Y64–66)이 z3951–3961 흙 지붕(풀·흙 2칸, 윗면 Y69–70) 밑 굴로 지남',
              '지붕 위는 풀밭이고 흙길이 없음(새 노선에서 295칸). 걸어서 건널 수 있어 통나무 다리 불필요'])
    # 3·5 판독 수치
    def colstr(S, x, z, y0, y1): return [f'{y}:{S.world_key(x, y, z).split("[")[0][10:]}' for y in range(y1, y0-1, -1)]
    REP['3_판독'] = {f'{x},{z}': colstr(S3, x, z, 64, 68) for (x, z) in ((1792, 3792), (1797, 3807), (1797, 3809), (1797, 3811))}
    REP['5_판독'] = {f'{x},{z}': colstr(S5, x, z, 64, 68) for (x, z) in ((1788, 3901), (1788, 3902), (1788, 3904), (1792, 3903))}
    REP['4_판독'] = {f'{x},{z}': colstr(S4, x, z, 63, 71) for (x, z) in ((1545, 3951), (1545, 3956), (1545, 3961))}
    (HERE/'판독.json').write_text(json.dumps(REP, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(REP, ensure_ascii=False, indent=1))
