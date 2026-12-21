"""22-4 옛 판 경유 구조물 10채: 지금 세계(놓인 옛 판)와 지금 설계도를 나란히 그림(읽기만)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[1]; ROOT = WS.parent
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0')); sys.path.insert(0, str(ROOT/'review/claude/07-2_마을건축'))
import b94_lib as L, b31_io as io, scan151, kit2, schemlib
import 건물대조 as G
from PIL import Image
IDS = [39, 41, 42, 162, 164, 166, 170, 171, 172, 175]
E = G.log_entries(); keys = io.REG.keys; info = {}
for i in IDS:
    d = E[i]; b = d['box']; x1, x2, z1, z2, y1, y2 = min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']), b['y1'], b['y2']
    V, (ox, oz) = L.read_box(x1 - 3, z1 - 3, x2 + 3, z2 + 3); T = scan151.tables()
    wb = {}
    for x in range(x1 - 3, x2 + 4):
        for z in range(z1 - 3, z2 + 4):
            for y in range(y1 - 2, y2 + 3):
                c = V[y + 64, z - oz, x - ox]
                if T['air'][c]: continue
                wb[(x - x1, y - y1, z - z1)] = keys[c].split(':', 1)[-1]
    items = G.BYLABEL[d['label']]; item = sorted(items, key=lambda p: p['n'] != d.get('n'))[0]; S = G.load_struct(item)
    db = {c: s.split(':', 1)[-1] for c, s in S.items() if not s.endswith(':air') and 'structure_void' not in s}
    fa, fb = HERE/f'_a{i}.png', HERE/f'_b{i}.png'
    schemlib.render(wb, str(fa), f"{d['label']} — 지금 세계(놓인 판) {x2-x1+1}×{z2-z1+1}", a=8)
    schemlib.render(db, str(fb), f"{d['label']} — 지금 설계도 {item['W']}×{item['L']}", a=8)
    A, B = Image.open(fa).convert('RGB'), Image.open(fb).convert('RGB')
    A = A.crop((0, 0, A.width * 2 // 5 + 20, A.height)); B = B.crop((0, 0, B.width * 2 // 5 + 20, B.height))
    S2 = Image.new('RGB', (A.width + B.width, max(A.height, B.height)), 'white'); S2.paste(A, (0, 0)); S2.paste(B, (A.width, 0))
    S2.save(HERE/f'비교_{i}_{d["label"]}.png'); fa.unlink(); fb.unlink()
    info[i] = dict(이름=d['label'], 번호=d.get('n'), 상자=[x1, y1, z1, x2, y2, z2], 설계=[item['W'], item['H'], item['L']], 설계칸=len(db), 설치시각=d.get('t'))
    print(i, info[i])
json.dump(info, open(HERE/'옛판.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
