"""05-0B3_그림.py → 05-0B4_그림.py 변환."""
from pathlib import Path
D = Path(__file__).resolve().parent
s = (D/'05-0B3_그림.py').read_text(encoding='utf8')
def cut(a, b, new):
    global s
    assert s.count(a) == 1, a
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
def rep(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
cut('"""05-0B3 그림', 'import sys, json', '''"""05-0B4 그림(판독 열 근사 — 실제 게임 화면 아님, 날씨·하늘색 없음). 왼쪽 전 / 오른쪽 후.
 (1) 바이옴 지도 전후(묶음 X2992–6000 Z0–2640, 1픽셀 = 4블록) + 툰드라–바람 확대(1픽셀 = 2블록)  (2) 세 재질 지도 전후
 (3) 수관 걷은 바닥 전후(묶음 + 확대 1블록 = 2픽셀)  (4) 눈높이 전후 12자리
출력: Preview/05-0B4_*.png, QA/05-0B4_그림좌표.json. 실행: python -I Source/05-0B4_그림.py"""
''')
s = s.replace('05-0B3', '05-0B4').replace("f'B3 ", "f'B4 ")
rep("('05-0B4_바이옴지도_황혼확대.png', (slice(800, 2560), slice(1950, 3500)), 2, '황혼 X1950–3500 Z800–2560, 1픽셀 = 2블록')",
    "('05-0B4_바이옴지도_툰드라바람확대.png', (slice(900, 2400), slice(3800, 5600)), 2, '툰드라–바람 X3800–5600 Z900–2400, 1픽셀 = 2블록')")
rep("    sn = (NN_[S['cov'][s_]] == 'snow') | (gid == 'snow_block'); img[sn] = (235, 240, 250)\n",
    "    sn = (NN_[S['cov'][s_]] == 'snow') | (gid == 'snow_block'); img[sn] = (235, 240, 250)\n    img[np.isin(gid, ['ice', 'packed_ice', 'blue_ice'])] = (170, 200, 245)\n")
cut('# 수관 구멍 자리: 청소한 칸(RESET)', 'for nm, x, z in CROPS:', """RMf = region_map()[0]
CROPS = [('툰드라평원', 3750, 550), ('툰드라숲', 3500, 950), ('설산경계_03-1둘레', 4300, 800), ('툰드라바람산맥', 4150, 1350), ('바람고원윗면', 4850, 1550),
         ('바람동쪽저지대', 5300, 2200), ('북쪽해안', 3900, 60), ('툰드라남동windswept', 4350, 1050), ('B3경계_r62', 3150, 1050), ('B3경계_r73', 3600, 1750)]
""")
cut("def bio_is(*names)", "for nm, seed, cond, look in VIEWS:", """def bio_is(*names): return lambda s_: np.isin(bnB[B['bio'][s_]], names)
ANY = lambda s_: np.ones(g[s_].shape, bool)
VIEWS = [('툰드라평원', (3850, 700), bio_is('snowy_plains'), (0, -1)),
         ('툰드라숲', (3650, 1100), bio_is('snowy_taiga'), (1, 0.2)),
         ('설산경계_03-1둘레', (4420, 950), ANY, (1, 0)),
         ('툰드라바람산맥', (4300, 1500), ANY, (1, 0.5)),
         ('바람고원윗면', (4960, 1660), bio_is('meadow'), (0.3, 1)),
         ('다리위_C다리', (4700, 1935), ANY, (1, 0)),
         ('바람동쪽저지대', (5450, 2380), ANY, (-1, -0.3)),
         ('북쪽해안', (4000, 230), ANY, (0, -1)),
         ('B3경계_r62(X3300 Z1250)', (3330, 1250), ANY, (-1, 0)),
         ('B3경계_r73(X3700 Z1800)', (3720, 1800), ANY, (-1, 0.3)),
         ('툰드라남동windswept', (4560, 1160), ANY, (1, 0.3)),
         ('바람고원남쪽_forest', (5000, 2350), bio_is('forest'), (0, -1))]
""")
rep("out['수관구멍자리'] = HOLE; out['sunflower중심'] = SUNC\n", "")
rep("    x, z = pick(seed, cond)\n", "    x, z = seed if nm.startswith('다리위') else pick(seed, cond)\n")
for bad in ('05-0B3', 'HOLE', 'SUNC', '황혼'):
    if bad in s: print('남음', bad, [l[:90] for l in s.splitlines() if bad in l][:4])
(D/'05-0B4_그림.py').write_text(s, encoding='utf8'); print('ok')
