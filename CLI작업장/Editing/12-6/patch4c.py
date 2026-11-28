p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-6_M6_서봉정상.py'
s = open(p, encoding='utf8').read()
a = "    vis0 = M.sightcheck(S0, eyes0, fpts)"
b = "    vis0 = np.zeros(len(eyes0), np.int32)\n    for ox_, oz_ in ((0, 0), (.45, .45), (.45, -.45), (-.45, .45), (-.45, -.45)): vis0 += M.sightcheck(S0, eyes0 + np.array([ox_, 0, oz_], np.float32), fpts)"
assert a in s; s = s.replace(a, b)
a = "    chk = new | pl | c1['rch']"
assert a in s
open(p, 'w', encoding='utf8').write(s); print('ok')
