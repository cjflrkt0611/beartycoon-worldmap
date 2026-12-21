"""22-0 건물 상자 안 위험 칸(읽기만): 밑이 빈 중력 블록(모래·자갈·콘크리트 가루), 흐르는 물(level>0, 원천 아님), 받침 없는 종,
상자·통 블록 대비 블록 엔티티 없는 칸. 대상 = 설치 기록 179채 상자 + 2칸.
python -I -X utf8 위험칸.py → QA/22-0/위험칸.json"""
import sys, json, gzip, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L, scan151
sys.path.insert(0, str(Path(__file__).parent))
import 건물대조 as G
E = G.log_entries(); keys = io.REG.keys
out = []
GRAV = ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel', 'anvil')
for i, d in enumerate(E):
    b = d.get('box')
    if not b: continue
    x1, x2, z1, z2, y1, y2 = min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']), b['y1'], b['y2']
    V, (ox, oz) = L.read_box(x1 - 2, z1 - 2, x2 + 2, z2 + 2); T = scan151.tables()
    sub = V[y1 + 62:y2 + 67, :, :]
    K = list(keys); n = len(T['air']); K += [''] * (n - len(K))
    short = [k.split('[')[0].split(':')[-1] for k in K]
    LG = np.array([t in GRAV or t.endswith('_concrete_powder') for t in short]); LW = np.array([t == 'water' and not k.endswith('level=0]') for t, k in zip(short, K)])
    LB = np.array([t == 'bell' for t in short])
    air = T['air'][sub]
    grav = LG[sub]
    below_air = np.zeros_like(air); below_air[1:] = air[:-1]
    g = grav & below_air
    flow = LW[sub]
    nm = None
    bell = LB[sub]
    rec = dict(기록=i, 이름=d.get('label'), 상자=[x1, y1, z1, x2, y2, z2])
    gp = np.argwhere(g)
    if len(gp): rec['밑빈_중력블록'] = [len(gp), [[int(x + ox), int(y + y1 - 2), int(z + oz), short[sub[y, z, x]]] for y, z, x in gp[:4]]]
    fp = np.argwhere(flow)
    if len(fp): rec['흐르는물'] = [len(fp), [[int(x + ox), int(y + y1 - 2), int(z + oz)] for y, z, x in fp[:4]]]
    for y, z, x in np.argwhere(bell):
        s = K[sub[y, z, x]]; att = s.split('attachment=')[1].split(',')[0] if 'attachment=' in s else '?'
        up = air[y + 1, z, x] if y + 1 < air.shape[0] else True
        rec.setdefault('종', []).append([int(x + ox), int(y + y1 - 2), int(z + oz), att, '위가 빔' if (att == 'ceiling' and up) else '받침 있음'])
    if len(rec) > 3: out.append(rec)
json.dump(out, open(WS/'QA/22-0/위험칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
for r in out: print(r)
