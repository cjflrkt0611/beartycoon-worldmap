# 맵 높이 판독(읽기만: 판독_전체.npz): 로비 고원·바람 고원·최고봉·맵 맨 밑, 구름 높이와 비교.
import json, numpy as np
from pathlib import Path
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
D = np.load(HERE/'판독_전체.npz'); X0, Z0 = int(D['box'][0]), int(D['box'][1])
G = D['ground'].astype(int); T = D['top'].astype(int); F = D['fluid'].astype(int); names = [str(s) for s in D['names']]
M = (slice(0-Z0, 6000-Z0), slice(0-X0, 6000-X0))
g = G[M]; t = T[M]
CLOUD = 192.33
res = {}
def st(nm, x0, z0, x1, z1, land_min=150):
    a = g[z0:z1, x0:x1]; b = t[z0:z1, x0:x1]
    hi = a[a >= land_min]
    r = dict(상자=[x0, z0, x1, z1], 지반최고=int(a.max()), 맨위블록최고=int(b.max()), 고원칸=int(hi.size),
             고원지반_중앙값=int(np.median(hi)) if hi.size else None, 고원지반_5_95=[int(v) for v in np.percentile(hi, [5, 95])] if hi.size else None,
             구름밑면192_넘는지반칸=int((a >= 192).sum()), 구름밑면_넘는맨위칸=int((b >= 192).sum()))
    zz, xx = np.unravel_index(np.argmax(a), a.shape); r['지반최고자리'] = [int(xx+x0), int(zz+z0)]
    zz, xx = np.unravel_index(np.argmax(b), b.shape); r['맨위최고자리'] = [int(xx+x0), int(zz+z0)]
    res[nm] = r
st('로비 고원', 2550, 2650, 3800, 3750)
st('바람 고원', 4250, 1300, 5700, 2400, land_min=200)
st('화산', 300, 300, 1900, 2000)
st('북부 설산', 3300, 0, 5000, 1300)
st('북동 설산', 5000, 300, 6000, 1500)
st('쌍둥이산', 1450, 3500, 2100, 4000)
# 맵 전체
res['맵 전체'] = dict(지반최고=int(g.max()), 맨위최고=int(t.max()), 지반최저=int(g[g > -64].min()),
                  지반_192이상칸=int((g >= 192).sum()), 지반_200이상칸=int((g >= 200).sum()), 지반_240이상칸=int((g >= 240).sum()), 지반_260이상칸=int((g >= 260).sum()), 지반_280이상칸=int((g >= 280).sum()),
                  맨위_192이상칸=int((t >= 192).sum()), 맨위_250이상칸=int((t >= 250).sum()), 맨위_280이상칸=int((t >= 280).sum()), 맨위_300이상칸=int((t >= 300).sum()))
zz, xx = np.unravel_index(np.argmax(g), g.shape); res['맵 전체']['지반최고자리'] = [int(xx), int(zz)]
zz, xx = np.unravel_index(np.argmax(t), t.shape); res['맵 전체']['맨위최고자리'] = [int(xx), int(zz)]; res['맵 전체']['맨위최고블록'] = names[D['topname'][M][zz, xx]]
# 높은 곳 상위 10 무리(지반 ≥ 230)
lab, n = nd.label(g >= 230)
tops = []
for i, sl in enumerate(nd.find_objects(lab), 1):
    a = g[sl]; m = lab[sl] == i; v = int(a[m].max()); zz, xx = np.unravel_index(np.argmax(np.where(m, a, -999)), a.shape)
    tops.append((v, int(xx+sl[1].start), int(zz+sl[0].start), int(m.sum())))
tops.sort(reverse=True); res['지반230이상_무리_상위'] = tops[:12]
# 바다·맨 밑
w = (F[M] == 62); res['바다표면Y62칸'] = int(w.sum())
# 맨 밑 층: Y−64..−50 사이에 공기가 아닌 블록이 있는지는 열 판독으로 알 수 없음 → 별도(y2)
# 높이별 칸 수(지반)
h, e = np.histogram(g[g > -64], bins=list(range(-64, 330, 10)))
res['지반높이분포_10칸'] = [(int(a), int(b)) for a, b in zip(e[:-1], h) if b]
json.dump(res, open(HERE/'높이판독.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in res.items(): print(k, json.dumps(v, ensure_ascii=False)[:700])
