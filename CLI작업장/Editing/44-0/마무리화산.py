"""화산 세 곳 시안(본/승인판)에 독립 검토에서 나온 것을 좌표로만 고쳐 본/ 에 다시 씀. python 마무리화산.py"""
import subprocess,sys,os
import numpy as np, json, collections, re, math
def 점(s): return [tuple(map(int,q.split(','))) for q in s.split()]
class 본:
    def __init__(s,n):
        d=np.load(f'본/승인판/_{n}.npz',allow_pickle=True); s.n=n; s.d=dict(d); s.V=d['V'].copy(); s.V0=d['V']; s.A=d['A']; s.O=[int(v) for v in d['O']]; s.K=[str(k) for k in d['keys']]
    def i(s,x,y,z): return y-s.O[1],z-s.O[2],x-s.O[0]
    def g(s,x,y,z): return s.K[s.V[s.i(x,y,z)]].split('[')[0][10:]
    def p(s,x,y,z,n,**k):
        if n=='spruce_slab' or n.endswith('_slab'): k={'type':'bottom','waterlogged':'false',**k}
        if n=='oak_fence': k={**{q:'false' for q in('east','north','south','waterlogged','west')},**k}
        if n=='water': k={'level':'0'}
        if n=='grass_block': k={'snowy':'false'}
        t='minecraft:'+n+('['+','.join(f'{a}={k[a]}' for a in sorted(k))+']' if k else '')
        if t not in s.K: print('새 이름',t); s.K.append(t)
        s.V[s.i(x,y,z)]=s.K.index(t)
    def 옛(s,x,y,z): s.V[s.i(x,y,z)]=s.A[s.i(x,y,z)]
    def 끝(s):
        s.d.update(V=s.V,keys=np.array(s.K)); np.savez_compressed(f'본/_{s.n}.npz',**s.d); C=np.argwhere(s.V!=s.A); F=[dict(x=int(x)+s.O[0],y=int(y)+s.O[1],z=int(z)+s.O[2],전=s.K[s.A[y,z,x]],후=s.K[s.V[y,z,x]]) for y,z,x in C]; json.dump(F,open(f'본/{s.n}.json','w',encoding='utf8'),ensure_ascii=False)
        e=s.V!=s.V0; print(s.n,'바뀐 칸',len(F),'승인판과 다른 칸',int(e.sum()),collections.Counter(s.K[a].split('[')[0][10:]+'→'+s.K[b].split('[')[0][10:] for a,b in zip(s.V0[e],s.V[e])).most_common(14))
# 돌기둥: 비탈 발치·물웅덩이·외톨이 이끼는 비탈고침.py(흔 0)
subprocess.run([sys.executable,'-W','ignore','-X','utf8','비탈고침.py','본/승인판/_돌기둥.npz','본/_임시.npz','0'],check=True)
b=본('돌기둥'); d=np.load('본/_임시.npz',allow_pickle=True); assert [str(k) for k in d['keys']]==b.K; b.V=d['V'].copy(); d.close(); os.remove('본/_임시.npz'); b.끝()
b=본('묻힌집')
for q in 점('718,-8,1598 718,-7,1603 719,-9,1605'): assert b.g(*q)=='dark_oak_stairs',q; b.p(*q,'air')
assert b.g(719,-11,1601)=='air'; b.p(719,-11,1601,'dark_oak_log',axis='y'); assert b.g(728,-13,1600)=='cobbled_deepslate'; b.p(728,-13,1600,'air'); b.끝()
b=본('불탄숲'); 줄='1540 -14 1432 x / 1538 -14 1431 x / 1537 -14 1431 x / 1536 -14 1430 x / 1535 -14 1430 x / 1533 -14 1429 x / 1569 -13 1409 z / 1570 -13 1410 z / 1570 -13 1411 z / 1571 -13 1412 z / 1572 -13 1414 z / 1572 -13 1415 z / 1573 -13 1416 z / 1574 -13 1418 z / 1577 -13 1436 x / 1573 -14 1438 x / 1572 -14 1439 x / 1571 -14 1440 x / 1548 -14 1447 x / 1549 -14 1447 x / 1550 -14 1448 x / 1551 -14 1448 x / 1553 -14 1448 x / 1555 -14 1449 x / 1556 -14 1449 x / 1532 -13 1409 z / 1531 -13 1410 z / 1531 -13 1411 z / 1530 -13 1414 z / 1590 -13 1420 z / 1590 -13 1421 z / 1590 -13 1423 z / 1590 -13 1424 z / 1589 -13 1427 z / 1589 -13 1428 z'
for q in 줄.split(' / '): x,y,z,a=q.split(); q=int(x),int(y),int(z); assert b.g(*q).endswith('terracotta'),(q,b.g(*q)); b.p(*q,'dark_oak_log',axis=a)
밑='1499 -14 1417 / 1521 -14 1454 / 1500 -13 1416 / 1500 -13 1417 / 1538 -13 1430 / 1556 -13 1444 / 1531 -13 1467 / 1590 -13 1468 / 1566 -12 1372 / 1585 -12 1405 / 1524 -12 1420 / 1523 -12 1421 / 1584 -12 1434 / 1530 -12 1446 / 1602 -12 1456 / 1586 -12 1457 / 1565 -11 1370 / 1565 -11 1371 / 1584 -11 1385 / 1586 -11 1406 / 1586 -11 1407 / 1523 -11 1420 / 1525 -11 1420 / 1585 -11 1434 / 1600 -11 1457 / 1593 -10 1394 / 1593 -10 1395 / 1594 -10 1395 / 1610 -10 1409 / 1598 -10 1420'
for q in 밑.split(' / '): q=tuple(map(int,q.split())); assert b.g(*q).startswith('dark_oak'),(q,b.g(*q)); b.p(*q,'black_terracotta')
b.끝()
