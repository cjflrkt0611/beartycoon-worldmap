"""2단계: 실제 차이(d1) ↔ 설계 칸 목록 대조 + 지킬 것(인공 전 블록·설치 상자·엘프 폭포·화산 건물) 검사."""
import json, collections, sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *
keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
for k in keys: norm(k)           # 같은 번호로 다시 등록
assert io.REG.keys[:len(keys)] == keys

def load_d1(t):
    p = np.load(HERE/f'd1_{t}.npz')
    return {(x, y, z): (b, a) for x, y, z, b, a in zip(p['x'].tolist(), p['y'].tolist(), p['z'].tolist(), p['b'].tolist(), p['a'].tolist())}

def exp_json(files, filt=None):
    E = {}
    for f in files:
        for c in json.load(open(f, encoding='utf8'))['칸']:
            if filt and not filt(c): continue
            E[(c['x'], c['y'], c['z'])] = [(norm(c['전']), norm(c['후']))]
    return E

NS = ED/'나무섬흙'; GJ = ED/'길정리'; HS = ED/'화산'
EXP = {}
EXP['16-0_고목조명'] = exp_json([NS/'고목조명_칸.json'])
EXP['16-0_쌍둥이산'] = exp_json([NS/'벚꽃_칸.json', NS/'꽃잎다듬기_칸.json'])
EXP['16-0_포니흙'] = exp_json([NS/'포니흙_칸.json'])
G = {}
for p in ['진입로_서', '진입로_북동', '둑_황혼_분지길', '둑_늪북_곧은길', '둑_동북_작은둑', '흙길재질']:
    Q = np.load(GJ/f'바뀐칸_{p}.npz')
    for x, y, z, b, a in zip(Q['x'].tolist(), Q['y'].tolist(), Q['z'].tolist(), Q['before'].tolist(), Q['after'].tolist()):
        G.setdefault((x, y, z), []).append((norm(b), norm(a)))
EXP['16-0_길정리'] = G
for t, nmz in (('16-0_화산물', '물설계'), ('16-0_화산지형', '지형설계'), ('16-0_화산길', '길설계_B')):
    p = np.load(HS/f'{nmz}.npz'); kl = json.load(open(HS/f'{nmz}.json', encoding='utf8'))['열쇠']; E = {}
    for x, y, z, b, a in zip(p['X'].tolist(), p['Y'].tolist(), p['Z'].tolist(), p['B'].tolist(), p['A'].tolist()):
        E[(x, y, z)] = [(norm(kl[b]), norm(kl[a]))]
    EXP[t] = E

# 지킬 것
inst = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
vb = json.load(open(HS/'건물_화산.json', encoding='utf8'))
NATURAL = set('''stone andesite diorite granite tuff calcite deepslate cobblestone mossy_cobblestone gravel basalt smooth_basalt blackstone magma_block obsidian
dirt coarse_dirt rooted_dirt podzol grass_block mud clay sand red_sand sandstone snow snow_block powder_snow ice packed_ice moss_block mycelium dirt_path
water lava air cave_air terracotta white_terracotta orange_terracotta red_terracotta brown_terracotta yellow_terracotta light_gray_terracotta
sulfur potent_sulfur dripstone_block pointed_dripstone tall_grass short_grass fern large_fern pink_petals cherry_leaves cherry_log cherry_wood dark_oak_log dark_oak_wood
glowstone cyan_stained_glass bedrock packed_mud farmland mud_brick_slab'''.split()) | set(PLANTS)
res = {}
for t in TAGS:
    D = load_d1(t); E = EXP[t]
    ok = wrong = notch = 0; wrong_ex = []; notch_ex = []
    for k, seq in E.items():
        if k in D:
            b0 = D[k][0]; cur = b0
            for b, a in seq:
                if cur == b: cur = a
            if D[k][1] == cur: ok += 1
            else:
                wrong += 1
                if len(wrong_ex) < 10: wrong_ex.append((k, key(D[k][0]), key(D[k][1]), key(cur)))
        else:
            # 바뀌지 않음: 백업 블록이 이미 후였거나 전과 달라 건너뜀
            notch += 1
            if len(notch_ex) < 10: notch_ex.append((k, [(key(b), key(a)) for b, a in seq]))
    outside = [k for k in D if k not in E]
    oc = collections.Counter((key(D[k][0]).split('[')[0], key(D[k][1]).split('[')[0]) for k in outside)
    # 전 블록 종류
    bc = collections.Counter(nm(b) for b, a in D.values()); ac = collections.Counter(nm(a) for b, a in D.values())
    artificial = collections.Counter(nm(b) for b, a in D.values() if nm(b) not in NATURAL)
    # 설치 상자 안 바뀐 칸
    ib = collections.Counter()
    for (x, y, z) in D:
        for e in inst:
            a_, b_, c_, d_, y0, y1 = e['box']
            if a_ <= x <= c_ and b_ <= z <= d_ and y0 <= y <= y1: ib[e['label']] += 1
    vbc = collections.Counter()
    for (x, y, z) in D:
        for e in vb:
            if e[2] <= x <= e[4] and e[3] <= z <= e[5] and e[6] <= y <= e[7]: vbc[e[0]] += 1
    elf = sum(1 for (x, y, z) in D if 1271 <= x <= 1350 and 2791 <= z <= 2854)
    xs = [k[0] for k in D]; zs = [k[2] for k in D]; ys = [k[1] for k in D]
    res[t] = dict(실제바뀐칸=len(D), 설계칸=len(E), 일치=ok, 다른값=wrong, 다른값_보기=wrong_ex, 설계인데안바뀜=notch, 안바뀜_보기=notch_ex,
                  설계밖변경=len(outside), 설계밖_종류=oc.most_common(10), 전블록=bc.most_common(25), 후블록=ac.most_common(25), 자연아닌전블록=artificial.most_common(30),
                  설치상자안=dict(ib), 화산건물상자안=dict(vbc), 엘프폭포상자안=elf,
                  범위=dict(x=(min(xs), max(xs)), y=(min(ys), max(ys)), z=(min(zs), max(zs))) if D else None)
    print(t, {k: v for k, v in res[t].items() if k in ('실제바뀐칸', '설계칸', '일치', '다른값', '설계인데안바뀜', '설계밖변경', '엘프폭포상자안', '설치상자안', '화산건물상자안')}, flush=True)
    print('   자연아닌 전블록', artificial.most_common(12))
json.dump(res, open(HERE/'d2_대조.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
