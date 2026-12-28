from 공 import *
# 우물 둘레 기둥 단면: (3228,3231), (3533,3086) 두 우물
for cx,cz,y0,y1 in((3228,3231,30,135),(3533,3086,30,110)):
    V=rdw(cx-8,cx+9,cz-8,cz+9,y0,y1); n=names(V); print('==',cx,cz)
    prev=None
    for y in range(y1-1,y0-1,-1):
        r=n[y-y0,8,3:14]; s=' '.join(q[:9].ljust(9) for q in r)
        if s!=prev: print(y,s)
        prev=s
