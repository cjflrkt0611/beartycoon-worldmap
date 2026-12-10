"""독립 검토 a13: 보고서 /tp 자리의 지금 땅·시안 땅 높이(서 있을 Y = 땅+1), 지킬 곳 여부. 읽기만."""
import os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
P = {'빈1': [('구멍쪽 둑 안쪽(마루 보기)', 3290, 2300), ('둑 마루 -20도', 3336, 2276), ('둑 마루 70도', 3300, 2506), ('곧추선 6칸 면 74도', 3288, 2526), ('남쪽 끝 평판', 3294, 2556),
         ('북쪽 골 깊이2 끝', 3262, 2256), ('북동 골 깊이2 끝', 3243, 2265), ('남서 골 깊이2 끝', 3204, 2379), ('골칠 가장 긴 줄', 3341, 2176), ('못1 서쪽 가', 3448, 2380),
         ('못2', 3388, 2459), ('동쪽 빈 들', 3700, 2250), ('폐허 옆 바위', 3400, 2575), ('구멍 테두리 동쪽', 3262, 2318)],
     '빈2': [('북서 구릉 꼭대기', 2129, 2055), ('북 구릉 꼭대기', 2404, 2033), ('가운데 빈 들', 2350, 2240), ('지느러미 바위', 2293, 2477), ('가운데 구릉 앞머리', 2300, 2440), ('작은 바위', 2402, 2301)]}
out = {}
for r, pts in P.items():
    s = np.load(os.path.join(UP, r, '설계.npz')); G = s['G']; N = s['NEW']; PR = s['PROT']; W = s['WLV']; BX0, BZ0 = [int(v) for v in s['origin']]
    out[r] = [(nm, x, z, int(G[z-BZ0, x-BX0])+1, int(N[z-BZ0, x-BX0])+1, bool(PR[z-BZ0, x-BX0]), int(W[z-BZ0, x-BX0])) for nm, x, z in pts]
    for q in out[r]: print(r, q)
json.dump(out, open(os.path.join(HERE, 'a13_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
