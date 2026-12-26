"""26-0 쌍둥이 산 2차 검토 A~D·6·10 고침: 두산손질 → 두산손질2. 산손질.py의 앞(준비)·뒤(블록 쓰기)를 그대로 씀."""
from pathlib import Path
src = Path(__file__).with_name('산손질.py').read_text(encoding='utf8').replace("load('두산오름')", "load('두산손질')").replace('새_두산손질.npz', '새_두산손질2.npz').replace('길_두산손질.npz', '길_두산손질2.npz').replace("'_손질음영.png'", "'_손질2음영.png'").replace('default_rng(268)', 'default_rng(271)')
head, rest = src.split("rework(line([(1683", 1); tail = 'N = np.where(N < ceil'+rest.split('N = np.where(N < ceil', 1)[1]; a, b = tail.split('# 2 강둑 두 칸 턱', 1); tail = a+'# ---- 블록으로'+b.split('# ---- 블록으로', 1)[1]
exec(head)
bx = lambda a, b, c, e: (xx >= a) & (xx <= b) & (zz >= c) & (zz <= e)
def soft(m, w=7): q = np.clip(1-ndi.distance_transform_edt(~m)/w+fd(5, .1)*(~m), 0, 1); return q*q*(3-2*q)
def shift(m, amp, sz):
    """남북으로 곧은 면을 z마다 다르게 동서로 물림"""
    global N
    m = m*fade; s = fd(sz, 1.); s = np.clip(s, -1.7, 1.7)*amp+fd(3, .9); w = ndi.map_coordinates(N, [zz-z0+fd(7, 1.5)*m, xx-x0+s*m], order=1, mode='nearest'); sl = np.hypot(*np.gradient(ndi.gaussian_filter(w, 2))); t = ndi.gaussian_filter(w, (3, 6)); w = w+(t-w)*m*.9+m*np.clip(sl/1.2, 0, 1)*((1-np.abs(fd(5)))*4-2.6); N = np.where(m > .01, w, N)
# 길이 지나는 가장 큰 굴 한 덩어리만 천장으로 지키고, 따로 떨어진 작은 빈틈은 메움
lc, _ = ndi.label(cv); cc = np.bincount(lc.ravel()); cc[0] = 0; cv2 = lc == cc.argmax(); print('굴 덩어리', np.sort(cc)[::-1][:6]); solo = np.zeros_like(al); solo[:, 3735-z0:3800-z0, 1625-x0:1732-x0] = cv & ~cv2; big = np.nonzero(cv2); print('굴 높이', big[0].min()+y0, big[0].max()+y0, 'x', big[2].min()+1625, big[2].max()+1625); sub = np.where(cv2.any(0), cv2.shape[0]-1-np.argmax(cv2[::-1], 0)+y0, -99); ceil = np.full(sh, -99.); ceil[3735-z0:3800-z0, 1625-x0:1732-x0] = sub; ceil = ndi.maximum_filter(ceil, footprint=np.hypot(*np.mgrid[-3:4, -3:4]) < 3.5)+4
pk = solo & bx(1680, 1732, 3740, 3800)[None] & ~trail[None]; print('작은 빈틈 메움', int(pk.sum())); V[pk] = R('stone')
# A 서봉 동남: 손질 앞의 비탈로 되돌리되 결을 줌(네모 기둥·틈 없앰)
O_ = load('두산오름')[0]; Go = (ground(O_)+y0).astype(float); del O_; mA = soft(bx(1688, 1716, 3752, 3790), 9)*np.clip(kd/5, 0, 1); a_, b_ = fd(6, 2.6), fd(6, 2.6); tg = ndi.gaussian_filter(ndi.map_coordinates(Go, [zz-z0+a_, xx-x0+b_], order=1, mode='nearest'), 1.5)+(1-np.abs(fd(6)))*7-5+fd(2, .9); N = N+(tg-N)*mA
# B 벚나무 턱 서쪽 얇은 벽: 걷고 턱에서 물러나는 비탈로
wl = bx(1830, 1862, 3826, 3862); fl = (N <= 59) & (xx > 1842) & (zz > 3834) & wl; fl |= bx(1842, 1850, 3846, 3858); da = ndi.distance_transform_edt(~fl); lim = 58+np.maximum(da-1+fd(6, 1.6), 0)*(1.35+fd(9, .3)); wB = np.clip((26-da)/8, 0, 1)*soft(wl, 4); trunk = trail | ndi.binary_dilation(T['tree'][V[:75-y0]].any(0), iterations=2); hi = (N > lim) & (wB > 0) & ~trunk; N = np.where(hi, N+(lim-N)*wB, N); op = ndi.grey_opening(N, size=(9, 9)); th = wl & (N-op > 3) & ~trunk; N = np.where(th, op+1+fd(3, .8), N)
# C, 6 남북으로 곧은 면
shift(soft(bx(1808, 1826, 3812, 3903), 11), 6, 7); shift(soft(bx(1874, 1888, 3700, 3782), 11), 5, 7)
# D 틈, 10 길 폭
D_ = bx(1754, 1763, 3746, 3763) & ~trail; N = np.where(D_, np.maximum(N, ndi.grey_closing(N, size=(7, 7))-1), N)
for x, z, y in ((1745, 3756, 32), (1746, 3754, 32), (1745, 3754, 33), (1747, 3754, 31), (1747, 3758, 29), (1748, 3758, 28), (1746, 3760, 28), (1747, 3760, 28), (1745, 3759, 31), (1746, 3759, 29)): N[z-z0, x-x0] = y
t0 = '(yy > N[None])] = AIR'; assert tail.count(t0) == 1; tail = tail.replace(t0, '(yy > N[None]) & ~T["tree"][V]] = AIR')
tail = tail.replace('int((F_-N)[sink].max())', 'int((F_-N)[sink].max(initial=0))')
exec(tail)
