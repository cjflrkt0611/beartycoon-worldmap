r"""망루 2배 꼭대기 층 보기: python -I -X utf8 peek_top.py <key> <y아래부터 몇층> """
import os, sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-1_경유구조물')
from schemlib import read_schem  # noqa: E402
SCH = os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics')
b = read_schem(os.path.join(SCH, f'bt_{sys.argv[1]}.schem'))
xs = [p[0] for p in b]; zs = [p[2] for p in b]
ly = max(p[1] for p, s in b.items() if s.startswith('ladder'))
CH = {'fence': 'f', 'wall': 'w', 'ladder': 'H', 'slab': 's', 'stairs': '^', 'planks': '#', 'log': 'L', 'trapdoor': 't', 'lantern': '*'}
for y in range(ly - 1, ly + int(sys.argv[2])):
    print('y', y, '(사다리 꼭대기', ly, ')')
    for z in range(min(zs), max(zs) + 1):
        row = ''
        for x in range(min(xs), max(xs) + 1):
            s = b.get((x, y, z))
            row += '.' if not s else next((c for k, c in CH.items() if k in s.split('[')[0]), 'o')
        print(f'{z:4d} {row}')
