"""정본검토 6: 바이옴 도구 '바닥' 분기(처음 실제 사용) 칸별 확인. B1(바이옴 쓰기 전)·지금 정본 비교, 읽기만."""
import collections, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc import *
BI = [c for c in bio() if '바닥' in c]
T = trace(); low = {}; lowall = {}
for c in T:
    if c['왜'].startswith('틈') and c['후'] == 'minecraft:air':
        k = ((c['x'] >> 2) << 2, (c['z'] >> 2) << 2); low[k] = min(low.get(k, 999), c['y'])
cnt = collections.Counter(); rows = []; cache = {}
def ch(base, x, z):
    fn = base/f'r.{x >> 9}.{z >> 9}.mca'; i = ((z & 511) >> 4)*32+((x & 511) >> 4); k = (str(fn), i)
    if k not in cache:
        r = io.parse(io.payload(fn.read_bytes(), i))[1]; cache[k] = (io.chunk_volume(r), io.chunk_biomes(r))
    return cache[k]
for c in BI:
    x, z = c['x'], c['z']; v1, b1 = ch(B1, x, z); v3, b3 = ch(CUR, x, z)
    bx, bz = (x & 15) >> 2, (z & 15) >> 2; g = ground_top(v1)[bz*4:bz*4+4, bx*4:bx*4+4]
    y4s = max(0, (int(g.min())-8)//4); fb = (c['바닥']+64)//4
    idx = lambda y4: (y4//4, ((y4 % 4) << 4) | (bz << 2) | bx)
    w1 = bid(c['후'])
    forced = [y4 for y4 in range(fb, y4s)]
    changed = sum(1 for y4 in forced if b1[idx(y4)] != b3[idx(y4)])
    allok = all(b3[idx(y4)] == w1 for y4 in range(min(fb, y4s), 96) if (y4 < y4s or b1[idx(y4)] in (bid(c['전']), w1)))
    a = low.get((x, z)); flo_ok = None
    if a is not None:
        flo_ok = b3[idx((a+64)//4)] == w1 and b3[idx((a-1+64)//4)] == w1
    cnt['바닥 칸'] += 1; cnt['분기 유효(바닥 층 < 지면-8 층)'] += fb < y4s; cnt['분기로 강제한 층'] += len(forced); cnt['그중 실제 바뀐 층'] += changed
    cnt['바닥~Y319 규칙 맞음'] += allok
    if a is None: cnt['이 4x4에 파낸 칸 없음'] += 1
    else:
        cnt['목록 바닥 = 실제 가장 낮은 파낸 칸'] += (a == c['바닥']); cnt['목록 바닥 ≤ 실제'] += (c['바닥'] <= a)
        cnt['실제 바닥(발칸·밑칸) 바이옴 = 후'] += bool(flo_ok)
    rows.append(dict(x=x, z=z, 전=c['전'], 후=c['후'], 구역=c['구역'], 바닥=c['바닥'], 실제최저공기=a, 지면8층Y=y4s*4-64, 강제층=len(forced), 바뀐층=changed,
                     바닥층_전=io.BIO.names[b1[idx(fb)]], 바닥층_지금=io.BIO.names[b3[idx(fb)]], 규칙맞음=allok, 실바닥맞음=flo_ok))
# 바닥 없는 4x4에 파낸 칸이 지면-8 층 밑까지 내려간 곳
bset = {(c['x'], c['z']) for c in BI}; deep_nob = []
for (x, z), a in low.items():
    if (x, z) in bset: continue
    v1, b1 = ch(B1 if (B1/f'r.{x >> 9}.{z >> 9}.mca').exists() else B2, x, z)
    bx, bz = (x & 15) >> 2, (z & 15) >> 2; g = ground_top(v1)[bz*4:bz*4+4, bx*4:bx*4+4]
    if (a-1+64)//4 < max(0, (int(g.min())-8)//4): deep_nob.append(dict(x=x, z=z, 최저공기=a, 지면최저=int(g.min())-64))
cnt['파낸 4x4 기둥'] = len(low); cnt['바닥 없이 지면-8보다 깊게 판 4x4'] = len(deep_nob)
res = dict(통계=dict(cnt), 바닥없이깊음=deep_nob, 칸=rows)
dump(res, 'd4_바닥분기.json'); print(json.dumps(res['통계'], ensure_ascii=False, indent=1)); print(deep_nob[:10])
print([r for r in rows if not r['규칙맞음'] or r['실바닥맞음'] is False][:10]); print(rows[:3])
