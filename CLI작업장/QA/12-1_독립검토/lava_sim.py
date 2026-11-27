"""M15: 용암이 게임에서 다시 흐른 뒤의 모습을 어림하는 단순 모형(검토용).
규칙(자바판 용암, 오버월드): 근원 양 8, 옆으로 2씩 줄어듦(떨어져 닿은 칸에서는 7부터), 아래가 비면 아래로만 흐름,
근원이 닿지 않는 흐르는 용암은 사라짐. 낮은 쪽 찾아 흐르는 치우침·시간 차는 넣지 않았다(퍼짐을 넉넉히 잡는 쪽)."""
import sys, collections, heapq
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from PIL import Image
a, b, (x0, x1, z0, z1, y0, y1) = get('M15'); K = io.REG.keys
src_t = np.array([k == 'minecraft:lava[level=0]' for k in K]+[False]); lav_t = tab(lambda n: n == 'lava'); pas_t = tab(lambda n: AIRF(n) or PLANT(n) or n in ('lava', 'fire'))
def runs(r):
    d = np.diff(np.concatenate([[0], np.asarray(r).astype(np.int8), [0]])); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]; return e-s
def sim(V):
    src = src_t[V].copy(); lav = lav_t[V]
    # 상자 가장자리 면에 걸친 용암은 밖에서 계속 들어오는 것으로 본다
    edge = np.zeros(V.shape, bool); edge[:, 0] = edge[:, -1] = edge[:, :, 0] = edge[:, :, -1] = True; edge[-1] = True
    src |= lav & edge
    pas = pas_t[V] & ~src
    A = np.zeros(V.shape, np.int8); F = np.zeros(V.shape, bool); A[src] = 8
    q = collections.deque(map(tuple, np.argwhere(src))); Y, Z, X = V.shape
    while q:
        y, z, x = q.popleft(); am = A[y, z, x]; f = F[y, z, x]; s = src[y, z, x]
        down = y > 0 and (pas[y-1, z, x] or src[y-1, z, x])
        if y > 0 and pas[y-1, z, x] and not (A[y-1, z, x] == 8 and F[y-1, z, x]):
            A[y-1, z, x] = 8; F[y-1, z, x] = True; q.append((y-1, z, x))
        if s or not down:
            side = 7 if f else am-2
            if side > 0:
                for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    zz, xx = z+dz, x+dx
                    if 0 <= zz < Z and 0 <= xx < X and pas[y, zz, xx] and A[y, zz, xx] < side:
                        A[y, zz, xx] = side; q.append((y, zz, xx))
    return A > 0
out = {}
for nm, V in (('전', a), ('후', b)):
    L = sim(V); solid = ~pas_t[V] | src_t[V]
    occ = solid | L; top = occ.shape[0]-1-np.argmax(occ[::-1], 0); toplava = np.take_along_axis(L, top[None], 0)[0]
    file_top = np.take_along_axis(lav_t[V], (V.shape[0]-1-np.argmax((~tab(AIRF)[V])[::-1], 0))[None], 0)[0]
    res = {z+z0: int(runs(toplava[z, 1125-x0:1237-x0]).max()) if toplava[z, 1125-x0:1237-x0].any() else 0 for z in range(1082-z0, 1110-z0)}
    ch = (slice(1082-z0, 1110-z0), slice(1125-x0, 1237-x0))
    print(nm, '모형 뒤: 수로 표면 용암 열', int(toplava[ch].sum()), '(파일 그대로', int(file_top[ch].sum()), ') | 줄별 가장 긴 용암', res, '최대', max(res.values()))
    print('   파일에는 있는데 모형에서 사라지는 표면 용암 열', int((file_top & ~toplava)[ch].sum()), '| 새로 덮이는 열', int((toplava & ~file_top)[ch].sum()))
    out[nm] = (toplava, top, V)
    if nm == '후':
        chg = (a != b).any(0); print('   새 굳은 열 603 가운데 용암이 다시 덮는 열', int((toplava & chg).sum()))
        # 수로 밖(둑 너머)로 새로 번지는 열
        ft_a = out['전'][0]; print('   전 모형에는 없고 후 모형에만 용암이 닿는 열(전체 상자)', int((toplava & ~ft_a).sum()), '그중 수로 밖', int(((toplava & ~ft_a) & ~np.pad(np.ones((28, 112), bool), ((1082-z0, z1-1110), (1125-x0, x1-1237)))).sum()))
def img(toplava, top, V):
    h, t = ground(V); im = np.zeros(t.shape+(3,), np.float32)+110
    N = names()[t]; im[N == 'blackstone'] = (42, 38, 46); im[N == 'basalt'] = (82, 82, 92); im[N == 'smooth_basalt'] = (64, 64, 70)
    sh = np.clip(1+0.08*(h-np.roll(h, 1, 1)), .6, 1.3)[..., None]; im = im*sh; im[toplava] = (245, 120, 20)
    im = np.clip(im, 0, 255).astype(np.uint8)[1070-z0:1120-z0, 1120-x0:1262-x0]
    return Image.fromarray(im).resize((im.shape[1]*5, im.shape[0]*5), Image.NEAREST)
ia, ib = img(*out['전']), img(*out['후']); o = Image.new('RGB', (ia.width, ia.height*2+6), (255, 255, 255)); o.paste(ia, (0, 0)); o.paste(ib, (0, ia.height+6)); o.save(OUT/'M15_용암모형_위_전후.png')
