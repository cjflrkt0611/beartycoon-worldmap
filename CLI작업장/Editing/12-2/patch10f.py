s = open('M10b.py', encoding='utf8').read()
s = s.replace("    P_ = dict(PLAN[tag]);\n    if seed is not None: P_['seed'] = seed\n bn = [str(s) for s in d['biomes']]", "    P_ = dict(PLAN[tag])\n    if seed is not None: P_['seed'] = seed\n    bn = [str(s) for s in d['biomes']]")
s = s.replace("'작은안': dict(", "'작은안': dict(rimkeep=0.40, ").replace("'큰안': dict(", "'큰안': dict(rimkeep=0.25, ")
# 테두리 현무암 띠 끊기
s = s.replace("    return dict(B=B, B2=B2, bn=bn,", """    # --- 원판 테두리를 따라 도는 현무암·자갈 띠 끊기(높이 그대로, 지면 재질만): 평지·용암 40칸 밖·화산 중심에서 560칸 밖
    names = [str(s_) for s_ in D1['names']]; sA = D1['surf_after_A']; G = d['ground'].astype(np.float32)
    gy, gx = np.gradient(G); sraw = np.hypot(gx, gy)
    zz, xx = np.mgrid[0:G.shape[0], 0:G.shape[1]]; rc = np.hypot(xx+x0-1080, zz+z0-1114)
    lava = (d['fluid'] > d['ground']) & d['lava']; dl = nd.distance_transform_edt(~lava)
    rimmat = np.isin(sA, [names.index(x) for x in ('basalt', 'smooth_basalt', 'gravel', 'blackstone') if x in names])
    rimz = rimmat & (rc > 560) & (dl > 40) & (G < 76) & (sraw < 0.6) & (d['fluid'] <= d['ground']) & ~nd.binary_dilation(d['art'], iterations=3) & ~d['trunk']
    lab, k = nd.label(rimmat & (rc > 560)); szr = np.bincount(lab.ravel()); rimz &= szr[lab] >= 400          # 띠처럼 큰 덩어리만(작은 바위 무리는 그대로)
    nr = fbm(G.shape, 34, P_['seed']+5, 3); thr = np.quantile(nr[rimz], 1-P_['rimkeep']) if rimz.any() else 1
    rimconv = rimz & (nr <= thr)
    rimconv = drop_small(rimconv, 12); left = rimz & ~rimconv; rimconv |= left & ~drop_small(left, 12)
    surf2 = sA.copy(); surf2[rimconv] = names.index('grass_block')
    return dict(surf=surf2, rimconv=rimconv, rimz=rimz, B=B, B2=B2, bn=bn,""")
s = s.replace("names = [str(s) for s in D1['names']]; sA = D1['surf_after_A']; G = d['ground'].astype(np.float32); gy, gx = np.gradient(G); flat = np.hypot(gx, gy) < 0.3", "names = [str(s) for s in D1['names']]; sA = Dz['surf']; G = d['ground'].astype(np.float32); gy, gx = np.gradient(G); flat = np.hypot(gx, gy) < 0.3")
s = s.replace("지면=dict(바뀌는칸=int(D1['changed'].sum()),", "지면=dict(바뀌는칸=int((D1['changed'] | Dz['rimconv']).sum()), 그중_1차와같은_돌칸=int(D1['changed'].sum()), 테두리_현무암자갈띠_전체칸=int(Dz['rimz'].sum()), 테두리띠에서_잔디로=int(Dz['rimconv'].sum()),")
s = s.replace("RGB = {t: surf_rgb(names, D1['surf_after_A'], d['above'], DZ[t]['bn'], up(DZ[t]['B2'])) for t in DZ}", "RGB = {t: surf_rgb(names, DZ[t]['surf'], d['above'], DZ[t]['bn'], up(DZ[t]['B2'])) for t in DZ}")
s = s.replace("surf_after=D1['surf_after_A'], changed=D1['changed'], names=D1['names'],", "surf_after=Dz['surf'], changed=D1['changed'] | Dz['rimconv'], names=D1['names'],")
open('M10b.py', 'w', encoding='utf8').write(s)
