"""03-2B1 보정 공통: 수관을 걷어 낸 맨 위 지면 재질로 곧은 재질 경계를 찾는다(설계·검수가 함께 씀).
- fill_under: 줄기 칸·밑동 흙 칸을 가장 가까운 지면 재질로 메운다(판독 지면 gid는 이미 수관 아래 실제 지면이라 수관은 걷힌 상태).
- straight_new: 축 방향 곧은 경계 L칸 이상 중, 절반 넘게 '전'에 없던 것(새 직선)을 센다.
  tol=0: 같은 열(행)에 정확히 이어진 경계. tol=1: 열 x−1..x+1 중 어딘가에 경계가 있는 행이 L행 이상 이어지면(±1칸 흔들린 직선).
  검수 기준: 정확한 직선 16칸 이상 0, ±1칸 직선 32칸 이상 0."""
import numpy as np
from scipy import ndimage as ndi
def fill_under(c, unknown):
    if not unknown.any(): return c
    _, ind = ndi.distance_transform_edt(unknown, return_indices=True)
    return c[ind[0], ind[1]]
def straight_new(c0, c1, m, L=16, tol=1):
    out = []; mask = np.zeros(c1.shape, bool)
    for ax in (1, 0):
        if ax == 1:   # 세로선: 좌우 경계, z 방향으로 이어짐
            e0 = np.zeros(c1.shape, bool); e1 = e0.copy()
            e0[:, :-1] = (c0[:, :-1] != c0[:, 1:]) & m[:, :-1] & m[:, 1:]; e1[:, :-1] = (c1[:, :-1] != c1[:, 1:]) & m[:, :-1] & m[:, 1:]
            run = np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]); perp = 1
        else:         # 가로선: 위아래 경계, x 방향으로 이어짐
            e0 = np.zeros(c1.shape, bool); e1 = e0.copy()
            e0[:-1, :] = (c0[:-1, :] != c0[1:, :]) & m[:-1, :] & m[1:, :]; e1[:-1, :] = (c1[:-1, :] != c1[1:, :]) & m[:-1, :] & m[1:, :]
            run = np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]); perp = 0
        r1 = ndi.maximum_filter1d(e1.view(np.uint8), 2*tol+1, axis=perp).astype(bool)
        r0 = ndi.maximum_filter1d(e0.view(np.uint8), 3, axis=perp).astype(bool)        # '전에 있던 선'은 늘 ±1칸으로 너그럽게 본다
        lab, n = ndi.label(r1, structure=run)
        if n == 0: continue
        ln = np.bincount(lab.ravel()); old = np.bincount(lab.ravel(), weights=r0.ravel())
        k = np.nonzero((ln >= L) & (old < 0.5*ln))[0]; k = k[k > 0]
        if not len(k): continue
        sel = np.isin(lab, k) & e1
        mask |= sel
        cl, nc = ndi.label(np.isin(lab, k), structure=np.ones((3, 3)))    # 이웃 열이 같은 선을 겹쳐 세지 않게 묶음
        for s in ndi.find_objects(cl):
            out.append(dict(축='세로' if ax == 1 else '가로', 길이=int((s[0].stop-s[0].start) if ax == 1 else (s[1].stop-s[1].start)),
                            x=int(s[1].start), z=int(s[0].start), x1=int(s[1].stop), z1=int(s[0].stop)))
    return len(out), out, mask
