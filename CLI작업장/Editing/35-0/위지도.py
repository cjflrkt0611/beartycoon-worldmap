# -*- coding: utf-8 -*-
"""오늘 정본 사본에서 위에서 본 전체 지도를 뽑는다. 세계는 읽기만. 도구는 12-2/fullmap.py를 그대로 씀."""
import sys, os
from pathlib import Path
R = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); T = R/'CLI작업장/Editing/12-2'
W = R/'output/월드정본/BearTycoon_W07_건축배치_정본_20261229_0436'
os.environ['C12_REGION'] = str(W/'dimensions/minecraft/overworld/region')
sys.path.insert(0, str(T))
src = (T/'fullmap.py').read_text(encoding='utf8').replace('정본_20261128_2014', '정본_20261229_0436').replace("TAG = '20261128'", "TAG = '20261229'")
src = src.split("if __name__ == '__main__':")[0].replace('os.path.dirname(os.path.abspath(__file__))', repr(str(T)))
if __name__ == '__main__':
    import c12; c12.ED = R/'CLI작업장/Editing/35-0'
    exec(compile(src, 'fullmap', 'exec'), globals())
    d, out = render()
    big = Image.fromarray(out); big.save(R/'CLI작업장/Editing/35-0/_위지도_큰판.png')
    big.resize((3000, 3000), Image.BOX).save(R/'CLI작업장/Preview/35-0/위지도_지금.png')
    print('끝', big.size)
