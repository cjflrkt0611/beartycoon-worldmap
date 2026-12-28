"""우물 기둥 이력: r.6.6 이 든 백업을 쓴 시각 차례로"""
from 공 import *
import pathlib,time as tm
R=pathlib.Path(__file__).resolve().parents[2]/'백업'; c=[]
for p in R.rglob('r.6.6.mca'):
    if 'entities' in str(p) or 'poi' in str(p) or 'bt_place' in str(p) or p.stat().st_mtime<time.mktime((2026,12,15,0,0,0,0,0,-1)): continue
    c.append((p.stat().st_mtime,p))
import 공통 as CC
AR=pathlib.Path(CC.L.AR)
def col(d): return names(CC.C.load_box(pathlib.Path(d),3227,3230,3230,3233,86,134)[:48,:3,:3])[:,1,1]
def rle(n,y0=86):
    o=[];
    for i,q in enumerate(n):
        if o and o[-1][0]==q: o[-1][2]=y0+i
        else: o.append([q,y0+i,y0+i])
    return ' '.join(f'{q[:12]}{a}~{b}' for q,a,b in o)
pr=None; c.sort(); print(len(c),'개')
for t,p in c+[(0,None)]:
    try: s=rle(col(p.parent if p else AR))
    except Exception as e: s='읽기 실패 '+repr(e)[:80]
    if s!=pr or p is None or t>time.mktime((2026,12,22,0,0,0,0,0,-1)): print(tm.strftime('%m/%d %H:%M',tm.localtime(t)) if p else '지금',str(p.relative_to(R))[:50] if p else '',s[40:110])
    pr=s
