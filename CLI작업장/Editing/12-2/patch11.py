s = open('M11.py', encoding='utf8').read()
a = s.index("    lock = nd.binary_dilation(wet, iterations=6)"); b = s.index("    # 줄기 열 ±1 확인용")
s = s[:a] + """    lockW = nd.binary_dilation(wet, iterations=6) | nd.binary_dilation(d['art'], iterations=6) | (r < 190)
    lockT = nd.binary_dilation(d['trunk'], iterations=3) | nd.binary_dilation(d['tree'], iterations=2)
    lock = lockW | lockT
    sm = lambda t: t*t*(3-2*t)
    rel = np.minimum(sm(np.clip(nd.distance_transform_edt(~lockW)/45, 0, 1)), sm(np.clip(nd.distance_transform_edt(~lockT)/8, 0, 1)))
    wr = sm(np.clip((relief-5)/12, 0, 1))                 # 능선 발치에서는 서서히 0으로(네모난 경계 방지)
    F = 1-(1-F)*rel*wr
    Gi = G.astype(np.int32)
    Hn = np.where(r > 190, np.round(base+relief*F), G).astype(np.int32)
    Hn = np.minimum(Hn, Gi)                               # 올리지 않는다
    Hn[lock] = Gi[lock]
""" + s[b:]
s = s.replace("base = nd.gaussian_filter(nd.maximum_filter(nd.minimum_filter(G, 151), 151), 25)", "base = nd.gaussian_filter(nd.maximum_filter(nd.minimum_filter(G, 151), 151), 40)")
open('M11.py', 'w', encoding='utf8').write(s)
