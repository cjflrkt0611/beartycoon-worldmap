import sys, collections, struct
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from scipy import ndimage as ndi
def runs(r):
    d = np.diff(np.concatenate([[0], np.asarray(r).astype(np.int8), [0]])); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]; return s, e-s
# --- M9
a, b, (x0, x1, z0, z1, y0, y1) = get('M9'); N = names()
ha, ta = ground(a); hb, tb = ground(b); chg = ha != hb
blade = np.zeros(ha.shape, bool); blade[336-z0:360-z0, 3644-x0:3724-x0] = True
m = (hb+y0 > 240) & ~blade; print('M9 칼날 상자 밖 Y>240', [(int(x+x0), int(hb[z, x]+y0), int(z+z0), N[tb[z, x]]) for z, x in np.argwhere(m)])
for nm, H in (('전', ha), ('후', hb)):
    out = []
    for h in np.unique(H[chg]):
        mm = (H == h); lab, n = ndi.label(mm)
        for i in np.unique(lab[chg & mm]):
            if i == 0: continue
            q = lab == i; tot = int(q.sum())
            if tot > 80:
                zz, xx = np.nonzero(q); out.append((tot, int((q & chg).sum()), int(h+y0), int(xx.mean()+x0), int(zz.mean()+z0), (int(xx.min()+x0), int(xx.max()+x0), int(zz.min()+z0), int(zz.max()+z0))))
    print(' ', nm, '80칸 넘는 평면(전체 칸, 그중 바뀐 열, Y, 중심, 범위)', sorted(out)[::-1])
# 같은 자리의 전 평면: 후 823 덩어리 자리에서 전에 같은 높이였던 칸
mm = (hb == 236-y0); lab, n = ndi.label(mm); sz = ndi.sum(mm, lab, range(1, n+1)); big = lab == 1+np.argmax(sz)
print('  후 가장 큰 Y236 평면', int(big.sum()), '그중 전에도 Y236', int((big & (ha == 236-y0)).sum()), '바뀐 열', int((big & chg).sum()))
lab2, n2 = ndi.label(big & ~chg); print('  바뀐 열을 빼면', n2, '조각', sorted(ndi.sum(big & ~chg, lab2, range(1, n2+1)).astype(int).tolist())[::-1][:6])
# 주변 고원(바뀌지 않은 자리)의 평면 크기 분포(비교용)
out = []
ar = ndi.binary_dilation(chg, iterations=40) & ~ndi.binary_dilation(chg, iterations=2) & ~blade
for h in np.unique(ha[ar]):
    mm = (ha == h) & ar; lab, n = ndi.label(mm); out += ndi.sum(mm, lab, range(1, n+1)).astype(int).tolist()
print('  (비교) 둘레 40칸 안 안 바뀐 땅의 평면 크기 큰 순', sorted(out)[::-1][:10])
# --- M12
a, b, (x0, x1, z0, z1, y0, y1) = get('M12'); N = names()
ha, ta = ground(a); hb, tb = ground(b); chg = (a != b).any(0); na, nb = N[ta], N[tb]
newm = (nb == 'mud') & (na != 'mud')
print('M12 Y70↑ 새 진흙', [(int(x+x0), int(hb[z, x]+y0), int(z+z0)) for z, x in np.argwhere(newm & (hb+y0 >= 71))][:40])
for nm in ('mud', 'grass_block'):
    for tag, t in (('전', na), ('후', nb)):
        full = (t == nm); lf, nf = ndi.label(full); szf = ndi.sum(full, lf, range(1, nf+1)); small = np.isin(lf, 1+np.nonzero(szf < 12)[0]) & ndi.binary_dilation(chg, iterations=2)
        print(' ', nm, tag, '12칸 미만 덩어리 칸', int(small.sum()), [(int(x+x0), int(z+z0)) for z, x in np.argwhere(small)])
print('  x=1308 z=3992 전→후', na[3992-z0, 1308-x0], nb[3992-z0, 1308-x0], '둘레 5x5 후', nb[3990-z0:3995-z0, 1306-x0:1311-x0].tolist())
print('  덩어리별 바뀐 열 x 범위의 끝에서 남북 곧은 경계: x2176 z3985–3998 후 재질', [(nb[z-z0, 2175-x0][:3], nb[z-z0, 2176-x0][:3], nb[z-z0, 2177-x0][:3], nb[z-z0, 2178-x0][:3], nb[z-z0, 2179-x0][:3]) for z in range(3985, 3999)])
# --- M15
a, b, (x0, x1, z0, z1, y0, y1) = get('M15'); lv = tab(lambda n: n == 'lava')
nonair = ~tab(AIRF)[b]; ht = b.shape[0]-1-np.argmax(nonair[::-1], 0); top = np.take_along_axis(b, ht[None], 0)[0]; L = lv[top]
for z in range(1082-z0, 1110-z0):
    s, l = runs(L[z]); i = np.argmax(l)
    if l[i] >= 36: print('M15 후 긴 용암 줄 z', z+z0, 'x', int(s[i]+x0), int(s[i]+l[i]-1+x0), '길이', int(l[i]))
