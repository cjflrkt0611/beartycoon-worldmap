# 남은 뜬 뿌리 끝(한가운데서 4칸 떨어진 원목) 보정 제안. 틈 2칸 이하만, 밑 잔디는 흙으로
from fld import *
import gc
O = []; S = {}
for k in F:
    g = collections.defaultdict(list); [g[(c['x'], c['z'])].append(c) for c in json.load(open(HERE/f'c2_뜬밑동_{k}.json', encoding='utf8'))]; V, _, X0, Z0 = load(k, False); n = 0; big = []
    for (x, z), cs in sorted(g.items()):
        if len(cs) > 2: big.append((x, max(c['y'] for c in cs)+1, z, len(cs))); continue
        assert all(K[V[c['y']-Y0, z-Z0, x-X0]] == c['전'] for c in cs); O += cs; n += 1; y = min(c['y'] for c in cs)-1; b = K[V[y-Y0, z-Z0, x-X0]]
        if 'grass_block' in b: O.append(dict(x=x, y=y, z=z, 전=b, 후='minecraft:dirt'))
    S[k] = (n, big); del V; gc.collect(); print(k, '뿌리 끝', n, '틈 3칸↑(가지로 보고 뺌)', big)
json.dump(dict(설명='뜬 뿌리 끝 채움(제안, 미적용)', 칸=O), open(HERE/'보정제안_뿌리끝_칸.json', 'w', encoding='utf8'), ensure_ascii=False); print('칸', len(O), '자리 예', O[:2])
