# 새 구릉 중심 후보 비교(2차원 설계만, 읽기만): 올린 열 수·최대·가운데·서쪽 셋 굽음비·이웃 거리·석재 바닥/길 시안까지
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
d2 = np.load(WS/'Editing/15-2/지형2/빈2_2판/설계.npz'); G2, N2, PROT2 = d2['G'], d2['NEW'], d2['PROT']; BX0, BZ0 = [int(v) for v in d2['origin']]; SZ, SX = G2.shape; BX1, BZ1 = BX0+SX, BZ0+SZ
lab2, _ = nd.label(N2 != G2, np.ones((3, 3), bool)); OLD = lab2 == lab2[2252-BZ0, 2185-BX0]
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def fbm(seed, scales, amps, shape):
    g = np.random.default_rng(seed); o = np.zeros(shape)
    for s_, a in zip(scales, amps):
        n_ = nd.gaussian_filter(g.standard_normal(shape), s_); o += a*n_/(n_.std()+1e-9)
    return o/sum(amps)
XX, ZZ = np.mgrid[BZ0:BZ1, BX0:BX1][::-1]
Gb = np.where(OLD, G2, N2).astype(int); PROT_SOFT = PROT2
dP = nd.distance_transform_edt(~PROT_SOFT); EF = sstep(np.minimum.reduce([XX-BX0, BX1-1-XX, ZZ-BZ0, BZ1-1-ZZ])/40)
DPWn = 10*fbm(990, (20, 8), (1, .5), G2.shape)
F = {k: fbm(*a, G2.shape) for k, a in {'wx': (91, (12, 30/7), (1, .5)), 'wz': (96, (12, 30/7), (1, .5)), 'w': (101, (30, 10), (1, .5)), 'h': (106, (20, 7), (1, .5))}.items()}
R = np.load(WS/'Editing/16-0/설계시안/설계_가운데들길.npz'); RD = R['ROAD']; ox, oz = [int(v) for v in R['origin']]
ROADd = RD[BZ0-oz:BZ1-oz, BX0-ox:BX1-ox]; dRoad = nd.distance_transform_edt(~ROADd)
cent = {'북서': (2140, 2056), '가운데': (2381, 2396), '동': (2473, 2183), '남서': (2177, 2446)}
def design(cx, cz, Lh=170, Wh=30, Hh=9):
    i = 1; g = np.random.default_rng(80+i); an = np.arctan2(2120-cz, 2730-cx)+g.normal(0, 0.12)
    xx_, zz_ = XX-cx+0.14*Wh*F['wx'], ZZ-cz+0.14*Wh*F['wz']
    u = (xx_*np.cos(an)+zz_*np.sin(an))/(Lh/2); v = (-xx_*np.sin(an)+zz_*np.cos(an)); v = v-g.uniform(-0.25, 0.25)*Wh*u*u; t = -u; pk = g.uniform(0.45, 0.68)
    a_ = np.where(t < pk, sstep((t+1)/(1+pk))**1.2, sstep((1-t)/(1-pk))**0.7)
    w_ = Wh*(0.55+0.45*sstep(1-np.abs(u)))*(1+0.12*F['w']); b_ = sstep(1-np.abs(v)/w_)
    D_h = Hh*a_*b_*(1+0.12*F['h'])*(np.abs(u) < 1.05)
    DPW = np.where(PROT_SOFT, 0, np.maximum(dP+DPWn, 0.5)); LF = 14+1.2*nd.gaussian_filter(np.abs(D_h), 6)
    FADE = sstep(np.minimum(DPW, dP*1.6)/LF)*EF; DEL = nd.gaussian_filter(D_h*FADE, 1.0); DEL = np.where(np.abs(DEL) < 0.5, 0, DEL)
    R_ = (np.round(DEL) > 0) & ~PROT_SOFT; zz, xx = np.nonzero(R_); c = (xx.mean()+BX0, zz.mean()+BZ0)
    P = np.array([cent['북서'], c, cent['남서']]); ch = P[2]-P[0]; bend = abs(ch[0]*(P[1]-P[0])[1]-ch[1]*(P[1]-P[0])[0])/np.linalg.norm(ch)**2
    allc = dict(cent, 새=c); K = list(allc); Q = np.array([allc[k] for k in K]); D = np.hypot(*(Q[:, None]-Q[None]).transpose(2, 0, 1)); np.fill_diagonal(D, 1e9)
    return dict(중심=(cx, cz), 길이=Lh, 폭=2*Wh, 올린열=int(R_.sum()), 최대=int(np.round(DEL).max()), 가운데=(round(c[0]), round(c[1])), 굽음비=round(float(bend), 3),
                북서까지=round(math.dist(c, cent['북서'])), 남서까지=round(math.dist(c, cent['남서'])), 이웃거리={k: int(D[j].min()) for j, k in enumerate(K)},
                옛자리겹침=int((R_ & OLD).sum()), 길시안까지=round(float(dRoad[R_].min()), 1), 길시안위=int((R_ & ROADd).sum()), 지킬곳까지=round(float(dP[R_].min()), 1),
                x=(int(xx.min()+BX0), int(xx.max()+BX0)), z=(int(zz.min()+BZ0), int(zz.max()+BZ0)))
out = [design(*c) for c in [(2230, 2190), (2215, 2190), (2205, 2185), (2200, 2195), (2210, 2205), (2195, 2180), (2215, 2215)]]
out += [design(2230, 2190, 140, 33), design(2215, 2195, 140, 33)]
for o in out: print(json.dumps(o, ensure_ascii=False))
json.dump(out, open(Path(__file__).parent/'a5_자리비교.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
