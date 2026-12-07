import json, collections
p = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토\m_뼈틈.json', encoding='utf8'))
g = collections.defaultdict(list)
for x, y, z, k in p: g[(x//16*16, z//16*16)].append((x, y, z, k))
for k, v in sorted(g.items(), key=lambda t: -len(t[1]))[:12]:
    xs = [a[0] for a in v]; zs = [a[2] for a in v]; ys = [a[1] for a in v]
    print(k, len(v), 'x', min(xs), max(xs), 'z', min(zs), max(zs), 'y', min(ys), max(ys), '틈2칸', sum(a[3] == 2 for a in v), '보기', v[0])
print('합계', len(p), '1칸', sum(a[3] == 1 for a in p), '2칸', sum(a[3] == 2 for a in p))
