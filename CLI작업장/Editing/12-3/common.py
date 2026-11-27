"""12-3 공통: 경로·설계도 읽기(읽기만)."""
import os, sys
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
T = os.path.join(ROOT, 'review', 'claude', '07-2_마을건축')
S = os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물')
for p in (T, S, os.path.join(ROOT, 'CLI작업장', 'Source')):
    if p not in sys.path:
        sys.path.insert(0, p)
import schemlib  # noqa
SCH = os.path.join(os.environ['APPDATA'], '.minecraft', 'shader-instance-26.2', 'config', 'worldedit', 'schematics')
ED = os.path.join(ROOT, 'CLI작업장', 'Editing')
HERE = os.path.join(ED, '12-3')
OUT = os.path.join(ROOT, 'review', 'claude', '12-0_전체검토', '건축시안')
FONT = r'C:\Windows\Fonts\malgun.ttf'


def path_of(key):
    for d in (SCH, os.path.join(ED, '10-1', 'schem'), os.path.join(ED, '10-2', 'schem')):
        p = os.path.join(d, key + '.schem')
        if os.path.exists(p):
            return p
    raise FileNotFoundError(key)


def load(key):
    return schemlib.read_schem(path_of(key))
