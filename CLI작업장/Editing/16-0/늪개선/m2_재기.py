"""16-0 늪 개선안: 정본 늪 다시 재기(읽기만). 판독_늪개선.npz → 늪_지금값.json, 늪_마스크.npz"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
d = np.load(HERE/'판독_늪개선.npz'); NM = json.load(open(HERE/'판독_늪개선_이름.json', encoding='utf8'))
BN = np.array(NM['blocks'], dtype=object); BIO = NM['biomes']
X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); TOP = d['top']; SOFTB = d['soft']
WET = WY > HG; TREE = d['tree']; ART = d['art']; PATH = d['path']
# 바이옴 4칸 → 1칸
bio4 = d['bio']; bio = np.repeat(np.repeat(bio4, 4, 0), 4, 1)
bname = lambda i: BIO[i].replace('minecraft:', '') if i >= 0 else '?'
SW_ID = [i for i, n in enumerate(BIO) if n.replace('minecraft:', '') in ('swamp', 'mangrove_swamp')]
SWB = np.isin(bio, SW_ID)
# 바다 = 상자 가장자리와 이어진 Y62 이하 물
sea0 = WET & (WY <= 63); lab, n = nd.label(sea0)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
SEA = np.isin(lab, list(edge))
# 늪 범위 = 늪 바이옴(바다 뺌), 작은 구멍 메움
SW = nd.binary_closing(SWB, iterations=6) & ~SEA
SW = nd.binary_fill_holes(SW) & ~SEA
lab2, n2 = nd.label(SW); sz = nd.sum(SW, lab2, range(1, n2+1)); SW = lab2 == (1+int(np.argmax(sz)))
LAND = SW & ~WET; IW = SW & WET
# 설치 상자(설치 기록)
boxes = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
INST = np.zeros_like(SW); inst_in = []
for b in boxes:
    x0, z0, x1, z1 = b['box'][:4]
    if x1 < X0 or x0 >= X1 or z1 < Z0 or z0 >= Z1: continue
    INST[max(z0, Z0)-Z0:min(z1, Z1-1)-Z0+1, max(x0, X0)-X0:min(x1, X1-1)-X0+1] = True
    if SW[(z0+z1)//2-Z0, (x0+x1)//2-X0] if (X0 <= (x0+x1)//2 < X1 and Z0 <= (z0+z1)//2 < Z1) else False: inst_in.append(dict(이름=b['label'], 상자=[x0, z0, x1, z1]))
# 장대 마을 칸
vc = json.load(open(WS/'Editing/16-0/늪마을/늪마을_칸.json', encoding='utf8'))['칸']
VIL = np.zeros_like(SW)
for c in vc:
    x, z = (c[0], c[2]) if isinstance(c, list) else (c['x'], c['z'])
    VIL[z-Z0, x-X0] = True
VILB = nd.binary_dilation(VIL, iterations=4)
out = {}
out['판독'] = NM['시각']; out['늪범위_바깥상자'] = [int(np.nonzero(SW.any(0))[0].min()+X0), int(np.nonzero(SW.any(1))[0].min()+Z0), int(np.nonzero(SW.any(0))[0].max()+X0), int(np.nonzero(SW.any(1))[0].max()+Z0)]
out['늪범위_칸'] = int(SW.sum())
# 바이옴 구성(늪 범위 안, 그리고 상자 안 전체)
cnt = collections.Counter(bio[SW].tolist()); out['바이옴_늪범위'] = {bname(k): round(v/SW.sum(), 3) for k, v in cnt.most_common(8)}
out['물대땅'] = f'{IW.sum()/SW.sum()*100:.0f} : {LAND.sum()/SW.sum()*100:.0f}'
out['물칸'] = int(IW.sum()); out['땅칸'] = int(LAND.sum())
need = int(0.45*SW.sum()-IW.sum()); out['45대55까지_더할물칸'] = need
# 물 깊이
dep = (WY-HG)[IW]; dc = collections.Counter(np.clip(dep, 0, 6).tolist())
out['물깊이_비율'] = {('6+' if k == 6 else str(k)): round(v/len(dep), 3) for k, v in sorted(dc.items())}
wys = collections.Counter(WY[IW].tolist()); out['물높이_Y_비율'] = {str(k): round(v/len(dep), 3) for k, v in wys.most_common(6)}
# 물 덩어리 수·크기
wl, wn = nd.label(IW); wsz = np.sort(nd.sum(IW, wl, range(1, wn+1)))[::-1]
out['물덩어리'] = dict(수=int(wn), 큰것5=[int(v) for v in wsz[:5]], 백칸미만수=int((wsz < 100).sum()), 백_천칸수=int(((wsz >= 100) & (wsz < 1000)).sum()), 큰_3개가_차지=round(float(wsz[:3].sum()/wsz.sum()), 2))
# 땅 높이(수면 Y66 기준)
lh = HG[LAND]-66
bins = [(-99, 0, '수면 이하'), (1, 1, '+1'), (2, 4, '+2~+4'), (5, 9, '+5~+9'), (10, 14, '+10~+14'), (15, 999, '+15 이상(학원 대지 등)')]
out['땅높이_수면위'] = {t: round(float(((lh >= a) & (lh <= b)).mean()), 3) for a, b, t in bins}
out['땅높이_Y_5_50_95'] = [int(np.percentile(HG[LAND], q)) for q in (5, 50, 95)]
# 64칸 타일 높낮이
T = 64; tiles = []
SHX, SHZ = np.nonzero(SW.any(0))[0], np.nonzero(SW.any(1))[0]
R = {}; TR = {}; WRt = {}
for tz in range(SHZ.min()//T*T, SHZ.max()+1, T):
    for tx in range(SHX.min()//T*T, SHX.max()+1, T):
        sl = (slice(tz, tz+T), slice(tx, tx+T)); sw = SW[sl]
        if sw.mean() < 0.5: continue
        ld = LAND[sl]
        r = float(np.percentile(HG[sl][ld], 95)-np.percentile(HG[sl][ld], 5)) if ld.sum() > 200 else -1
        R[(tx, tz)] = r; TR[(tx, tz)] = float(TREE[sl][sw].mean()); WRt[(tx, tz)] = float(IW[sl].sum()/sw.sum())
rv = np.array([v for v in R.values() if v >= 0])
dull = [k for k in R if 0 <= R[k] <= 3 and TR[k] < 0.05 and WRt[k] < 0.15]
out['타일64'] = dict(수=len(R), 높낮이_중앙=float(np.median(rv)), 높낮이3이하_땅타일=int((rv <= 3).sum()), 밋밋타일_높낮이3이하_나무5퍼미만_물15퍼미만=len(dull),
                   밋밋타일_자리=[[k[0]+X0, k[1]+Z0] for k in sorted(dull, key=lambda k: (k[1], k[0]))])
# 경사
g = np.hypot(*np.gradient(nd.uniform_filter(HG.astype(np.float32), 5)))
out['거의평지_경사0.2미만'] = round(float((g[LAND] < 0.2).mean()), 2)
# 나무·덮개
out['나무덮임_늪범위'] = round(float(TREE[SW].mean()), 4)
out['나무덮임_땅'] = round(float(TREE[LAND].mean()), 4)
lab_t, nt = nd.label(TREE & SW); out['나무무리수'] = int(nt)
tn = collections.Counter(BN[TOP[LAND & ~ART]].tolist()); tot = sum(tn.values())
out['땅윗면_재질'] = {k: round(v/tot, 3) for k, v in tn.most_common(10)}
sc = collections.Counter(BN[SOFTB[LAND & (SOFTB > 0)]].tolist())
out['땅_덮개비율(풀·꽃 등 있음)'] = round(float((SOFTB[LAND] > 0).mean()), 3)
out['덮개_종류'] = {k: round(v/LAND.sum(), 3) for k, v in sc.most_common(10)}
# 물 위 덮개(수련 등): 물칸 바로 위
wsc = collections.Counter(BN[SOFTB[IW & (SOFTB > 0)]].tolist())
out['물_바닥위_덮개'] = {k: int(v) for k, v in wsc.most_common(6)}
# 물 바닥 재질
bn = collections.Counter(BN[TOP[IW]].tolist()); tb = sum(bn.values())
out['물바닥_재질'] = {k: round(v/tb, 3) for k, v in bn.most_common(6)}
# 인공·길
out['흙길칸'] = int((PATH & SW).sum()); out['인공윗면칸'] = int((ART & SW).sum())
out['설치건물_늪범위안'] = inst_in; out['장대마을칸'] = len(vc)
# 곧은 물가(남북·동서로 같은 줄 16칸↑) — 물/땅 경계
def straight(M):
    res = []
    for axis in (0, 1):
        A = M if axis == 0 else M.T
        e = A[:, 1:] != A[:, :-1]                               # 열 j|j+1 경계(행마다)
        # 같은 경계 열이 연속 행으로 이어진 길이
        run = np.zeros(e.shape[1], np.int32); best = {}
        for i in range(e.shape[0]):
            run = np.where(e[i], run+1, 0)
            for j in np.nonzero(run >= 16)[0]:
                best[j] = (i, run[j])
        for j, (i, r) in best.items():
            res.append((axis, int(j), int(i), int(r)))
    return res
st = straight(np.where(SW, WET, False))
segs = []
for axis, j, i, r in st:
    if axis == 0: segs.append(dict(방향='남북', x=j+X0, z=[i-r+1+Z0, i+Z0], 길이=r))
    else: segs.append(dict(방향='동서', z=j+Z0, x=[i-r+1+X0, i+X0], 길이=r))
out['곧은물가_16칸이상'] = sorted(segs, key=lambda s: -s['길이'])[:15]; out['곧은물가_수'] = len(segs)
# 둑: 땅 폭 5 이하인데 양쪽(동서 또는 남북)이 물인 칸이 길게 이어짐
def causeway():
    W = np.where(SW, WET, False); res = np.zeros_like(W)
    for axis in (0, 1):
        A = W if axis == 1 else W.T
        L_ = ~A
        for i in range(A.shape[0]):
            row = L_[i]; j = 0; n_ = len(row)
            while j < n_:
                if row[j]:
                    k = j
                    while k < n_ and row[k]: k += 1
                    if k-j <= 5 and j > 0 and k < n_ and A[i, j-1] and A[i, k]:
                        if axis == 1: res[i, j:k] = True
                        else: res[j:k, i] = True
                    j = k
                else: j += 1
    return res
CW = causeway() & SW
cl, cn = nd.label(nd.binary_dilation(CW, iterations=1)); csz = nd.sum(CW, cl, range(1, cn+1))
big = [i+1 for i in np.nonzero(csz >= 60)[0]]
cws = []
for i in big:
    zs, xs = nd.find_objects((cl == i).astype(int))[0]
    cws.append(dict(x=[xs.start+X0, xs.stop+X0], z=[zs.start+Z0, zs.stop+Z0], 칸=int(csz[i-1])))
out['좁은둑_60칸이상'] = sorted(cws, key=lambda c: -c['칸'])
# 밋밋 띠 두 곳
for nm_, (a, b, c, e) in dict(남쪽띠=(1900, 4850, 2400, 5150), 동쪽띠=(2300, 4150, 2400, 4500)).items():
    sl = (slice(b-Z0, e-Z0), slice(a-X0, c-X0)); ld = LAND[sl] | (~WET[sl] & ~SEA[sl])
    h = HG[sl][ld]
    out[nm_] = dict(상자=[a, b, c, e], 땅칸=int(ld.sum()), 늪바이옴=round(float(SWB[sl][ld].mean()), 2), 땅Y_5_50_95=[int(np.percentile(h, q)) for q in (5, 50, 95)],
                    나무=round(float(TREE[sl][ld].mean()), 4), 덮개=round(float((SOFTB[sl][ld] > 0).mean()), 2),
                    윗면=dict(collections.Counter(BN[TOP[sl][ld]].tolist()).most_common(4)), 바이옴=dict((bname(k), round(v/ld.sum(), 2)) for k, v in collections.Counter(bio[sl][ld].tolist()).most_common(4)))
json.dump(out, open(HERE/'늪_지금값.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/'늪_마스크.npz', SW=SW, SEA=SEA, IW=IW, LAND=LAND, INST=INST, VIL=VIL, CW=CW, SWB=SWB, box=d['box'])
print(json.dumps(out, ensure_ascii=False, indent=1)[:9000])
