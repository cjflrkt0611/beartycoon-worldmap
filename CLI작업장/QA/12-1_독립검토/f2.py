import sys, collections, struct
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from scipy import ndimage as ndi
a, b, (x0, x1, z0, z1, y0, y1) = get('M15'); K = io.REG.keys
def short(i):
    k = K[i].replace('minecraft:', ''); return k.replace('lava[level=', 'L').replace(']', '') if 'lava' in k else k[:6]
print('M15 단면 z=1095, x 1150–1200 (후): 열마다 위에서 아래로 비공기 6칸')
for x in list(range(1150, 1172, 2))+list(range(1186, 1196, 2)):
    col = b[:, 1095-z0, x-x0]; nz = np.nonzero(~tab(AIRF)[col])[0]; top = nz.max()
    print('  x', x, 'Y', top+y0, [short(col[y]) for y in range(top, top-5, -1)], '| 전', [short(a[y, 1095-z0, x-x0]) for y in range(top, top-5, -1)])
lv0 = tab(lambda n: n == 'lava'); src = np.array([k == 'minecraft:lava[level=0]' for k in K]+[False])
ch = (1082-z0, 1110-z0, 1125-x0, 1237-x0)
sub = b[:, ch[0]:ch[1], ch[2]:ch[3]]
print('수로(x1125–1236 z1082–1109) 용암 상태', collections.Counter(short(i) for i in sub[lv0[sub]].tolist()))
s = src[sub]; print('  근원(level 0) 칸', int(s.sum()), 'x 분포(16칸)', dict(sorted(collections.Counter(((np.nonzero(s)[2]+1125)//16*16).tolist()).items())))
# 수로 용암 두께
th = lv0[sub].sum(0); print('  열별 용암 두께 분포', dict(sorted(collections.Counter(th[th > 0].tolist()).items())))
# 예약 틱이 있는 수로 청크(전·후)
for d, nm in ((PRE, '전'), (POST, '후')):
    r = raw(d, 2, 2); out = {}
    for cz in range(1082 >> 4, (1109 >> 4)+1):
        for cx in range(1125 >> 4, (1236 >> 4)+1):
            root = io.parse(io.payload(r, (cx & 31)+(cz & 31)*32))[1]; out[(cx*16, cz*16)] = len(root['fluid_ticks'][1][1])
    print('  예약 유체 틱 수(청크 시작 x,z)', nm, out)
# --- M14 덮개·바이옴
for k in ('M14N', 'M14W'):
    a, b, (x0, x1, z0, z1, y0, y1) = get(k); N = names(); ha, ta = ground(a); hb, tb = ground(b); na, nb = N[ta], N[tb]
    chcol = (a != b).any(0); zone = ndi.binary_dilation(chcol, iterations=40)
    up = np.take_along_axis(b, np.minimum(hb+1, b.shape[0]-1)[None], 0)[0]; pl = tab(lambda n: PLANT(n))[up]
    upa = np.take_along_axis(a, np.minimum(ha+1, a.shape[0]-1)[None], 0)[0]; pla = tab(lambda n: PLANT(n))[upa]
    ng = (nb == 'grass_block') & (na != 'grass_block'); og = (na == 'grass_block') & zone
    print(k, '덮개율: 새 잔디 %.2f%% (칸 %d) | 원래 잔디(둘레 40칸) %.2f%% (칸 %d) | 전 띠 재질 위 %.2f%%' % (100*pl[ng].mean(), ng.sum(), 100*pl[og].mean(), og.sum(), 100*pla[np.isin(na, ['podzol', 'gravel']) & zone].mean()))
    # 바이옴(지표 칸)
    bio = np.full(hb.shape, -1, np.int32)
    for cz in range(z0 >> 4, ((z1-1) >> 4)+1):
        for cx in range(x0 >> 4, ((x1-1) >> 4)+1):
            ax0, az0 = cx*16, cz*16
            sx0, sx1 = max(x0, ax0), min(x1, ax0+16); sz0, sz1 = max(z0, az0), min(z1, az0+16)
            if not chcol[sz0-z0:sz1-z0, sx0-x0:sx1-x0].any() and (cx+cz) % 3: continue
            r = raw(POST, cx >> 5, cz >> 5); root = io.parse(io.payload(r, (cx & 31)+(cz & 31)*32))[1]; cb = io.chunk_biomes(root)
            sec = (64+64)//16  # Y64 → 섹션 인덱스 8
            g = cb[sec].reshape(4, 4, 4)[0]  # y 칸 0 (Y64–67), [z,x]
            full = np.repeat(np.repeat(g, 4, 0), 4, 1)
            bio[sz0-z0:sz1-z0, sx0-x0:sx1-x0] = full[sz0-az0:sz1-az0, sx0-ax0:sx1-ax0]
    BN = np.array(io.BIO.names+['?'])
    print('  새 잔디 칸 바이옴', collections.Counter(BN[bio[ng]]).most_common(5)); print('  원래 잔디 칸 바이옴(읽은 청크)', collections.Counter(BN[bio[og & (bio >= 0)]]).most_common(5))
# --- M17 덮개
a, b, (x0, x1, z0, z1, y0, y1) = get('M17'); N = names(); ha, ta = ground(a); hb, tb = ground(b); na, nb = N[ta], N[tb]
up = np.take_along_axis(b, np.minimum(hb+1, b.shape[0]-1)[None], 0)[0]; pl = tab(PLANT)[up]
ng = (nb == 'grass_block') & (na != 'grass_block'); og = (na == 'grass_block')
print('M17 덮개율 새 잔디 %.2f%% | 원래 잔디 %.2f%%' % (100*pl[ng].mean(), 100*pl[og].mean()))
