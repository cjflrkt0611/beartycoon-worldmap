"""독립 검토 a8: 바위 둘레 대비 높이, 골 바닥 칠의 줄 이어짐, 벼랑 마루 뒤 둑(구멍 쪽 거꾸로 오르막) 전후, 2칸 곧은 턱 자리, 두 칸 식물 반쪽 가능 열. 읽기만."""
import os, json, collections, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
out = {}
def steps(H, k):
    a = np.pad(np.abs(np.diff(H, axis=0)) >= k, ((0, 1), (0, 0))); b = np.pad(np.abs(np.diff(H, axis=1)) >= k, ((0, 0), (0, 1))); return a | b
for r in ('빈1', '빈2'):
    s = np.load(os.path.join(UP, r, '설계.npz')); G = s['G'].astype(int); N = s['NEW'].astype(int); W = s['WLV']; RK = s['ROCKM']; BED = s['BED']; CDN = s['CDN']
    BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = G.shape; ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
    o = {}
    # 바위: 덩이별 둘레(밖 2–4칸 고리) 새 땅 중앙값 대비 꼭대기 높이, 짧은 변 폭
    lb, n = nd.label(RK); rk = []
    for i in range(1, n+1):
        m = lb == i; ring = nd.binary_dilation(m, iterations=4) & ~nd.binary_dilation(m, iterations=1) & ~RK
        h = int(N[m].max()-np.median(N[ring])); zz_, xx_ = np.nonzero(m)
        # 짧은 변: 주축 직각 폭
        X = np.c_[xx_, zz_].astype(float); X -= X.mean(0); ev = np.linalg.eigvalsh(np.cov(X.T)) if len(X) > 2 else np.array([1, 1])
        short = 4*np.sqrt(max(ev[0], 0.25)); long_ = 4*np.sqrt(max(ev[1], 0.25))
        rk.append(dict(x=int(BX0+xx_.mean()), z=int(BZ0+zz_.mean()), 칸=int(m.sum()), 둘레대비높이=h, 짧은폭=round(float(short), 1), 긴폭=round(float(long_), 1), 높이나누기짧은폭=round(h/short, 2)))
    o['바위'] = rk; o['바위_높이≥짧은폭'] = [q for q in rk if q['높이나누기짧은폭'] >= 1]
    o['바위_둘레대비높이분포'] = sorted(collections.Counter(q['둘레대비높이'] for q in rk).items())
    # 두 칸 식물 반쪽 위험: 1칸만 올린 열 수(그 위 g+2에 큰 고사리·큰 풀 윗동이 있으면 남음)
    o['1칸올린열'] = int(((N-G) == 1).sum())
    if r == '빈1' and BED.any():
        # 골 바닥 칠: 중심선 따라(골바닥 BED 뼈대) 자갈·거친흙이 이어지는 길이(2칸 틈 허용)
        Np = np.pad(N, 1, mode='edge'); steep = np.maximum(np.abs(Np[2:, 1:-1]-Np[:-2, 1:-1]), np.abs(Np[1:-1, 2:]-Np[1:-1, :-2]))
        bed = BED & (steep <= 3); paint = bed & (CDN > -0.2)
        # BED 폭 방향으로 하나라도 칠이면 그 자리 '칠' (BED를 3칸 넓힌 줄 위에서 길이 방향 이음)
        pc = nd.binary_dilation(paint, np.ones((3, 3), bool)) & nd.binary_dilation(BED, np.ones((3, 3), bool))
        cl = nd.binary_closing(pc, np.ones((5, 5), bool))     # 2칸 틈은 붙여 봄
        lb2, n2 = nd.label(cl, np.ones((3, 3), bool)); ln = []
        for i in range(1, n2+1):
            zz_, xx_ = np.nonzero(lb2 == i)
            if len(zz_) < 10: continue
            X = np.c_[xx_, zz_].astype(float); X -= X.mean(0); ev, evc = np.linalg.eigh(np.cov(X.T)); p = X@evc[:, 1]
            ln.append(int(p.ptp()) if hasattr(p, 'ptp') else int(np.ptp(p)))
        o['골칠_이어진줄길이(2칸틈붙임)_상위'] = sorted(ln, reverse=True)[:8]
        o['골바닥중_칠비율'] = round(float(paint.sum()/max(bed.sum(), 1)), 2)
        # 벼랑 둑: 구멍 쪽 땅이 구멍에서 멀어질수록 오르는 칸(반지름 방향 기울기>0.15) 전후
        rr = np.hypot(XX-3230, ZZ-2324); ux, uz = (XX-3230)/np.maximum(rr, 1), (ZZ-2324)/np.maximum(rr, 1)
        def outward_rise(H):
            Hs = nd.uniform_filter(H.astype(float), 5); gz, gx = np.gradient(Hs); return gx*ux+gz*uz
        th = np.degrees(np.arctan2(ZZ-2324, XX-3230)); zone = (rr > 60) & (rr < 260) & (th > -40) & (th < 100)
        r0, r1 = outward_rise(G), outward_rise(N)
        o['구멍쪽_바깥으로오르는칸(기울기>0.15)_전'] = int((zone & (r0 > 0.15)).sum()); o['후'] = int((zone & (r1 > 0.15)).sum())
        o['그중_새로생김'] = int((zone & (r1 > 0.15) & (r0 <= 0.15)).sum())
        # 둑 높이: 각도마다 벼랑 마루(올림 최대 자리)에서 구멍 쪽 60칸 안 최저와의 차
        D = N-G; tab = []
        for a in range(-35, 96, 5):
            m = zone & (th >= a) & (th < a+5)
            if not m.any(): continue
            zz_, xx_ = np.nonzero(m & (D == D[m].max()))
            if not len(zz_): continue
            cr = rr[zz_[0], xx_[0]]; crest = N[zz_[0], xx_[0]]
            inner = m & (rr < cr) & (rr > cr-60)
            tab.append((a, int(cr), int(D[m].max()), int(crest), int(crest-N[inner].min()) if inner.any() else 0, int(G[zz_[0], xx_[0]]-G[inner].min()) if inner.any() else 0))
        o['각도별(각,마루반지름,올림최대,마루Y,마루-안쪽최저_후,같은자리_전)'] = tab
        # 2칸 곧은 턱 자리
        t2 = steps(N, 2) & ~steps(G, 2); ks = [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]]
        hit = np.zeros(G.shape, bool)
        for k in ks: hit |= nd.binary_dilation(nd.binary_erosion(t2, k), k)
        zz_, xx_ = np.nonzero(hit); o['2칸곧은턱_자리'] = sorted({(int(BX0+x//8*8), int(BZ0+z//8*8)) for z, x in zip(zz_, xx_)})[:10]
    out[r] = o
    print(r, json.dumps(o, ensure_ascii=False))
json.dump(out, open(os.path.join(HERE, 'a8_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
