"""틈 있는 나무 가운데 뿌리·밑동이 한쪽만 땅에 닿고 허공으로 뻗은 덩이를 고른다(양쪽이 닿은 아치, 줄기에서 나온 늘어진 가지는 뺌)."""
import json, math, collections; from pathlib import Path
Q = Path(__file__).resolve().parents[2]/'QA/20-0'; R = json.load(open(Q/'나무뿌리틈.json', encoding='utf8')); out = []; kind = collections.Counter()
for r in R:
    G = {(x, z): (y, d) for x, y, z, d in r['칸']}; C = {(x, z): y for x, y, z in r['닿은']}; seen = set(); hang = []
    for s in G:
        if s in seen: continue
        st = [s]; seen.add(s); cl = []
        while st:
            a = st.pop(); cl.append(a)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = (a[0]+dx, a[1]+dz)
                    if q in G and q not in seen and abs(G[q][0]-G[a][0]) <= 2: seen.add(q); st.append(q)
        ad = {(x+dx, z+dz) for x, z in cl for dx in (-1, 0, 1) for dz in (-1, 0, 1) if (x+dx, z+dz) in C and abs(C[(x+dx, z+dz)]-G[(x, z)][0]) <= 4}
        if not ad: kind['가지(닿은 뿌리와 떨어짐)'] += 1; continue
        reach = max(min(math.dist(c, a) for a in ad) for c in cl)
        if reach < 3 or len(cl) < 6: kind['짧음(3칸 미만)'] += 1; continue
        mx, mz = sum(c[0] for c in cl)/len(cl), sum(c[1] for c in cl)/len(cl); an = sorted(math.atan2(a[1]-mz, a[0]-mx) for a in ad); gaps = [b-a for a, b in zip(an, an[1:])]+[an[0]+2*math.pi-an[-1]]
        if 2*math.pi-max(gaps) > 1.9: kind['아치(양쪽 닿음)'] += 1; continue
        kind['허공으로 뻗음'] += 1; hang.append(dict(x=round(mx), z=round(mz), y=min(G[c][0] for c in cl), 열=len(cl), 길이=round(reach, 1), 깊이=round(sum(G[c][1] for c in cl)/len(cl), 1)))
    if hang: out.append(dict(x=r['x'], z=r['z'], 종=r['종'], 원목=r['원목'], 뻗음=sorted(hang, key=lambda h: -h['길이'])))
out.sort(key=lambda o: -o['뻗음'][0]['길이']*o['뻗음'][0]['열']); json.dump(out, open(Q/'뻗은뿌리.json', 'w', encoding='utf8'), ensure_ascii=False)
print(dict(kind)); print('나무', len(out), '열', sum(h['열'] for o in out for h in o['뻗음'])); print('길이별', sorted(collections.Counter(int(o['뻗음'][0]['길이']) for o in out).items()))
for o in out[:14]: print(o['x'], o['z'], o['종'], o['원목'], o['뻗음'][0])
