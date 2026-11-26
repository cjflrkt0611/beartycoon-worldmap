r"""11-2 통합31차에서 볼 자리 좌표 계산(설계도 칸 + 배치 원점).
python -I -X utf8 locate.py
"""
import json, os, sys
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물'))
from schemlib import read_schem  # noqa: E402
SCH = os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics')
LAY = json.load(open(os.path.join(ROOT, 'CLI작업장', 'Editing', '11-2', '확인맵_배치_통합31차.json'), encoding='utf-8'))
pos = {s['이름']: s for s in LAY['구조물']}
GY = -60
out = {}


def world(key, folder=SCH):
    b = read_schem(os.path.join(folder, f'bt_{key}.schem'))
    o = pos[key]['원점']
    W = {(x + o[0], y + GY, z + o[2]): s for (x, y, z), s in b.items()}
    return W


for key in ('sluice_a', 'sluice_b'):
    W = world(key)
    out[key + '_레버'] = [[*p, s] for p, s in W.items() if s.startswith('lever')]
for key in ('watchtower_a', 'watchtower_b'):
    W = world(key)
    xs = [p[0] for p in W]; zs = [p[2] for p in W]; ys = [p[1] for p in W]
    x0, x1, z0, z1, y1 = min(xs), max(xs), min(zs), max(zs), max(ys)
    lad = sorted({(p[0], p[2]) for p, s in W.items() if s.startswith('ladder')})
    ly = [p[1] for p, s in W.items() if s.startswith('ladder')]
    # 남쪽(z 큰 쪽) 면에서 땅 높이(GY, GY+1)가 비어 있는 칸 = 입구
    ent = [(x, z) for x in range(x0, x1 + 1) for z in range(z1 - 3, z1 + 1)
           if (x, GY, z) not in W and (x, GY + 1, z) not in W and any((x, GY, zz) in W for zz in range(z0, z))]
    # 전망대 바닥: 사다리 꼭대기 바로 위 층, 난간(울타리·담) 고리와 틈
    top = max(ly) + 1 if ly else None
    rail = sorted((p[0], p[2]) for p, s in W.items() if p[1] == top and ('fence' in s or 'wall' in s))
    floor = sorted((p[0], p[2]) for p, s in W.items() if p[1] == top - 1)
    out[key] = dict(상자=[x0, GY, z0, x1, y1, z1], 사다리열=lad, 사다리y=[min(ly), max(ly)] if ly else None,
                    남쪽입구후보=ent[:12], 전망대y=top, 난간칸수=len(rail),
                    난간줄_남=[r for r in rail if r[1] == max(q[1] for q in rail)] if rail else [],
                    난간줄_북=[r for r in rail if r[1] == min(q[1] for q in rail)] if rail else [])
for key in ('az_twin_temple',):
    W = world(key, os.path.join(ROOT, 'CLI작업장', 'Editing', '10-1', 'schem'))
    xs = [p[0] for p in W]; zs = [p[2] for p in W]; ys = [p[1] for p in W]
    out[key] = dict(상자=[min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)], 순간이동=pos[key]['순간이동'])
json.dump(out, open(os.path.join(ROOT, 'CLI작업장', 'Editing', '11-2', 'locate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
