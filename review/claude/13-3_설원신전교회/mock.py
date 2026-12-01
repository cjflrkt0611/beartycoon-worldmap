"""13-3 설원 신전·교회 시안: 지금(ruins7) vs 새판(snow2) 나란히. python -I mock.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축')); sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
from kit2 import Build
from schemlib import render
import ruins7, ruins8, snow2
import schemlib as _sl
_sl.COL.update({'packed_ice': (140, 180, 230), 'blue_ice': (110, 160, 240), 'ice': (160, 200, 250), 'snow': (245, 248, 250),
                'polished_diorite': (200, 200, 200), 'chiseled_quartz_block': (230, 226, 218), 'soul_lantern': (90, 200, 220),
                'red_stained_glass_pane': (180, 50, 50), 'blue_stained_glass_pane': (60, 70, 180), 'yellow_stained_glass_pane': (230, 200, 60),
                'light_blue_stained_glass_pane': (110, 160, 220), 'deepslate_tiles': (58, 58, 62), 'deepslate_tile_wall': (58, 58, 62)})
def mk(fn, *a):
    b = Build('m', 5); b.b = {}
    for x in range(-45, 46):
        for z in range(-60, 61):
            b.b[(x, -1, z)] = 'snow_block'
    fn(b, *a)
    b.b = {k: v for k, v in b.b.items() if v is not None}
    b.connect()
    return b
for key, title, fn, args in (('신전_지금', '설원 신전 — 지금(열주 영묘, 기둥 40여 개)', ruins7.colonnade_temple, (0, 0, 1)),
                             ('신전_새판', '설원 신전 — 새 시안(거대 기둥 8개 성소, 둥근 기단·문 들보·얼음 제단)', snow2.pillar_sanctum, (0, 0, 1)),
                             ('교회_지금', '설원 교회 — 지금', ruins8.gothic_church2 if hasattr(ruins8, 'gothic_church2') else ruins7.gothic_church, (0, 0, 0)),
                             ('교회_새판', '설원 교회 — 새 시안(쌍탑·장미창·겹 아치 문·날아가는 버팀벽·애프스·첨탑)', snow2.cathedral, (0, 0, 0))):
    b = mk(fn, *args)
    render(b.b, os.path.join(HERE, 'out', key + '.png'), title, a=6)
    print(key, len(b.b))
