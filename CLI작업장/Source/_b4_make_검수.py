"""05-0B3_검수.py → 05-0B4_검수.py 변환."""
from pathlib import Path
D = Path(__file__).resolve().parent
s = (D/'05-0B3_검수.py').read_text(encoding='utf8')
def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a[:80], s.count(a)); s = s.replace(a, b)
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
cut('"""05-0B3 검수', 'import sys, json, hashlib, time', '''"""05-0B4 검수(읽기만). 전 = 05-0B4_전판독(백업/05-0B4), 후 = 05-0B4_적용후판독, 3차원 바이옴 = 05-0B4_3D바이옴_전·후. B3 검수와 같은 항목 + B4:
 - B3 남긴띠 5리전: 마스크 밖 블록·바이옴 변경 0. 03-1 설산 9차 범위(+8) 블록 변경 0, 그 안 눈 바이옴 칸 바이옴 변경 0
 - 날씨: 눈 바닥(눈층·눈 블록·얼음·수관 위 눈) ↔ 그 높이 날씨 불일치, 높이 따라 오는 눈(3차원)
 - 자리: 북쪽 해안·바람 동쪽 저지대·툰드라 남동 windswept·바람 고원 윗면
 - 지역: 묶음 전체·툰드라·바람·W3(툰드라–바람)·동쪽 연결(W8 등)·B3 남긴띠 마스크
출력: QA/05-0B4_검수.json. 실행: python -I Source/05-0B4_검수.py"""
''')
s = s.replace('05-0B3', '05-0B4')
# 허용 밖 리전: 가장 최근 기준(06-3 저장해시 > 리전해시)
rep("""REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
others = [p.name for p in sorted(REGION.glob('*.mca')) if p.name not in allow and p.name != 'r.9.3.mca']
out['리전']['허용밖_바뀐리전'] = [f for f in others if REF.get(f) and sha(REGION/f) != REF[f]]
out['리전']['허용밖_검사한리전수'] = len(others); out['리전']['r.9.3'] = '읽지 않음'""",
"""REF = {}
for fn in ('리전해시_작업장월드.txt', '06-3_저장해시.txt'):
    for l in (QA/fn).read_text(encoding='utf8').splitlines():
        p_ = l.split('\\t')
        if p_[0].startswith('region/') and len(p_) > 2: REF[p_[0][7:]] = p_[2]
others = [p.name for p in sorted(REGION.glob('*.mca')) if p.name not in allow]
out['리전']['허용밖_바뀐리전'] = [f for f in others if REF.get(f) and sha(REGION/f) != REF[f]]
out['리전']['허용밖_검사한리전수'] = len(others); out['리전']['기준'] = '06-3_저장해시(있으면) > 리전해시_작업장월드'""")
rep("R3 = (xx_ >= 1536) & (xx_ < 2048)\n", """REGM = np.zeros((HH, WW), bool)
for r in J['남긴띠리전']:
    rx, rz = map(int, r.split('.')[1:3]); REGM[(xx_ >= rx*512) & (xx_ < rx*512+512) & (zz_ >= rz*512) & (zz_ < rz*512+512)] = True
""")
rep("M3 = Z['M3']; ALLOW = Z['ALLOW']; B1BZM = Z['B1BZM']", "M4 = Z['M4']; ALLOW = Z['ALLOW']; CH31 = Z['CH31']; BIOFIX = Z['BIOFIX']; DONE = Z['DONE']")
rep("CHF4 = Z['CHF']; BAL4 = Z['BALc']; CHB4 = Z['CHB']", "BAL4 = Z['BALc']; CHB4 = Z['CHB']")
rep("CHFb = np.repeat(np.repeat(CHF4, 4, 0), 4, 1)\n", "BIOFIXb = np.repeat(np.repeat(BIOFIX, 4, 0), 4, 1)\nCB = (xx_ >= 4683) & (xx_ <= 4729) & (zz_ >= 1928) & (zz_ <= 1942)\nSTRB = np.isin(NAa[gA], [n for n in ALLN if any(k in n for k in ('planks', 'slab', 'stairs', 'fence', 'bricks', 'wall', 'log'))]) | np.isin(NAa[cA], [n for n in ALLN if any(k in n for k in ('planks', 'slab', 'stairs', 'fence', 'lantern', 'torch'))])\n")
rep("""                 r3마스크밖_블록변경=int((anyd & R3 & ~M3).sum()), r3마스크밖_바이옴변경열=int((dbio & R3 & ~M3).sum()),
                 r3마스크안_변경=dict(바닥=int((dgid & M3).sum()), 덮개=int((dcov & M3).sum()), 바이옴열=int((dbio & M3).sum())),
                 B1b칸_블록변경=int((anyd & B1BZM).sum()), B1b칸_바이옴변경열=int((dbio & B1BZM).sum()), B1b칸_바이옴변경_짧은곧은경계굽힘칸밖=int((dbio & B1BZM & ~CHFb).sum()),""",
"""                 B3남긴띠리전_마스크밖_블록변경=int((anyd & REGM & ~M4).sum()), B3남긴띠리전_마스크밖_바이옴변경열=int((dbio & REGM & ~M4).sum()),
                 B3남긴띠마스크안_변경=dict(바닥=int((dgid & M4).sum()), 덮개=int((dcov & M4).sum()), 바이옴열=int((dbio & M4).sum())),
                 B3칠한칸_변경=int(((anyd | dbio) & DONE).sum()),
                 설산031_9차_블록변경=int((anyd & CH31).sum()), 설산031_눈바이옴칸_바이옴변경열=int((dbio & BIOFIXb).sum()),
                 C다리상자_블록변경=int((anyd & CB).sum()), 구조물블록_변경=int((anyd & STRB).sum()),""")
