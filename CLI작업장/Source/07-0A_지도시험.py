"""07-0A 읽기만: 작업장 늪·바람 지도 확인 그림."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from b70_map import *
d = load('늪'); im, dr = base_map(d, 1200, 2399, 3700, 4799, 1)
rect(dr, 1200, 3700, 1751, 1850, 4372, 4471, 1, (255, 0, 0))
label(im, '작업장 늪 (주황=인공, 빨강=확정 부지 100x100)', (6, im.height-24), 15); im.save(WS/'Preview/_07-0A_시험_작업장늪.png')
d = load('바람'); im, dr = base_map(d, 4300, 5699, 1200, 2399, 1)
for nm, (x, z), s in (('사원', (5039, 1749), 96), ('광장', (5039, 1864), 64), ('서주거', (4919, 1784), 40), ('동주거', (5154, 1809), 40), ('W위성', (4489, 1944), 48), ('SE위성', (5429, 2129), 48)):
    rect(dr, 4300, 1200, x-s//2, x+s//2-1, z-s//2, z+s//2-1, 1, (255, 0, 0)); dr.text((x-4300-s//2, z-1200-s//2-14), nm, font=font(12), fill=(255, 255, 255))
label(im, '작업장 바람 (주황=인공, 빨강=정상 부지)', (6, im.height-24), 15); im.save(WS/'Preview/_07-0A_시험_작업장바람.png')
print('ok')
