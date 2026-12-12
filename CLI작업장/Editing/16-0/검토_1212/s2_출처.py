from lib import *
R = json.load(open(HERE/'s1_결과.json', encoding='utf8'))
# 아칼라 기록 밖 = 멜레멜레가 뒤에 쓴 칸?
mel = {(c['x'], c['y'], c['z']): ps(c['후']) for c in cells('섬나무_멜레멜레')}
ak = {(c['x'], c['y'], c['z']) for c in cells('섬나무_아칼라')}
n = tot = 0
for f in sorted(bk('섬나무_아칼라').glob('*.mca')):
    a, b = [int(v) for v in f.name.split('.')[1:3]]; rb = f.read_bytes(); rn = (SNAP/f.name).read_bytes()
    for i in range(1024):
        pb, pn = io.payload(rb, i), io.payload(rn, i)
        if pb == pn: continue
        vb, vn = io.chunk_volume(io.parse(pb)[1]), io.chunk_volume(io.parse(pn)[1]); X, Z = a*512+i % 32*16, b*512+i//32*16
        for y, z, x in np.argwhere(vb != vn):
            k = (int(X+x), int(y-64), int(Z+z))
            if k in ak: continue
            tot += 1; n += mel.get(k) == vn[y, z, x]
print('아칼라 기록밖', tot, '멜레멜레 설계와 같음', n)
# 엘프·평야 grass→dirt 위에 무엇?
for tag in ('엘프고리길', '평야_합친'):
    up = collections.Counter(); W = {(c['x'], c['y'], c['z']): ps(c['후']) for c in cells(tag)}
    ex = [tuple(e[:3]) for e in R[tag]['다른예']]
    for x, y, z in ex:
        V, o = box(SNAP, x, z, x, z); up[(K[V[y+64, z-o[1], x-o[0]]].split(':')[1][:14], N[V[y+65, z-o[1], x-o[0]]])] += 1
    print(tag, up)
