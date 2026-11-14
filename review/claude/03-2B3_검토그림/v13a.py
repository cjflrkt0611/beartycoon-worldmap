import os, hashlib
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵')
S = os.path.dirname(os.path.abspath(__file__))
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
C = os.path.join(B, 'CLI작업장')
OB = os.path.join(B, '통합월드_W07', 'Minecraft', 'BearTycoon_W07_6000')
def lst(path):
    d = {}
    for l in open(path, encoding='utf-8'):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 3: d[p[0]] = p[-1]
    return d
orig = lst(os.path.join(C, 'QA', '리전해시_원본W07.txt')); ws = lst(os.path.join(C, 'QA', '리전해시_작업장월드.txt'))
bad = 0
for rel, hh in orig.items():
    fp = os.path.join(OB, rel) if rel == 'level.dat' else os.path.join(OB, 'dimensions', 'minecraft', 'overworld', *rel.split('/'))
    if not os.path.exists(fp): fp = os.path.join(OB, *rel.split('/'))
    if not os.path.exists(fp) or h(fp) != hh: bad += 1
print('원본', len(orig), '중 바뀜', bad)
O = os.path.join(OB, 'dimensions', 'minecraft', 'overworld', 'region')
W = os.path.join(C, '월드', 'BearTycoon_W07_6000', 'dimensions', 'minecraft', 'overworld', 'region')
snap = os.path.join(S, 'b3snap')
def cur(f):
    p = os.path.join(snap, f)
    return p if os.path.exists(p) else os.path.join(W, f)
rd = lambda n: set(l.strip() for l in open(os.path.join(C, '산출물', n), encoding='utf-8') if l.strip())
b1, b2, b3 = rd('03-2B1_변경리전.txt'), rd('03-2B2_변경리전.txt'), rd('03-2B3_변경리전.txt')
BK = os.path.join(C, '백업', '03-2B3'); allow = set(os.listdir(BK))
pre = {k.split('/')[-1]: v for k, v in ws.items() if k.startswith('region/')}
hc = {f: h(cur(f)) for f in os.listdir(W) if f.endswith('.mca')}
d = set(f for f in hc if hc[f] != pre.get(f))
print('B3 전 대비 바뀐 리전', len(d), '목록과 같음', d == b3, '허용36 밖', sorted(d - allow), '목록에만', sorted(b3 - d))
do = set(f for f in hc if hc[f] != h(os.path.join(O, f)))
print('원본 대비 바뀐 리전', len(do), '= B1∪B2∪B3', do == (b1 | b2 | b3), len(b1 | b2 | b3))
print('B3 백업', len(allow), 'B3전 해시와 다른 백업', [f for f in allow if h(os.path.join(BK, f)) != pre.get(f)])
print('안 바뀐 허용 리전 = 백업', all(hc[f] == h(os.path.join(BK, f)) for f in allow - d))
