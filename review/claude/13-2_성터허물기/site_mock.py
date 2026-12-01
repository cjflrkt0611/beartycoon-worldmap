"""13-2b 평야 성터 11차(유적지 방식) 시안 그림: 지금 9차 / 새 11차 나란히 + 가까이. python -I site_mock.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축')); sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
import ruins11
from schemlib import render
import schemlib as _sl
_sl.COL.update({'grass_block': (110, 150, 70), 'dirt': (120, 86, 58), 'coarse_dirt': (110, 80, 56), 'gravel': (128, 122, 118), 'packed_mud': (142, 106, 80),
                'moss_carpet': (96, 128, 54), 'oak_leaves': (60, 110, 40), 'mossy_cobblestone': (104, 122, 96)})
b = ruins11.hyrule_site()
UP = {(x, y + 5, z): v for (x, y, z), v in b.b.items()}   # 그림에서 땅 밑(해자·길 면)까지 보이게 5칸 올림
print('블록', len(b.b))
fl = b.floating(); print('뜬 블록', len(fl), fl[:5])
render(UP, os.path.join(HERE, 'out', '성터11_전체.png'), '평야 성터 11차 시안(유적지 방식)', a=2)
near = {k: v for k, v in UP.items() if -10 <= k[0] <= 140 and -60 <= k[2] <= 80}
render(near, os.path.join(HERE, 'out', '성터11_본성둔덕.png'), '평야 성터 11차 — 본성 둔덕(허물어진 본성 한 모서리·굴러 떨어진 탑 덩어리·고리 해자)', a=5)
near2 = {k: v for k, v in UP.items() if -150 <= k[0] <= -40 and -140 <= k[2] <= -30}
render(near2, os.path.join(HERE, 'out', '성터11_성당기초.png'), '평야 성터 11차 — 성당 기초(십자형 기초선·기둥 밑동·아치 한 조각)', a=6)
print('ok')
