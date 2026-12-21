"""22-1 화산 재 바꾸기(세계 읽기만 → 목록): 설치 건물의 콘크리트 가루(화산 건물은 자갈도)를 떨어지지 않는 재료로.
- 설계 칸이 가루/자갈 → 새 재료(자리마다 정해진 무작위).
- 설계 칸이 가루가 아닌데 지금 세계에 가루·굳은 콘크리트(재 색)가 있으면 = 떨어져 쌓인 재 → 설계 칸으로 되돌림.
python -I -X utf8 재바꿈.py → QA/22-1/재바꿈.json, 재바꿈_요약.json
주의: 설계 칸만 본다. 설계 칸 밑으로 떨어진 옛 가루 118칸은 독립 검토가 찾아 재바꿈2_남은재.json으로 따로 씀."""
import sys, json, collections, random
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0')); sys.path.insert(0, str(WS.parent/'review/claude/07-2_마을건축'))
import b94_lib as L, b31_io as io, scan151
import 건물대조 as G
import deash          # 설계도와 같은 재료 규칙(건물 안 상대 자리)

# 떨어지지 않는 재 재료(무게: 진한 재 / 옅은 재 / 자갈)
DARK = {'smooth_basalt': 2, 'gray_concrete': 1, 'tuff': 1}
LIGHT = {'andesite': 2, 'dead_tube_coral_block': 1, 'light_gray_concrete': 1}
GRAV = {'tuff': 2, 'andesite': 1}
ASHN = ('gray_concrete_powder', 'light_gray_concrete_powder', 'gray_concrete', 'light_gray_concrete')


def pick(m, x, y, z):
    r = random.Random(x * 73856093 ^ y * 19349663 ^ z * 83492791).random() * sum(m.values())
    for k, w in m.items():
        r -= w
        if r < 0: return 'minecraft:' + k
    return 'minecraft:' + k


def new_of(s, x, y, z):
    n = s.split('[')[0].split(':')[-1]
    return {'gray_concrete_powder': DARK, 'light_gray_concrete_powder': LIGHT, 'gravel': GRAV}.get(n) and pick({'gray_concrete_powder': DARK, 'light_gray_concrete_powder': LIGHT, 'gravel': GRAV}[n], x, y, z)


E = G.log_entries(); out = {}; summ = []
for i, d in enumerate(E):
    b = d.get('box'); cands = sorted(G.BYLABEL.get(d.get('label'), []), key=lambda p: p['n'] != d.get('n'))
    if not b or not cands: continue
    item = cands[0]; S = G.load_struct(item)
    if not S: continue
    vol = item['stem'].startswith('vol_') or 'vol_' in item['stem']
    if item['stem'] == 'raya' or d.get('label') == '레아루카리아':      # 사용자 원본 건물은 손대지 않음
        continue
    if not any('concrete_powder' in s for s in S.values()) and not (vol and any(s.endswith(':gravel') for s in S.values())):
        continue
    x1, x2, z1, z2, y1, y2 = min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']), b['y1'], b['y2']
    W, H, Lz = item['W'], item['H'], item['L']
    V, (ox, oz) = L.read_box(x1 - 2, z1 - 2, x2 + 2, z2 + 2); keys = io.REG.keys
    solid = [(c, s) for c, s in S.items() if not s.endswith(':air') and 'structure_void' not in s]
    best = None
    for k in range(4):
        if ((W, Lz) if k % 2 == 0 else (Lz, W)) != (x2 - x1 + 1, z2 - z1 + 1): continue
        for dy in (0, -1, 1, item.get('bot', 0), -item.get('bot', 0)):
            same = sum(1 for c, s in solid[::5] for x, y, z in [G.rot(c, k, W, Lz)] if -64 <= y1 + y + dy < 320 and keys[V[y1 + y + dy + 64, z1 + z - oz, x1 + x - ox]].split('[')[0] == s.split('[')[0])
            if best is None or same > best[0]: best = (same, k, dy)
    if best is None:
        summ.append(dict(기록=i, 이름=d['label'], 판정='상자 크기 다름(옛 판), 건너뜀')); continue
    _, k, dy = best
    c_ash = c_fall = c_gone = 0; ashpos = set()
    for c, s in S.items():
        x, y, z = G.rot(c, k, W, Lz); wx, wy, wz = x1 + x, y1 + y + dy, z1 + z
        nm_ = s.split('[')[0].split(':')[-1]
        n = ('minecraft:' + deash.pick(nm_, *c)) if (nm_ in deash.MAP and (nm_ != 'gravel' or vol)) else None
        if n:
            w = keys[V[wy + 64, wz - oz, wx - ox]]
            ashpos.add((wx, wy, wz))
            if w.split('[')[0].split(':')[-1] in ('air', 'cave_air') : c_gone += 1
            if w != n: out[(wx, wy, wz)] = (w, n); c_ash += 1
    for c, s in S.items():           # 떨어져 쌓인 재
        x, y, z = G.rot(c, k, W, Lz); wx, wy, wz = x1 + x, y1 + y + dy, z1 + z
        if (wx, wy, wz) in ashpos: continue
        w = keys[V[wy + 64, wz - oz, wx - ox]]
        if w.split('[')[0].split(':')[-1] in ASHN and s.split('[')[0].split(':')[-1] not in ASHN:
            out[(wx, wy, wz)] = (w, s); c_fall += 1
    summ.append(dict(기록=i, 이름=d['label'], 설계=item['stem'], 자리=[x1, y1, z1], 재칸=len(ashpos), 바꿈=c_ash, 사라졌던재=c_gone, 쌓인재되돌림=c_fall))
SKIP = {(1089, -11, 1505)}     # 밑이 빈 자리(놓으면 뜸)
out = {p: v for p, v in out.items() if p not in SKIP}
lst = [dict(x=x, y=y, z=z, 전=a, 후=b_) for (x, y, z), (a, b_) in sorted(out.items())]
if not lst:      # 이미 쓴 뒤 다시 돌리면 0칸: 쓴 목록(재바꿈.json)을 덮지 않음
    print('바꿀 칸 0 — 이미 반영됨, 목록 파일은 그대로 둠'); sys.exit(0)
json.dump(lst, open(WS/'QA/22-1/재바꿈.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(summ, open(WS/'QA/22-1/재바꿈_요약.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for r in summ: print(r)
print('합계 칸', len(lst))
