"""14-2 바람 건물 1.7배 검사·그림. 실행: python -I -X utf8 scale_check.py [key...]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
import numpy as np
from scipy import ndimage as nd
import designs09, pipe09, check09, climbcheck
from kit import render
OUT = os.path.join(HERE, 'out_1.7배'); os.makedirs(OUT, exist_ok=True)
only = set(sys.argv[1:])
def floating(B):
    ks = list(B); mn = [min(k[i] for k in ks) for i in range(3)]; mx = [max(k[i] for k in ks) for i in range(3)]
    a = np.zeros([mx[i]-mn[i]+1 for i in range(3)], bool)
    for k in ks: a[tuple(k[i]-mn[i] for i in range(3))] = True
    lab, n = nd.label(a, nd.generate_binary_structure(3, 1))
    y0i = max(0, -mn[1])                                                # 세계 땅 위 첫 층(y=0)까지 닿으면 땅에 선 것
    base = set(lab[:, :y0i + 1, :].ravel()) - {0}
    bad = []
    for c in range(1, n + 1):
        if c in base: continue
        w = np.argwhere(lab == c); p = w[0]
        bad.append((len(w), (int(p[0]+mn[0]), int(p[1]+mn[1]), int(p[2]+mn[2])), B[(int(p[0]+mn[0]), int(p[1]+mn[1]), int(p[2]+mn[2]))].split('[')[0]))
    return bad
res = {}
for e in designs09.all_designs():
    if e[1] not in pipe09.SCALE or (only and e[1] not in only): continue
    b0, _ = pipe09.build(e, scale=False); b, rr = pipe09.build(e)
    B = dict(b.b)
    c = check09.check(B, e[1]); fl = floating(B); fl0 = floating(dict(b0.b))
    try:
        cl = climbcheck.report(B, False)
    except Exception as ex:
        cl = f'오류 {ex}'
    dim = lambda D: [max(k[i] for k in D) - min(k[i] for k in D) + 1 for i in (0, 2, 1)]
    res[e[1]] = dict(제목=e[2], 원래=dim(b0.b), 새=dim(B), 블록=len(B), 문문제=c.get('문문제'), 문문제예=c.get('문문제예'), 유리판=c.get('유리판'), 사다리=c.get('사다리'),
                    뜬덩어리=len(fl), 뜬예=fl[:3], 원래뜬덩어리=len(fl0), 오르기=cl)
    print(e[1], json.dumps(res[e[1]], ensure_ascii=False, default=str)[:400], flush=True)
    render(B, os.path.join(OUT, f'{e[1]}.png'), e[2] + ' ×1.7', a=6)
json.dump(res, open(os.path.join(OUT, '검사.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
