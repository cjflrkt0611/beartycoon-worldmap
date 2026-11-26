r"""확인 칸 둘레 설계도 상태 보기: python -I -X utf8 peek_pt.py"""
import json, os, sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-1_경유구조물')
from schemlib import read_schem  # noqa: E402
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
SCH = os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics')
E = {'az_': os.path.join(WS, 'Editing', '10-1', 'schem'), 'kd_': os.path.join(WS, 'Editing', '10-2', 'schem')}
LAY = {s['이름']: s for s in json.load(open(os.path.join(WS, 'Editing', '11-2', '확인맵_배치_통합31차.json'), encoding='utf-8'))['구조물']}
for k in ('way2_w1_signpost', 'lob6_terraced_wheat', 'wind3_w2_shop_incense', 'elf_e1_stump', 'kd_way_way2_w1_signpost', 'ruin5_hyrule'):
    b = read_schem(os.path.join(E.get(k[:3], SCH), f'bt_{k}.schem'))
    hi = max(b, key=lambda p: (p[1], p[0], p[2])); lo = min(b, key=lambda p: (p[1], p[0], p[2]))
    p = lo if k == 'ruin5_hyrule' else hi
    print(k, p, b[p], '| 아래', b.get((p[0], p[1] - 1, p[2])), '| 위', b.get((p[0], p[1] + 1, p[2])))
