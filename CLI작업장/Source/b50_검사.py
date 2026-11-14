"""05-0 인위적 무늬 자동 검사(지면 재질·바이옴 공용). 전체 맵 목록(실측)과 시험 구역 검수가 같은 함수를 쓴다.
재질 묶음 GRP: 0 길·구조물·물(검사 밖) 1 잔디·흙 2 거친 흙 3 암반 4 눈·얼음 5 진흙 6 포드졸 7 자갈 8 점토 9 이끼 10 모래 11 테라코타 12 화산암
검사
 - lines   : 축 방향 곧은 재질 경계(정확 16칸↑, ±1칸 32칸↑) — b21보정_직선.straight_new 와 같은 계산
 - blobs   : 둥근·기하 도형(원형도 0.85↑ 이고 볼록도 0.95↑, 면적 150–40000)
 - grid4   : 4칸 격자 비율(x%4==0 또는 z%4==0 경계 밀도 ÷ 나머지)
 - mirror  : 32칸 창 좌우·상하 거울 상관 0.8↑ 창 비율(sym4.py 방식, ±8칸 축 이동)
 - repeat  : 자기상관 반복 봉우리(64칸 창, 중심 밖 봉우리 0.6↑)
 - bands   : 등고선 띠(평균 폭 4 미만, 길이 40↑, 덩어리 안 지면 높이 표준편차 1.5 미만)
 - specks  : 지름 8 미만 낱개 반점(50칸 미만 덩어리), 외딴 덩어리(600칸 미만)"""
import numpy as np
from scipy import ndimage as ndi
from b21보정_직선 import straight_new
GRPN = {1: '잔디·흙', 2: '거친 흙', 3: '암반', 4: '눈·얼음', 5: '진흙', 6: '포드졸', 7: '자갈', 8: '점토', 9: '이끼', 10: '모래', 11: '테라코타', 12: '화산암'}
def lines(c, m, c0=None, L=16, tol=0):
    if c0 is None: c0 = np.zeros_like(c)
    return straight_new(c0, c, m, L=L, tol=tol)
def lines_all(c, m, c0=None):
    n0, o0, k0 = lines(c, m, c0, 16, 0); n1, o1, k1 = lines(c, m, c0, 32, 1)
    return n0, n1, o0+o1, k0 | k1
def blobs(c, m, classes=None, amin=150, amax=40000):
    out = []
    classes = classes or [k for k in np.unique(c[m]) if k not in (0, 1)]
    for k in classes:
        lab, n = ndi.label((c == k) & m)
        if n == 0: continue
        sz = np.bincount(lab.ravel())
        sl = ndi.find_objects(lab)
        for j in np.nonzero((sz >= amin) & (sz <= amax))[0]:
            if j == 0: continue
            s = sl[j-1]; b = lab[s] == j
            e = (b[:, 1:] != b[:, :-1]).sum()+(b[1:, :] != b[:-1, :]).sum()+b[:, 0].sum()+b[:, -1].sum()+b[0, :].sum()+b[-1, :].sum()
            P = e*np.pi/4; A = sz[j]
            circ = 4*np.pi*A/max(P*P, 1)
            if circ < 0.85: continue
            # 볼록도: 행마다 왼·오 끝 사이를 채운 면적 대비(가로·세로 모두)
            rows = b.any(1); fillr = 0
            for r in np.nonzero(rows)[0]:
                xs = np.nonzero(b[r])[0]; fillr += xs[-1]-xs[0]+1
            cols = b.any(0); fillc = 0
            for q in np.nonzero(cols)[0]:
                zs = np.nonzero(b[:, q])[0]; fillc += zs[-1]-zs[0]+1
            solid = A/max(fillr, fillc)
            if solid < 0.95: continue
            zz, xx = np.nonzero(b)
            out.append(dict(재질=GRPN.get(int(k), str(k)), 면적=int(A), 원형도=round(float(circ), 2), 볼록도=round(float(solid), 3),
                            x=int(s[1].start+xx.mean()), z=int(s[0].start+zz.mean())))
    return out
def grid4(c, m, ox=0, oz=0):
    ex = (c[:, 1:] != c[:, :-1]) & m[:, 1:] & m[:, :-1]; ez = (c[1:, :] != c[:-1, :]) & m[1:, :] & m[:-1, :]
    xs = (np.arange(ex.shape[1])+ox+1) % 4 == 0; zs = (np.arange(ez.shape[0])+oz+1) % 4 == 0
    on = ex[:, xs].mean()+ez[zs, :].mean(); off = ex[:, ~xs].mean()+ez[~zs, :].mean()
    return float(on/max(off, 1e-9)) if off > 0 else 1.0
