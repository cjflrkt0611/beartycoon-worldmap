r"""3호 얼음 굴 길찾기형: 칸_3.json 만들기 + 걷기 판정(정본 판독 복사본 읽기만). python -I -X utf8 만들기3.py"""
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import 걷기34 as 걷기
d = np.load(HERE / '판독.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(HERE / 'names.json', encoding='utf8'))
def cur(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
CH = []
def put(x, y, z, new, why):
    old = cur(x, y, z)
    if old.replace('minecraft:', '') == new.replace('minecraft:', ''): return
    CH.append(dict(x=x, y=y, z=z, 전=old, 후='minecraft:' + new.replace('minecraft:', ''), 왜=why))
# 1) 짐 썰매 방 얼음 벽(과녁 셋으로 무너지던 것) → 늘 열린 길
for x in (3814, 3815):
    for y in (38, 39, 40):
        for z in (715, 716, 717): put(x, y, z, 'cave_air', '얼음 벽 걷음')
# 2) 과녁 굴 위 틈 얼음 마개 → 사다리(늘 열림)
for y in (36, 37): put(3832, y, 717, 'ladder[facing=west,waterlogged=false]', '틈 마개 → 사다리')
# 3) 가루눈 다리(장화가 있어야 건너던 것) → 눈 블록 다리
for x in (3784, 3785, 3786):
    for z in range(703, 715):
        assert cur(x, 10, z).endswith('powder_snow'), (x, z, cur(x, 10, z)); put(x, 10, z, 'snow_block', '가루눈 다리 → 눈 다리')
# 4) 썰매꾼 방 얇은 얼음(밟으면 깨지던 덫) → 늘 뚫린 얼음 구멍: 아래 호수 가루눈으로 뛰어내리는 길(디딤 얼음 뛰기 없이도 호수로 감)
for x in (3810, 3811):
    for z in (745, 746):
        assert cur(x, 24, z).endswith(':ice'), cur(x, 24, z); put(x, 24, z, 'cave_air', '얇은 얼음 → 얼음 구멍')
json.dump(CH, open(HERE / '칸_3.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
# 걷기 판정: 전/후
K2 = list(K); idx = {k: i for i, k in enumerate(K2)}
V2 = V.copy()
for c in CH:
    k = c['후']
    if k not in idx: idx[k] = len(K2); K2.append(k)
    V2[c['y'] + 64, c['z'] - Z0, c['x'] - X0] = idx[k]
BOX = (3744, 3847, -5, 60, 680, 783); START = [(3766, 54, 735)]
GOAL = lambda s: 3819 <= s[0] <= 3828 and 10 <= s[1] <= 17 and 693 <= s[2] <= 702
OUT = lambda s: s[1] >= 50                                   # 땅 위(입구 밖)
res = {}
for tag, VV, KK in (('전', V, K), ('후', V2, K2)):
    seen, bad = 걷기.reach(VV, KK, X0, Z0, START, BOX)
    sj, _ = 걷기.reach(VV, KK, X0, Z0, START, BOX, jumps=True)
    g = [s for s in seen if GOAL(s)]
    back = None
    if g:                                                    # 나가기: 안쪽 레버(철문·철판)를 당긴 상태로
        KL = list(KK); VL = VV.copy()
        for (x, y, z) in ((3800, 38, 714), (3800, 39, 714), (3778, 37, 753)):
            k = KL[VL[y + 64, z - Z0, x - X0]].replace('open=false', 'open=true').replace('powered=false', 'powered=true')
            if k not in KL: KL.append(k)
            VL[y + 64, z - Z0, x - X0] = KL.index(k)
        s2, _ = 걷기.reach(VL, KL, X0, Z0, [min(g)], BOX); back = any(OUT(s) for s in s2)
        s3, _ = 걷기.reach(VL, KL, X0, Z0, [(3801, 11, 745)], BOX); res.setdefault('호수에서_밖으로_' + tag, any(OUT(s) for s in s3))
    res[tag] = dict(닿는칸=len(seen), 증표방=len(g) > 0, 증표방에서_밖으로=back, 막힌_다치는낙하=len(bad), 뛰기포함_증표방=any(GOAL(s) for s in sj), 뛰기포함_닿는칸=len(sj))
    # 곁방 상자 앞 닿음
    for nm, p in (('썰매꾼 방 상자', (3818, 25, 746)), ('과녁 굴 상자', (3830, 25, 718)), ('짐 썰매 통', (3836, 38, 706)), ('짐 썰매 상자', (3835, 39, 709)), ('왕관 방 상자', (3827, 11, 697))):
        res[tag][nm] = any(abs(s[0] - p[0]) + abs(s[2] - p[2]) <= 2 and abs(s[1] - p[1]) <= 2 for s in seen)
print(json.dumps(dict(칸=len(CH), 판정=res), ensure_ascii=False, indent=1))
json.dump(dict(칸=len(CH), 판정=res), open(HERE / '걷기3.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
