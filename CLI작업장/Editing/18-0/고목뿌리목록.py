"""18-0: 고목 뿌리 밑 1–4칸 틈을 땅으로 올려 메울 칸 목록(읽기만). 사용자 12/18 "땅을 올려 메워줘".
고목 = 짙은 참나무 원목·목재가 이어진 가장 큰 덩이. 뿌리 칸 밑이 비고(공기·풀) 1–4칸 아래가 자연 땅이면 그 틈을 채운다.
재질: 밑 땅이 잔디·포드졸·이끼·균사·흙이면 뿌리 흙(rooted_dirt), 그 밖은 밑 땅과 같은 블록. 밑이 물·인공 블록(판자·벽돌·길 등)이면 건너뜀(밑동 방 입구·길 보호).
설치 기록 건물 상자 ±2칸 안은 건너뜀. 출력 QA/18-0/고칠_고목뿌리.json"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
from scipy import ndimage as ndi
X0, Z0, X1, Z1 = 840, 2700, 1230, 3050
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1); T = scan151.tables(); NM = np.array(io.REG.names).astype(str)
log = (np.char.endswith(NM, '_log') | np.char.endswith(NM, '_wood'))[V]
lab, n = ndi.label(log, np.ones((3, 3, 3)), output=np.int32); sz = np.bincount(lab.ravel()); sz[0] = 0; g = lab == np.argmax(sz)
emp = T['air'][V] | T['plant'][V]
B = json.load(open(WS/'QA/18-0/뜬건물.json', encoding='utf8'))
boxes = [b['상자'] for b in B if b['상자'][0] <= X1 and b['상자'][3] >= X0 and b['상자'][2] <= Z1 and b['상자'][5] >= Z0]
def inbox(x, y, z): return any(a-2 <= x <= d+2 and c-2 <= z <= f+2 and b-2 <= y <= e+2 for a, b, c, d, e, f in boxes)
SOFT = {'grass_block', 'podzol', 'moss_block', 'mycelium', 'dirt', 'coarse_dirt', 'rooted_dirt', 'mud'}
bad = lambda nm: any(k in nm for k in ('path', 'planks', 'brick', 'slab', 'stairs', 'farmland', 'carpet', 'tile', 'polished', 'smooth', 'cobble', 'glass', 'wool', 'concrete'))
fix = {}; why = collections.Counter()
for y, z, x in zip(*np.nonzero(g[1:] & emp[:-1])):
    y += 1; d = 0
    while d < 6 and emp[y-1-d, z, x]: d += 1
    if not 1 <= d <= 4: continue
    gb = V[y-1-d, z, x]; nm = NM[gb]
    if T['fluid'][gb] or T['leaf'][gb] or log[y-1-d, z, x]: why['밑이 물·잎·원목'] += 1; continue
    if T['art'][gb] or bad(nm): why['밑이 인공'] += 1; continue
    wx, wz = int(x+ox), int(z+oz)
    if inbox(wx, int(y-64), wz): why['건물 상자'] += 1; continue
    mat = 'minecraft:rooted_dirt' if nm in SOFT else io.REG.keys[gb]
    for k in range(1, d+1):
        yy = y-k; key = (wx, int(yy-64), wz)
        if key not in fix: fix[key] = dict(x=wx, y=int(yy-64), z=wz, 전=io.REG.keys[V[yy, z, x]], 후=mat)
    why['메움 열'] += 1
F = list(fix.values()); json.dump(F, open(WS/'QA/18-0/고칠_고목뿌리.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(F), dict(why), collections.Counter(f['후'] for f in F).most_common(6), collections.Counter(f['전'].split('[')[0] for f in F).most_common(6))