def mirror(f, m=None, w=32, thr=0.8):
    """f: float 0/1 장. 반환 (창 수, 0.8↑ 비율, 0.8↑ 창 중심 목록)"""
    f = f.astype(np.float32); H_, W_ = f.shape
    res = []; hits = []
    for z in range(0, H_-w, w//2):
        for x in range(8, W_-w-8, w//2):
            if m is not None and m[z:z+w, x:x+w].mean() < 0.8: continue
            best = -1
            for flipax in (1, 0):
                for d in range(-8, 9, 2):
                    if flipax == 1: win = f[z:z+w, x+d:x+d+w]
                    else:
                        if z+d < 0 or z+d+w > H_: continue
                        win = f[z+d:z+d+w, x:x+w]
                    a = win-win.mean()
                    if a.std() < 0.2: continue
                    best = max(best, float((a*(np.flip(win, flipax)-win.mean())).mean()/a.var()))
            if best > -1:
                res.append(best)
                if best >= thr: hits.append((x+w//2, z+w//2, round(best, 2)))
    res = np.array(res)
    return len(res), float((res >= thr).mean()) if len(res) else 0.0, hits
def repeat(f, m=None, w=64):
    """자기상관 반복: 64칸 창에서 중심(±6칸) 밖 자기상관 봉우리 0.6↑ 창 비율"""
    f = f.astype(np.float32); H_, W_ = f.shape; cnt = 0; hit = 0; hits = []
    for z in range(0, H_-w+1, w//2):
        for x in range(0, W_-w+1, w//2):
            if m is not None and m[z:z+w, x:x+w].mean() < 0.8: continue
            a = f[z:z+w, x:x+w]; a = a-a.mean()
            if a.std() < 0.2: continue
            F = np.fft.rfft2(a, s=(2*w, 2*w)); ac = np.fft.irfft2(F*np.conj(F))[:w, :w]
            ac = np.fft.fftshift(np.fft.irfft2(F*np.conj(F)))
            c0 = ac[w, w]; ac = ac/c0
            yy, xx = np.mgrid[-w:w, -w:w]; far = (np.hypot(yy, xx) > 12) & (np.hypot(yy, xx) < w*0.6)
            cnt += 1
            pk = ac[far].max()
            if pk >= 0.6: hit += 1; hits.append((x+w//2, z+w//2, round(float(pk), 2)))
    return cnt, (hit/cnt if cnt else 0.0), hits
def bands(c, g, m, classes=None):
    out = []
    classes = classes or [k for k in np.unique(c[m]) if k not in (0, 1)]
    for k in classes:
        lab, n = ndi.label((c == k) & m, structure=np.ones((3, 3)))
        if n == 0: continue
        sz = np.bincount(lab.ravel()); sl = ndi.find_objects(lab)
        for j in np.nonzero(sz >= 60)[0]:
            if j == 0: continue
            s = sl[j-1]; b = lab[s] == j
            e = (b[:, 1:] != b[:, :-1]).sum()+(b[1:, :] != b[:-1, :]).sum()
            width = 2*sz[j]/max(e, 1)
            length = max(s[0].stop-s[0].start, s[1].stop-s[1].start)
            if width >= 4 or length < 40: continue
            gs = g[s][b]
            if gs.std() >= 1.5: continue
            zz, xx = np.nonzero(b)
            out.append(dict(재질=GRPN.get(int(k), str(k)), 칸=int(sz[j]), 폭=round(float(width), 1), 길이=int(length), 높이=int(np.median(gs)),
                            x=int(s[1].start+xx.mean()), z=int(s[0].start+zz.mean())))
    return out
def specks(c, m, changed=None, small=50, iso=600):
    """changed 가 있으면 바뀐 칸이 든 덩어리만. 반환 (50칸 미만 수, 600칸 미만 외딴 덩어리 수, 목록)"""
    ns = 0; ni = 0; lst = []
    for k in [k for k in np.unique(c[m]) if k != 0]:
        lab, n = ndi.label((c == k) & m)
        if n == 0: continue
        sz = np.bincount(lab.ravel())
        if changed is not None:
            hasc = np.bincount(lab.ravel(), weights=changed.ravel().astype(float)) > 0
        else:
            hasc = np.ones(len(sz), bool)
        hasc[0] = False
        a = np.nonzero(hasc & (sz < small))[0]; b = np.nonzero(hasc & (sz >= small) & (sz < iso))[0]
        ns += len(a); ni += len(b)
        if changed is not None and len(a)+len(b):
            for j in list(a)[:20]+list(b)[:20]:
                zz, xx = np.nonzero(lab == j); lst.append(dict(재질=GRPN.get(int(k), str(k)), 칸=int(sz[j]), x=int(xx.mean()), z=int(zz.mean())))
    return ns, ni, lst
def biome_lines(bio4, m4, L=16, tol=0):
    """바이옴 4칸 격자 곧은 경계(4칸 단위 L칸 = 4L 블록)"""
    return straight_new(np.zeros_like(bio4), bio4, m4, L=L, tol=tol)
def biome_islands(bio4, m4, mincells=49):
    """28×28 블록(=7×7 칸 = 49칸) 미만 바이옴 섬 수(4칸 격자, 4이웃)"""
    out = []
    for k in np.unique(bio4[m4]):
        lab, n = ndi.label((bio4 == k) & m4)
        if n == 0: continue
        sz = np.bincount(lab.ravel())
        for j in np.nonzero(sz < mincells)[0]:
            if j == 0: continue
            zz, xx = np.nonzero(lab == j); out.append(dict(바이옴=int(k), 칸=int(sz[j]), x=int(xx.mean()*4), z=int(zz.mean()*4)))
    return out
