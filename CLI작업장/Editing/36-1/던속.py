import sys; from 틀 import *
w=sys.argv[1]
def flat(V,O,y,x0,x1,z0,z1,st=1):
    so=TT['air'][V]|TT['plant'][V]; wa=TT['fluid'][V]; print(f'y={y} x{x0}..{x1}'); 
    for z in range(z0,z1+1,st): print(f'{z:5d} '+''.join('~' if wa[y-O[1],z-O[2],x-O[0]] else '.' if so[y-O[1],z-O[2],x-O[0]] else '#' for x in range(x0,x1+1,st)))
if w=='3':
    b=(4925,5012,3430,3625,-10,60); O=(b[0],b[4],b[2]); V=rdw(*b); flat(V,O,8,4940,4996,3452,3516,1)
    _,D=걷기(V,O,(4968,26,3619),{}); 
    for t in((4968,5,3492),(4968,4,3478),(4968,24,3470)): print(t,D.get((t[1]-O[1],t[2]-O[2],t[0]-O[0])))
    for h in(4,8,12,16,20,24): print('북벽 z3474..3462 두께 y',h,''.join('.' if TT['air'][V[h-O[1],z-O[2],4968-O[0]]] else '#' for z in range(3480,3440,-1)))
    print(collections.Counter(names(V[4+10:24+10,3470-O[2]:3476-O[2],4955-O[0]:4982-O[0]]).ravel().tolist()).most_common(8))
if w=='4':
    b=(840,925,1060,1130,10,90); O=(b[0],b[4],b[2]); V=rdw(*b); flat(V,O,33,850,905,1078,1112); so=TT['air'][V]|TT['plant'][V]
    for x in range(860,896,3):
        c=so[31-O[1]:,1095-O[2],x-O[0]] if x<884 else so[27-O[1]:,1095-O[2],x-O[0]]; u=int(np.argmin(c)) if not c.all() else 99; print(x,'빈 높이',u,names(V[31-O[1]-1,1095-O[2],x-O[0]]).item())
if w=='7':
    b=(2832,2925,4530,4600,-32,30); O=(b[0],b[4],b[2]); V=rdw(*b); topmap(V,O,'_배위.png',12,10)
    for y in(-14,-11,-8): flat(V,O,y,2838,2915,4540,4592)
    n=names(V); print(collections.Counter(n[:, 10:60,8:72].ravel().tolist()).most_common(30)); print('물 윗면',int(np.argwhere(n=='water')[:,0].max()+O[1]))
if w=='8':
    b=(1720,1785,4800,4870,40,110); O=(b[0],b[4],b[2]); V=rdw(*b); flat(V,O,65,1722,1782,4805,4866); flat(V,O,71,1722,1782,4805,4866)
