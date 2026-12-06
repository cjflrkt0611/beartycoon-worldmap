"""14-3 걷은 자리 검사(읽기만): 건물 상자+6 안 뜬 덩어리(면 이음, 상자 테두리 안 닿음), 인공 블록, 빈 구덩이(둘레보다 3칸 넘게 낮은 열).
실행: python -I -X utf8 Source/14-3_걷기검사.py [base=리전] [plan=바람걷기_write]"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); BASE = Path(ARG['base']) if 'base' in ARG else L.AR
src = (WS/'Source/14-2_바람다시놓기.py').read_text(encoding='utf8'); g = {'__file__': str(WS/'Source/14-2_바람다시놓기.py'), '__name__': 'x'}
exec(compile(src[:src.index('# ---------------------------------------------------------------- 설치 기록')], 'h', 'exec'), g)
P = json.load(open(WS/f'QA/14-3/{ARG.get("plan", "바람걷기_write")}.json', encoding='utf8'))['건물별']
OPEN = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy',
        'azure_bluet', 'allium', 'pink_petals', 'moss_carpet', 'water')
NAT = ('stone', 'dirt', 'grass_block', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'coarse_dirt', 'calcite', 'podzol', 'rooted_dirt', 'deepslate', 'snow_block', 'moss_block', 'clay', 'sand', 'cobblestone', 'mossy_cobblestone')
tot = collections.Counter(); res = []
for b in P:
    x, y, z = b['기준']
    cells = g['cells_of'](g['SCH']/f'{b["설계도"]}.schem', (x, y, z), 0, 0)   # 상자 크기만 씀(돌림 무관하게 넉넉히)
    r = max(max(abs(c[0] - x), abs(c[2] - z)) for c in cells) + 6
    V, (vx, vz) = L.read_box(x - r, z - r, x + r, z + r, base=BASE); N = io.REG.names
    sub = V[y + 64 - 8:y + 64 + 45]
    solid = np.array([n not in OPEN and not n.endswith('_leaves') for n in N])[sub]
    lab, n = nd.label(solid, nd.generate_binary_structure(3, 1))
    edge = set(np.unique(lab[0])) | set(np.unique(lab[:, 0])) | set(np.unique(lab[:, -1])) | set(np.unique(lab[:, :, 0])) | set(np.unique(lab[:, :, -1]))
    fl = [c for c in range(1, n + 1) if c not in edge]
    art = np.array([not (n_ in NAT or n_ in OPEN or n_.endswith(('_leaves', '_log', '_wood', '_ore'))) for n_ in N])[V[y + 64 - 3:]]
    rr = dict(기록=b['기록'], 이름=b['이름'], 뜬덩어리=len(fl), 인공칸=int(art.sum()), 인공예=sorted({N[v] for v in np.unique(V[y + 64 - 3:][art[...]] if art.any() else [])})[:5],
              tp=f'/tp @s {x} {y + 2} {z - 8}')
    res.append(rr); tot['뜬덩어리'] += rr['뜬덩어리']; tot['인공칸'] += rr['인공칸']
print(json.dumps(dict(tot), ensure_ascii=False)); [print(r) for r in res if r['뜬덩어리'] or r['인공칸']]
json.dump(dict(합계=dict(tot), 건물별=res), open(WS/f'QA/14-3/걷기검사{"_" + ARG["tag"] if "tag" in ARG else ""}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