rep("bA4 = bioA[2::4, 2::4]; bB4 = bioB[2::4, 2::4]; AR4 = AR[2::4, 2::4] & ~(R3 & ~M3)[2::4, 2::4]",
    "bA4 = bioA[2::4, 2::4]; bB4 = bioB[2::4, 2::4]; AR4 = AR[2::4, 2::4] & ~(REGM & ~M4)[2::4, 2::4]")
cut("TWB = {'체크무늬", "# 날씨·높이 눈(3차원)", """TWB = {'북쪽 해안 X3300–5000 Z0–420': (3300, 0, 5000, 420), '바람 동쪽 저지대 X5140–5807 Z2112–2611': (5140, 2112, 5807, 2560),
       '툰드라 남동 windswept X4344–4740 Z1020–1296': (4344, 1020, 4740, 1296), '바람 고원 X4500–5700 Z1500–2300': (4500, 1500, 5700, 2300),
       '툰드라–바람 W3 X3900–4700 Z1250–2000': (3900, 1250, 4700, 2000)}
out['묶음']['자리_바이옴'] = {}
def nsmall(b4, m4):
    n = 0
    for k in np.unique(b4[m4]):
        lab, nl = ndi.label((b4 == k) & m4); s_ = np.bincount(lab.ravel())[1:]; n += int((s_ <= 1).sum())
    return n
for nm, (x0, z0, x1, z1) in TWB.items():
    m4 = AR4 & (xc >= x0) & (xc < x1) & (zc >= z0) & (zc < z1)
    r = biochk(m4); r['한칸점(4블록)_전후'] = [nsmall(bA4, m4), nsmall(bB4, m4)]
    v, c = np.unique(bA4[m4], return_counts=True); r['바이옴_전'] = {ALLB[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.01}
    v, c = np.unique(bB4[m4], return_counts=True); r['바이옴_후'] = {ALLB[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.01}
    out['묶음']['자리_바이옴'][nm] = r
log('자리', {k: (v['곧은경계_후'], v['새섬수'], v['바이옴_후']) for k, v in out['묶음']['자리_바이옴'].items()})
""")
rep("""snowA = ((NAa[cA] == 'snow') | np.isin(NAa[gA], ['snow_block', 'powder_snow'])) & land
snowB = ((NAa[cB] == 'snow') | np.isin(NAa[gB], ['snow_block', 'powder_snow'])) & land""",
"""SNW = ['snow', 'snow_block', 'powder_snow']; ICE = ['ice', 'packed_ice', 'blue_ice']
snowA = ((NAa[cA] == 'snow') | np.isin(NAa[gA], SNW + ICE) | (np.isin(NAa[tA], SNW) & (A['top'] > g))) & land     # 눈 바닥: 눈층·눈 블록·얼음·수관 위 눈
snowB = ((NAa[cB] == 'snow') | np.isin(NAa[gB], SNW + ICE) | (np.isin(NAa[tB], SNW) & (B['top'] > B['g']))) & land""")
rep("""    return dict(눈바닥인데비칸=int((sc & landc & (sn == 1) & AR4).sum()), 눈없는땅인데눈칸=int((~sc & landc & (sn == 2) & AR4).sum()))
out['묶음']['날씨불일치(그 높이)'] = dict(전=weather(bA4, snowA), 후=weather(bB4, snowB), 눈블록=[int((snowA & AR).sum()), int((snowB & AR).sum())])""",
"""    r = dict(눈바닥인데비칸=int((sc & landc & (sn == 1) & AR4).sum()), 눈없는땅인데눈칸=int((~sc & landc & (sn == 2) & AR4).sum()),
             칠한칸_눈바닥인데비=int((sc & landc & (sn == 1) & CHB4).sum()), 칠한칸_눈없는땅인데눈=int((~sc & landc & (sn == 2) & CHB4).sum()),
             설산031눈바이옴칸_눈없는땅인데눈=int((~sc & landc & (sn == 2) & BIOFIX).sum()))
    zz4, xx4 = np.nonzero(~sc & landc & (sn == 2) & CHB4); r['칠한칸_눈없는땅인데눈_목록'] = [(int(xx4[i])*4+WX0, int(zz4[i])*4+WZ0, ALLB[bio4[zz4[i], xx4[i]]]) for i in range(min(10, len(zz4)))]
    zz4, xx4 = np.nonzero(sc & landc & (sn == 1) & CHB4); r['칠한칸_눈바닥인데비_목록'] = [(int(xx4[i])*4+WX0, int(zz4[i])*4+WZ0, ALLB[bio4[zz4[i], xx4[i]]]) for i in range(min(10, len(zz4)))]
    return r
out['묶음']['날씨불일치(그 높이)'] = dict(전=weather(bA4, snowA), 후=weather(bB4, snowB), 눈바닥블록=[int((snowA & AR).sum()), int((snowB & AR).sum())])
log('날씨', out['묶음']['날씨불일치(그 높이)'])""")
rep("리전35전체_r3마스크밖포함=dict(전=cnt(c0, scA, AR35), 후=cnt(c1, scB, AR35))", "리전27전체_남긴띠마스크밖포함=dict(전=cnt(c0, scA, AR35), 후=cnt(c1, scB, AR35)), 설산031눈바이옴칸=dict(전=cnt(c0, scA, BIOFIX), 후=cnt(c1, scB, BIOFIX))")
rep("""REGS = {'묶음 전체': np.ones((HH, WW), bool), '황혼': RM == 3, '황혼 북쪽(Z<1150)': (RM == 3) & (zz_ < 1150) | (RM == 102) & (zz_ < 1200), '로비': RM == 6,
        '연결지대(W11·W4·W5·W6·W9 등)': np.isin(RM, [0, 101, 102, 103, 104, 105, 106, 109, 111]), 'r.3.x 마스크': M3}""",
"""REGS = {'묶음 전체': np.ones((HH, WW), bool), '툰드라': RM == 4, '바람': RM == 5, '툰드라–바람(W3)': RM == 103,
        '동쪽·남쪽 연결(W8·W5·W11·W2·미지정)': np.isin(RM, [0, 102, 105, 108, 111]), 'B3 남긴띠 마스크': M4}""")
for bad in ('R3', 'M3', 'B1B', 'CHF', '황혼'):
    if bad in s: print('남음', bad, [l[:100] for l in s.splitlines() if bad in l][:4])
(D/'05-0B4_검수.py').write_text(s, encoding='utf8'); print('ok')
