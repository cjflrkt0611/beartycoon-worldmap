import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *
fix = json.load(open(HERE/'z1_고칠칸_초안.json', encoding='utf8'))
def blk(V, o, x, y, z):
    return io.REG.keys[V[y+64, z-o[1], x-o[0]]] if hasattr(io.REG, 'keys') else str(np.array(io.REG.names)[V[y+64, z-o[1], x-o[0]]])
V, o = state_box('now', 1100, 1100, 1360, 1300)
cells = []
# 큰길 계단 턱(제안): 튀어나온 칸 걷기
for (x, ys, z, why) in ((1110, (177,), 1290, '턱 2칸(175→177) → 176으로 낮춤'),
                        (1109, (177, 178, 179, 180), 1291, '계단 옆 솟은 기둥 Y177–180 걷음'),
                        (1115, (183, 184, 185, 186), 1292, '굽이 모서리 돌기둥 Y183–186 걷음 → 182, 1114(181)→1115(182)→1116(183) 한 칸씩')):
    for y in ys:
        cells.append(dict(묶음='화산길', 이유='큰길 굽잇길 걸어서 못 넘는 턱: '+why+' (제안, 적용 뒤 걷기 재검사 필요)', x=x, y=y, z=z, 전=blk(V, o, x, y, z), 후='minecraft:air'))
cells.append(dict(묶음='화산길', 이유='1115,1292 새 윗면을 길 재질로', x=1115, y=182, z=1292, 전=blk(V, o, 1115, 182, 1292), 후='minecraft:polished_basalt[axis=y]'))
# 솟은 기둥 두 곳: 화산길이 공기→돌로 쌓은 것 되돌림
for y in range(166, 171): cells.append(dict(묶음='화산길', 이유='노선 밖 외기둥(이웃보다 4–6칸 솟음) 되돌림', x=1345, y=y, z=1113, 전=blk(V, o, 1345, y, 1113), 후='minecraft:air'))
for y in range(178, 182): cells.append(dict(묶음='화산길', 이유='노선 밖 외기둥(이웃보다 3–5칸 솟음) 되돌림', x=1349, y=y, z=1187, 전=blk(V, o, 1349, y, 1187), 후='minecraft:air'))
fix += cells
for f in fix:
    f['/tp'] = f"/tp @s {f['x']} {f['y']+2} {f['z']}"
summ = {}
for f in fix: summ[f['묶음']+' · '+f['이유'][:20]] = summ.get(f['묶음']+' · '+f['이유'][:20], 0)+1
json.dump(dict(설명='16-0 정본 독립 검토가 낸 고칠 칸. 전=지금 정본 블록, 후=제안. 큰길 턱은 제안이라 적용 뒤 걷기 재검사 필요. 벚나무 잇는 칸은 판단(그림 확인) 뒤 쓸지 정함.', 요약=summ, 칸=fix),
          open(HERE/'고칠칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(fix), summ)
print([ (c['x'],c['y'],c['z'],c['전']) for c in cells])
