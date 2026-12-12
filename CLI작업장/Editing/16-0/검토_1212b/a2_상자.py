from lib import *
_, root = io.parse(gzip.decompress((SD/'command_storage.dat').read_bytes())); bx = []; log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
print(len(log), list(log[0].keys()))
def g4(b): g = [io.gint(b, q) for q in ('x1','z1','x2','z2')]; return min(g[0],g[2]), min(g[1],g[3]), max(g[0],g[2]), max(g[1],g[3])
for e in log:
    lab = '/'.join(str(e[q][1]) for q in ('label','id','n','name') if q in e)
    for q in ('box','ex'):
        if q in e:
            try: bx.append((q, lab, *g4(e[q][1])))
            except Exception as er: print('못 읽음', q, lab, er)
print('상자', collections.Counter(b[0] for b in bx)); S = {}
for tag in TAGS:
    xz = np.unique(cells(tag)[:, [0,2]], axis=0); h = []
    for q in bx:
        dx = np.maximum(np.maximum(q[2]-xz[:,0], xz[:,0]-q[4]), 0); dz = np.maximum(np.maximum(q[3]-xz[:,1], xz[:,1]-q[5]), 0); d = np.maximum(dx, dz)
        if d.min() <= 8: h.append((q, int(d.min()), int((d == 0).sum())))
    S[tag] = h; print(tag, '상자 안에 쓴 것', [a for a in h if a[1] == 0], '1–8칸', [(a[0][0], a[0][1], a[0][2:], a[1]) for a in h if a[1]])
json.dump(S, open(HERE/'a2_상자.json','w',encoding='utf8'), ensure_ascii=False, indent=1)
