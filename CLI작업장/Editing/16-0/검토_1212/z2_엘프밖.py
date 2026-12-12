from lib import *
W = {(c['x'], c['y'], c['z']) for c in cells('엘프고리길')}; t = collections.Counter(); o = []
for f in sorted(bk('엘프고리길').glob('*.mca')):
    a, b = [int(v) for v in f.name.split('.')[1:3]]; rb = f.read_bytes(); rn = (SNAP/f.name).read_bytes()
    for i in range(1024):
        pb, pn = io.payload(rb, i), io.payload(rn, i)
        if pb == pn: continue
        vb, vn = io.chunk_volume(io.parse(pb)[1]), io.chunk_volume(io.parse(pn)[1])
        for y, z, x in np.argwhere(vb != vn):
            k = (a*512+i%32*16+int(x), int(y)-64, b*512+i//32*16+int(z))
            if k in W: continue
            g = {N[vb[y,z,x]], N[vn[y,z,x]]} == {'grass_block', 'dirt'}; ins = 530 <= k[0] <= 565 and 2715 <= k[2] <= 2770; t[('잔디흙' if g else '그밖', '장치자리' if ins else '다른곳')] += 1
            if not g and not ins: o.append((k, N[vb[y,z,x]], N[vn[y,z,x]]))
print(t, o[:20])
