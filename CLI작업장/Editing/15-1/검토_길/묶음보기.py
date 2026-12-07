import json, collections, sys
R = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-1\검토_길.json', encoding='utf8'))
G = int(sys.argv[1]) if len(sys.argv) > 1 else 50
for k, L_ in R['결함'].items():
    c = collections.Counter(); ex = {}; oth = collections.Counter()
    for e in L_:
        key = (e['x']//G*G, e['z']//G*G); c[key] += 1; ex.setdefault(key, e); oth[e.get('다른작업', '')] += 1
    print('==', k, len(L_), dict(oth))
    for key, v in c.most_common(14):
        e = ex[key]; print('  ', key, v, {kk: vv for kk, vv in e.items() if kk not in ('x', 'z')})
