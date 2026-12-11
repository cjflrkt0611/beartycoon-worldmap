import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import g3_scanlib as S
from common import *
def region_top_pre(fn):
    old = S.L.AR
    S.L.AR = bkdir('16-0_길정리')
    try: return S.region_top(fn)
    finally: S.L.AR = old
