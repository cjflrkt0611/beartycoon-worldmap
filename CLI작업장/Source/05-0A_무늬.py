"""05-0A 인위적 무늬 목록(읽기만, 전체 맵): b50_검사 의 검사를 250×250 칸 타일마다 돌려 점수를 매기고 목록·지도를 만든다.
지면 재질은 판독 지면(수관 아래 실제 지면, 잎·줄기 제외)의 묶음 GRP. 물·길·구조물은 검사 밖.
바이옴 배치는 4칸 격자에서 곧은 경계 64블록↑, 28×28 미만 섬.
출력: QA/05-0A_무늬목록.json, Editing/05-0A_무늬.npz, Preview/05-0A_무늬목록_지도.png
실행: python -I Source/05-0A_무늬.py"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from multiprocessing import Pool
from b50_공통 import *
import b50_검사 as K
T = 250
def prep():
    S, names, bnames = load_read()
    g = S['g'].astype(np.int32); gid = S['gid'].astype(np.int32); cov = S['cov'].astype(np.int32); fl = S['fl']; bio = S['bio']
    ph = phys_map(gid, cov, names)
    land = (g > -64) & (fl <= g)
    m = land & (ph > 0)
    return g, ph, m, bio, bnames
def tile(args):
    tz, tx = args
    d = np.load(ED/'_05-0A_무늬임시.npz'); g = d['g']; ph = d['ph']; m = d['m']
    sl = (slice(tz*T, tz*T+T), slice(tx*T, tx*T+T))
    c = ph[sl]; mm = m[sl]; gg = g[sl]
    r = dict(tx=tx, tz=tz, x=tx*T, z=tz*T, 육지=int(mm.sum()))
    if mm.sum() < T*T*0.2: return r
    n0, n1, lst, _ = K.lines_all(c, mm)
    r['직선16'] = n0; r['직선32_1'] = n1; r['직선_최장'] = max([l['길이'] for l in lst], default=0)
    r['직선목록'] = [dict(l, x=l['x']+tx*T, z=l['z']+tz*T, x1=l['x1']+tx*T, z1=l['z1']+tz*T) for l in sorted(lst, key=lambda q: -q['길이'])[:5]]
    bl = K.blobs(c, mm); r['도형'] = [dict(b, x=b['x']+tx*T, z=b['z']+tz*T) for b in bl]
    r['격자4'] = round(K.grid4(c, mm, tx*T, tz*T), 2)
    vals, cnts = np.unique(c[mm], return_counts=True); dom = vals[np.argmax(cnts)]
    f = ((c != dom) & mm).astype(np.float32)
    r['주재질'] = K.GRPN.get(int(dom), '?'); r['다른재질비율'] = round(float(f[mm].mean()), 3)
    if 0.03 < f[mm].mean() < 0.97:
        nw, fr, hits = K.mirror(f, mm); r['거울창'] = nw; r['거울0.8'] = round(fr, 3); r['거울목록'] = [(x+tx*T, z+tz*T, v) for x, z, v in hits[:8]]
        nr, rr, rh = K.repeat(f, mm); r['반복창'] = nr; r['반복'] = round(rr, 3); r['반복목록'] = [(x+tx*T, z+tz*T, v) for x, z, v in rh[:5]]
    bd = K.bands(c, gg, mm); r['띠'] = [dict(b, x=b['x']+tx*T, z=b['z']+tz*T) for b in bd]
    ns, ni, _ = K.specks(c, mm); r['반점50'] = ns; r['외딴600'] = ni
    return r
def main():
    t0 = time.time()
    g, ph, m, bio, bnames = prep()
    np.savez(ED/'_05-0A_무늬임시.npz', g=g, ph=ph, m=m)
    # 자연 대조: 같은 비율의 매끄러운 노이즈 덩어리(sym4 방식)
    rng = np.random.default_rng(3); n = ndi.gaussian_filter(rng.standard_normal((1000, 1000)), 3)
    ctrl = (n > np.quantile(n, 0.7)).astype(np.float32)
    cw, cf, _ = K.mirror(ctrl); cr, crr, _ = K.repeat(ctrl)
    jobs = [(tz, tx) for tz in range(24) for tx in range(24)]
    with Pool(8) as p: res = p.map(tile, jobs)
    (ED/'_05-0A_무늬임시.npz').unlink()
    # 바이옴 배치(4칸 격자)
    b4 = bio[2::4, 2::4].astype(np.int32); land4 = m[2::4, 2::4] | (g[2::4, 2::4] > -64)
    nl, bl, _ = K.biome_lines(b4, land4, L=16, tol=0)
    isl = K.biome_islands(b4, land4)
    for b in bl:
        for k in ('x', 'z', 'x1', 'z1'): b[k] *= 4
        b['길이'] *= 4
    for i in isl: i['바이옴'] = bnames[i['바이옴']]
    # 타일 판정
    flag = []
    # 실제 지면 재질은 길쭉한 띠·사면 경계 때문에 자연 노이즈 대조(0.1%)보다 거울 상관이 늘 높다(타일 중앙 약 7%).
    # 그래서 전체 맵 목록은 상대 기준: 육지 50%↑ 타일 중 상위 10%(거울 20%↑·창 40↑, 반복 60%↑·창 10↑)만 표시.
    for r in res:
        why = []
        big = r['육지'] >= T*T*0.5
        if r.get('직선16', 0) + r.get('직선32_1', 0) >= 3: why.append(f"곧은 경계 {r['직선16']}+{r['직선32_1']}")
        if len(r.get('도형', [])) >= 1: why.append(f"둥근 도형 {len(r['도형'])}")
        if r.get('격자4', 1) > 1.3: why.append(f"4칸 격자 {r['격자4']}")
        if big and r.get('거울창', 0) >= 40 and r.get('거울0.8', 0) >= 0.2: why.append(f"거울 대칭 {r['거울0.8']:.1%}")
        if big and r.get('반복창', 0) >= 10 and r.get('반복', 0) >= 0.6: why.append(f"반복 {r['반복']:.1%}")
        if len(r.get('띠', [])) >= 1: why.append(f"등고선 띠 {len(r['띠'])}")
        r['판정'] = why
        if why: flag.append(r)
    out = dict(설명='250×250 타일, 지면 재질(수관 아래 실제 지면) 기준', 자연대조=dict(거울창=cw, 거울0_8=round(cf, 4), 반복창=cr, 반복=round(crr, 4)),
               타일수=len(res), 표시타일=len(flag), 바이옴_직선64=nl, 바이옴_직선목록=sorted(bl, key=lambda q: -q['길이'])[:60], 바이옴_섬28=len(isl),
               바이옴_섬목록=sorted(isl, key=lambda q: q['칸'])[:80], 타일=[{k: v for k, v in r.items()} for r in res])
    (QA/'05-0A_무늬목록.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf8')
    print('자연 대조 거울', cw, f'{cf:.2%}', '반복', cr, f'{crr:.2%}', '| 표시 타일', len(flag), '| 바이옴 직선64', nl, '섬', len(isl), f'{time.time()-t0:.0f}s')
    for r in sorted(flag, key=lambda q: -len(q['판정']))[:60]:
        print(r['x'], r['z'], r.get('주재질'), r['판정'])
if __name__ == '__main__':
    main()
