"""16-0 늪마을 2: 판독에서 집 자리·들머리·인공 블록·설치 상자 살펴보기(읽기만)."""
import sys, json, collections
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\늪마을')
import m0_공통 as M
W = M.World()
print('블록 종류:', W.keys)
H = [('1 필사 공방', 1990, 4182, 13, 11), ('2 북쪽 물가', 2030, 4121, 9, 8), ('3 먼 물 위', 2060, 4166, 8, 9), ('4 나루', 2049, 4210, 7, 9),
     ('5 섬 북쪽', 2075, 4238, 9, 7), ('6 남쪽 물굽이', 2013, 4300, 7, 7), ('7 학원 쪽 물굽이', 1996, 4336, 8, 10), ('8 그물 창고', 2101, 4298, 6, 8)]
for nmh, hx, hz, w, l in H:
    x0, z0 = hx-w//2-3, hz-l//2-3; x1, z1 = x0+w+5, z0+l+5
    hg = W.hg[z0-W.Z0:z1-W.Z0+1, x0-W.X0:x1-W.X0+1]; wet = W.wet[z0-W.Z0:z1-W.Z0+1, x0-W.X0:x1-W.X0+1]
    wy = W.wy[z0-W.Z0:z1-W.Z0+1, x0-W.X0:x1-W.X0+1]
    print(nmh, '땅', hg.min(), hg.max(), '물칸', int(wet.sum()), '/', wet.size, '물위', set(wy[wet].tolist()))
    for z in range(z0, z1+1):
        print('  ', z, ''.join((({64: '~', 63: '=', 65: '-'}.get(int(W.hg[z-W.Z0, x-W.X0]), '_')) if W.wet[z-W.Z0, x-W.X0] else str(W.hg[z-W.Z0, x-W.X0] % 10)) for x in range(x0, x1+1)))
# 인공 블록(자연 아님·단단함)
art = collections.Counter(); pos = collections.defaultdict(list)
v = W.v
for i, n in enumerate(W.names):
    if W.issolid[i] and not W.isnat[i]:
        c = np.argwhere(v == i); art[n] = len(c)
        for y, z, x in c[:4000]: pos[n].append((int(x+W.X0), int(y+W.Y0), int(z+W.Z0)))
print('인공(자연 재질 아님) 블록:', dict(art))
for n, p in pos.items():
    p = np.array(p); print(' ', n, 'x', p[:, 0].min(), p[:, 0].max(), 'z', p[:, 2].min(), p[:, 2].max(), 'y', p[:, 1].min(), p[:, 1].max())
bx = json.load(open(M.WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
hit = [b for b in bx if b['box'][2] >= W.X0-20 and b['box'][0] <= W.X1+20 and b['box'][3] >= W.Z0-20 and b['box'][1] <= W.Z1+20]
print('설치 상자(+20칸) 걸림:', [(b['label'], b['box']) for b in hit])
# 흙길
P = (W.topname == 'dirt_path')
zz, xx = np.nonzero(P); print('흙길 칸', P.sum(), 'x', xx.min()+W.X0, xx.max()+W.X0)
for (x, z) in ((1909, 4138), (1906, 4206), (1845, 4318)):
    print('들머리', x, z, '근처 흙길', [(int(a+W.X0), int(b+W.Z0), int(W.hg[b, a])) for b, a in zip(*np.nonzero(P[z-W.Z0-4:z-W.Z0+5, x-W.X0-6:x-W.X0+7]))][:5])
