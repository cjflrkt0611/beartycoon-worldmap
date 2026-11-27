"""B1: 같은 마을 안 평면·높이·실루엣 반복 쌍 + 대표 건물 후보. → b1.json"""
import sys, os, json, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grp  # noqa

R = json.load(open(os.path.join(HERE, 'raw_all.json'), encoding='utf-8'))
SKIP = {'역할 오브제', '영웅 석상', '외부·기타', '로비 시가지 배치', '바람 수도원(큰 배치)', '큰 폐허', '사막 피라미드', '사막 오아시스', '사막 도적 은신처'}


def tf(hm, t):
    out = {}
    for x, z, h in hm:
        a, b = x, z
        if t & 4: a = -a
        for _ in range(t & 3): a, b = -b, a
        out[(a, b)] = h
    mx = min(p[0] for p in out); mz = min(p[1] for p in out)
    return {(a - mx, b - mz): h for (a, b), h in out.items()}


def sim(A, Bm):
    best = (0, 0, 0)
    a = {(x, z): h for x, z, h in A}
    for t in range(8):
        b = tf(Bm, t)
        inter = set(a) & set(b)
        uni = set(a) | set(b)
        iou = len(inter) / len(uni)
        if not inter:
            continue
        m = sum(1 for p in inter if abs(a[p] - b[p]) <= 1) / len(inter)
        if iou * m > best[0] * best[1]:
            best = (iou, m, t)
    return best


by = {}
for k, v in R.items():
    g = grp.village(k)
    by.setdefault(g, []).append(k)
out = {}
for g, ks in sorted(by.items()):
    ent = {'건물': len(ks)}
    sh = {k: R[k]['모양'] for k in ks}
    hs = [sh[k]['높이'] for k in ks]; ws = [max(sh[k]['폭동서'], sh[k]['폭남북']) for k in ks]
    mh, mw = st.median(hs), st.median(ws)
    ent['높이중간'] = mh; ent['폭중간'] = mw
    lm = []
    for k in ks:
        h = sh[k]['높이']; w = max(sh[k]['폭동서'], sh[k]['폭남북'])
        rh = h / mh; rw = w / mw
        if rh >= 1.7 or rw >= 1.7:
            lm.append(dict(키=k, 높이=h, 폭=w, 높이배=round(rh, 2), 폭배=round(rw, 2)))
    ent['대표후보'] = sorted(lm, key=lambda e: -max(e['높이배'], e['폭배']))
    top = max(ks, key=lambda k: sh[k]['높이'])
    others = [sh[k]['높이'] for k in ks if k != top]
    ent['가장높은'] = dict(키=top, 높이=sh[top]['높이'], 둘째높이=max(others) if others else None,
                         배=round(sh[top]['높이'] / max(others), 2) if others else None)
    pairs = []
    if g not in SKIP and len(ks) <= 40:
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                A, Bb = sh[a], sh[b]
                if abs(A['높이'] - Bb['높이']) > 2:
                    continue
                if A['바닥칸'] > 6000 or Bb['바닥칸'] > 6000:
                    continue
                iou, m, t = sim(A['hm'], Bb['hm'])
                if iou >= 0.75 and m >= 0.7:
                    pairs.append(dict(쌍=[a, b], 바닥겹침=round(iou, 2), 높이맞음=round(m, 2), 높이=[A['높이'], Bb['높이']],
                                      크기=[[A['폭동서'], A['폭남북']], [Bb['폭동서'], Bb['폭남북']]], 같음=iou >= 0.85 and m >= 0.8))
    ent['반복쌍'] = sorted(pairs, key=lambda p: -p['바닥겹침'] * p['높이맞음'])
    ent['B1검사'] = g not in SKIP
    out[g] = ent
    print(g, len(ks), 'H중간', mh, 'W중간', mw, '대표', [(e['키'], e['높이배'], e['폭배']) for e in ent['대표후보']][:4],
          '쌍', [(p['쌍'], p['바닥겹침'], p['높이맞음']) for p in ent['반복쌍']][:6])
json.dump(out, open(os.path.join(HERE, 'b1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