print(' 수로 표면 용암 Y(열 x 별 중앙값)', {int(x+x0): int(np.median(ht[1082-z0:1110-z0, x][L[1082-z0:1110-z0, x]])+y0) for x in range(1120-x0, 1269-x0, 8) if L[1082-z0:1110-z0, x].any()})
# 새 다리 옆에 남은 용암이 다리보다 높은가(넘쳐 보이나)
ch = (a != b).any(0); print(' 바뀐 열 맨 위 Y 범위', int(ht[ch].min()+y0), int(ht[ch].max()+y0))
# --- M14 반점 좌표
for k in ('M14N', 'M14W'):
    a, b, (x0, x1, z0, z1, y0, y1) = get(k); N = names(); ha, ta = ground(a); hb, tb = ground(b); nb = N[tb]; chg = (a != b).any(0); zone = ndi.binary_dilation(chg, iterations=30)
    for nm in ('podzol', 'gravel', 'grass_block'):
        m = nb == nm; lab, n = ndi.label(m, np.ones((3, 3))); sz = ndi.sum(m, lab, range(1, n+1)); small = np.isin(lab, 1+np.nonzero(sz < 12)[0]) & zone
        l2, n2 = ndi.label(small, np.ones((3, 3)))
        print(k, nm, '12칸 미만 외톨이(8방) 조각', n2, [(int(c[1]+x0), int(hb[int(c[0]), int(c[1])]+y0+1), int(c[0]+z0), int(s)) for c, s in zip(ndi.center_of_mass(small, l2, range(1, n2+1)), ndi.sum(small, l2, range(1, n2+1)))][:14])
# --- M2 원래 뜬 자갈
a, b, (x0, x1, z0, z1, y0, y1) = get('M2'); N = names(); gv = tab(lambda n: n == 'gravel'); air = tab(AIRF)
f = gv[b][1:] & air[b[:-1]]; print('M2 밑 빈 자갈(원래부터)', [(int(x+x0), int(y+1+y0), int(z+z0)) for y, z, x in np.argwhere(f)])
# --- 청크 태그
import json
cnt = collections.Counter(); ft = []
for fn in sorted(p.name for p in POST.glob('r.*.mca')):
    ra = (PRE/fn).read_bytes(); rb = (POST/fn).read_bytes()
    if ra == rb: continue
    for i in range(1024):
        pa = io.payload(ra, i); pb = io.payload(rb, i)
        if pa == pb: continue
        A = io.parse(pa)[1]; B = io.parse(pb)[1]
        cnt['isLightOn 후=%s' % (io.gint(B, 'isLightOn') if 'isLightOn' in B else '없음')] += 1
        cnt['isLightOn 전=%s' % (io.gint(A, 'isLightOn') if 'isLightOn' in A else '없음')] += 1
        cnt['Status 후=%s' % B['Status'][1]] += 1
        cnt['DataVersion %s→%s' % (io.gint(A, 'DataVersion'), io.gint(B, 'DataVersion'))] += 1
        for s in B['sections'][1][1]:
            for k in ('SkyLight', 'BlockLight'):
                if k in s: cnt['후 남은 '+k] += 1
        for s in A['sections'][1][1]:
            for k in ('SkyLight', 'BlockLight'):
                if k in s: cnt['전 '+k] += 1
        if A.get('fluid_ticks') != B.get('fluid_ticks'):
            ft.append((fn, io.gint(B, 'xPos'), io.gint(B, 'zPos'), len(A['fluid_ticks'][1][1]), len(B['fluid_ticks'][1][1]), [(e['i'][1], io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')) for e in A['fluid_ticks'][1][1]][:6]))
        for k in ('block_ticks', 'PostProcessing', 'block_entities'):
            if k in A and A[k] != B.get(k): cnt[k+' 다름'] += 1
        if 'PostProcessing' in B and any(len(x) for x in B['PostProcessing'][1][1] if not isinstance(x, bytes)): cnt['PostProcessing 있음'] += 1
        if 'fluid_ticks' in B and len(B['fluid_ticks'][1][1]): cnt['fluid_ticks 있는 청크(후)'] += 1
print('청크 태그', dict(cnt)); print('fluid_ticks 다른 청크', ft)
