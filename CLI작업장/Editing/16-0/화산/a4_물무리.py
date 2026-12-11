# 물 무리 찾기(2D 8방 연결) + 무리별 수치 (읽기만)
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); T = json.load(open(hc.HERE/'판독_표.json', encoding='utf8'))
keys = T['keys']; bnames = T['bio']
X0, Z0 = [int(v) for v in D['origin']]
HG, GB, BIO, WN, WTOP, WBOT, LN, HS, WL, WP, ARTN = [D[k] for k in ('HG', 'GB', 'BIO', 'WN', 'WTOP', 'WBOT', 'LN', 'HS', 'WL', 'WP', 'ARTN')]
SZ, SX = HG.shape
def kname(i): return keys[i].split('[')[0].replace('minecraft:', '') if i >= 0 else '-'
gbn = np.array([kname(i) for i in range(len(keys))] + ['-']); GBN = gbn[GB]
W = (WN > 0) | (WL > 0) | (WP > 0)
lab, n = nd.label(W, structure=np.ones((3, 3)))
print('무리 수', n)
objs = nd.find_objects(lab)
lavad = nd.distance_transform_edt(LN == 0)
rows = []
for i, sl in enumerate(objs, 1):
    m = lab[sl] == i
    zz, xx = np.nonzero(m); zz = zz+sl[0].start; xx = xx+sl[1].start
    ncol = len(zz); nblk = int(WN[zz, xx].sum()); nwl = int(WL[zz, xx].sum()); nwp = int(WP[zz, xx].sum())
    edge = (sl[0].start == 0) or (sl[1].start == 0) or (sl[0].stop == SZ) or (sl[1].stop == SX)
    # 테두리(밖 1–3칸) 지면 재질
    big = np.zeros((sl[0].stop-sl[0].start+8, sl[1].stop-sl[1].start+8), bool)
    z0, x0 = max(sl[0].start-4, 0), max(sl[1].start-4, 0); z1, x1 = min(sl[0].stop+4, SZ), min(sl[1].stop+4, SX)
    mm = lab[z0:z1, x0:x1] == i
    ring = nd.binary_dilation(mm, iterations=3) & ~mm & ~W[z0:z1, x0:x1]
    rim = collections.Counter(GBN[z0:z1, x0:x1][ring].tolist())
    rimtot = max(sum(rim.values()), 1)
    # 땅 위 물(지면보다 위) / 땅속 물
    above = WTOP[zz, xx] >= HG[zz, xx]
    bio = collections.Counter(BIO[zz, xx].tolist()).most_common(1)[0][0]
    rows.append(dict(id=i, x0=int(xx.min()+X0), x1=int(xx.max()+X0), z0=int(zz.min()+Z0), z1=int(zz.max()+Z0), cx=int(np.median(xx)+X0), cz=int(np.median(zz)+Z0),
                     열=ncol, 물칸=nblk, 잠김=nwl, 물식물=nwp, 수면최고=int(WTOP[zz, xx].max()), 수면최저=int(WTOP[zz, xx].min()), 바닥최저=int(WBOT[zz, xx].min()),
                     땅위열=int(above.sum()), 가장자리=bool(edge), 용암거리=float(lavad[zz, xx].min()), 바이옴=bnames[bio] if bio >= 0 else '-',
                     테두리={k: round(v/rimtot, 3) for k, v in rim.most_common(5)}, 인공열=int((ARTN[zz, xx] > 0).sum())))
rows.sort(key=lambda r: -r['물칸'])
json.dump(rows, open(hc.HERE/'물무리_전체.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
np.save(hc.HERE/'물무리_lab.npy', lab.astype(np.int32))
for r in rows[:80]:
    print(r['id'], f"x{r['x0']}-{r['x1']} z{r['z0']}-{r['z1']} c({r['cx']},{r['cz']}) 열{r['열']} 물{r['물칸']} 잠{r['잠김']} 수면{r['수면최저']}-{r['수면최고']} 바닥{r['바닥최저']} 땅위{r['땅위열']} 끝{int(r['가장자리'])} 용암{r['용암거리']:.0f} {r['바이옴']} 인공{r['인공열']} {r['테두리']}")
print('작은 무리(물 10칸 미만) 수', sum(1 for r in rows if r['물칸'] < 10))
