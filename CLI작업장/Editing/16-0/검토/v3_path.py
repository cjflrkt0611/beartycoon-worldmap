"""화산 길 검사: 이어짐·턱·끊김, 쌓은 높이, B32 둑, 곧은 선, 재질 띠."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from common import *
import pathlib2 as PL
D = np.load(HERE/'v1_판독.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
K = np.array(json.load(open(HERE/'v1_keys.json', encoding='utf8')))
dk = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
PATHN = ('polished_basalt', 'smooth_basalt', 'polished_blackstone_slab', 'polished_blackstone_stairs', 'polished_blackstone')
p = np.load(HERE/'d1_16-0_화산길.npz')
Hn = D['H_now']; Hp = D['H_pre']; Tn = K[D['TOP_now']]; Tp = K[D['TOP_pre']]
NZ, NX = Hn.shape
P = np.zeros((NZ, NX), bool); CH = np.zeros((NZ, NX), bool)
for x, y, z, a in zip(p['x'], p['y'], p['z'], p['a']):
    zi, xi = z-OZ, x-OX
    CH[zi, xi] = True
    if dk[a].split('[')[0][10:] in PATHN and Hn[zi, xi] == y: P[zi, xi] = True
print('바뀐 열', int(CH.sum()), '길 윗면 열', int(P.sum()))
TOPN = np.vectorize(lambda k: k.split('[')[0][10:])(Tn)
mat = collections.Counter(TOPN[P].tolist()); print('길 윗면 재질', mat.most_common())
En = PL.eff_height(Hn, Tn)
# 이어짐
lab1 = PL.links(P, En, 1.0); lab05 = PL.links(P, En, 0.5)
def comps(lab):
    v = lab[lab >= 0]; c = collections.Counter(v.tolist()); return c
c1 = comps(lab1); c05 = comps(lab05)
print('덩어리(1칸 점프 허용)', len(c1), '큰 것', [s for _, s in c1.most_common(8)])
print('덩어리(반칸만)', len(c05), '큰 것', [s for _, s in c05.most_common(8)])
PTS = {'마을 큰길 시작': (1092, 1586), '중턱 성문 앞': (1222, 1251), '정상 길 끝': (1050, 1204), '동쪽 둑길 가운데': (1340, 1080), '온천1 끝': (1072, 701),
       '온천2 끝': (1301, 1411), '온천3 끝': (927, 1471), '미니화산 북 끝': (1131, 433), '미니화산 북동 끝': (1683, 582), '남쪽 굽잇길': (1157, 1359), '정상 위쪽 굽이': (1173, 1181)}
pt = {}
for nmn, (x, z) in PTS.items():
    zi, xi = z-OZ, x-OX
    sub = P[zi-4:zi+5, xi-4:xi+5]
    if not sub.any(): pt[nmn] = None; continue
    a, b = np.nonzero(sub); i = np.argmin((a-4)**2+(b-4)**2)
    zz, xx = zi-4+a[i], xi-4+b[i]
    pt[nmn] = dict(열=(int(xx+OX), int(zz+OZ)), 덩어리1=int(lab1[zz, xx]), 덩어리1크기=c1[int(lab1[zz, xx])], 덩어리05=int(lab05[zz, xx]), 덩어리05크기=c05[int(lab05[zz, xx])])
for k, v in pt.items(): print(' ', k, v)
# 턱(이웃 길 칸 높이 차)
bp = PL.bad_pairs(P, En, 1.0); jp = [b for b in PL.bad_pairs(P, En, 0.5) if b[4] <= 1.0]
print('길 이웃 쌍 1칸 넘는 턱', len(bp), ' 1칸 점프 턱', len(jp))
bpl = [(int(b[1]+OX), int(Hn[b[0], b[1]]), int(b[0]+OZ), b[4]) for b in bp]
# 끊김: 큰 덩어리 사이 거리(덩어리1 기준 10칸 이상 덩어리들)
big = [c for c, s in c1.items() if s >= 10]
# 쌓은 높이
up = np.where(P, Hn-Hp, 0)
for t in (2, 3, 4, 5):
    print(f'길 윗면이 옛 땅보다 {t}칸↑ 열', int((up >= t).sum()))
lab4, n4 = nd.label(up >= 4, np.ones((3, 3)))
up4 = []
for i, sl in enumerate(nd.find_objects(lab4), 1):
    m = lab4[sl] == i; zz, xx = np.nonzero(m)
    up4.append(dict(열=int(m.sum()), x=int(xx.mean()+sl[1].start+OX), z=int(zz.mean()+sl[0].start+OZ), 최대=int(up[sl][m].max()), y=int(Hn[sl][m].max())))
print('4칸↑ 쌓은 무리', len(up4), up4[:12])
dn = np.where(P, Hp-Hn, 0); print('깎은 최대', int(dn.max()), '4칸↑ 깎은 열', int((dn >= 4).sum()))
# B32: 양옆 6칸 자연 땅(지금)보다 2칸↑ 길 칸 16칸↑ 덩어리
G = En.copy()
F, labb, bigb, diff = PL.b32(P, En, G)
print('B32 길 칸 중 양옆 6칸보다 2칸↑', int(F.sum()), ' 16칸↑ 덩어리', len(bigb), bigb[:10])
b32l = []
for i, s in bigb:
    zz, xx = np.nonzero(labb == i)
    b32l.append(dict(칸=s, x=int(xx.mean()+OX), z=int(zz.mean()+OZ), y=int(Hn[zz, xx].max()), 최대차=float(np.nanmax(diff[zz, xx]))))
print(b32l)
# 전(쓰기 전) 같은 열들의 B32 (길 자리 그대로, 전 땅 높이)
Ep = PL.eff_height(Hp, Tp)
Fp, labp, bigp, _ = PL.b32(P, Ep, Ep)
print('참고: 같은 길 자리 쓰기 전 땅으로 B32 2칸↑', int(Fp.sum()), '16칸↑ 덩어리', len(bigp))
# 곧은 선: 길 가장자리
se = PL.straight_edges(P, 16)
print('길 가장자리 곧은 줄 16칸↑', len(se), '최장', max([s[0] for s in se], default=0))
sel = sorted(se, reverse=True)[:15]
sel = [(L_, int(x+OX), int(z+OZ), d) for L_, z, x, d, n in sel]
print(sel)
# 재질 띠: 반들 현무암 / 매끈한 현무암 경계 곧은 줄
for mname in ('polished_basalt', 'smooth_basalt'):
    M = P & (TOPN == mname)
    s2 = PL.straight_edges(M, 16)
    s2i = [s for s in s2]
    print(mname, '덩어리 가장자리 곧은 줄 16칸↑', len(s2i), '최장', max([s[0] for s in s2i], default=0), sorted([(L_, int(x+OX), int(z+OZ), d) for L_, z, x, d, n in s2i], reverse=True)[:6])
# 길 폭(가운데에서 거리변환 ×2)
dt = nd.distance_transform_edt(P)
print('길 폭 근사(최대 거리×2) 분포', np.percentile(dt[P], [50, 90, 99]).round(1).tolist())
np.savez_compressed(HERE/'v3_길.npz', P=P, lab1=lab1, up=up, F=F, OX=OX, OZ=OZ)
json.dump(dict(재질=mat.most_common(), 덩어리1=len(c1), 덩어리1_큰=c1.most_common(15), 덩어리05=len(c05), 자리=pt, 턱1넘음=len(bp), 턱1넘음_자리=bpl[:80], 점프턱=len(jp),
               쌓음4=up4, B32=b32l, B32_칸=int(F.sum()), 곧은줄=sel, 곧은줄수=len(se)),
          open(HERE/'v3_길.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
