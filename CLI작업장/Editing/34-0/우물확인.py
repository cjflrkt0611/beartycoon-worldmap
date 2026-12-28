"""우물 두 곳이 한 칸 구멍으로 동굴까지 뚫려 있고 가마솥이 제자리인지(사용자 의도: 가마솥 밑 한 칸만)"""
from 공 import *
import pathlib,공통 as CC
d=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(CC.L.AR)
for cx,cz,top,pool,cau in((3228,3231,121,89,126),(3533,3086,87,72,92)):
    V=CC.C.load_box(d,cx-1,cx+2,cz-1,cz+2,60,136)[:76,:3,:3]; n=names(V); col=n[pool-60:top+1-60,1,1]; ring=n[top-60].ravel(); print((cx,cz),'구멍 물기둥 이어짐',bool((col=='water').all()),'바닥 둘레 돌',int((np.delete(ring,4)!='water').sum()),'/8 가마솥',n[cau-60,1,1])
