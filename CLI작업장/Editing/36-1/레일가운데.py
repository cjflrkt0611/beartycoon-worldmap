"""이미 지은 입구의 광차 길을 포탈 자리 한가운데(u=0)로 옮김. 광Nr.py 가 _M 을 정하고 부름"""
from 틀 import *
Q_={'광1':((3241,90,3240),'north',-2),'광3':((1136,-8,2523),'north',2),'광4':((4974,-5,2865),'south',2),'광5':((1110,43,1228),'west',2),'광7':((4054,-14,505),'west',2),'광8':((3311,-7,5210),'east',2),'광9':((1868,-5,4467),'east',2),'광10':((2861,-3,1370),'north',2)}
(x,y,z),FC,ru=Q_[_M]; O=(x-30,y-16,z-30); A=rdw(x-30,x+31,z-30,z+31,y-16,y+26); V=A.copy(); l=L_(V,O,x,y,z,FC); a_=L_(A,O,x,y,z,FC); end=-9; sg=1 if ru>0 else -1
old=[v for v in range(end-3,12) if a_.g(ru,0,v)=='rail']; assert old and min(old)==end,(_M,old)
tie=a_.g(ru,-1,end+1); bed=a_.g(ru,-1,end+2); print(_M,'옛 레일 줄',min(old),max(old),'침목·바닥',tie,bed)
cut=collections.Counter()
def put(u,h,v,i): V[l.idx(u,h,v)]=i
for v in range(end-1,max(old)+1):
    br=v<=end+1                                          # 짐 부리는 갈래가 지나는 줄
    for u in(ru,ru+sg):                                  # 옛 줄 자리: 반대쪽 바닥을 그대로 비춰 되돌림
        if a_.g(u,0,v)=='rail': put(u,0,v,AIR)
        if br and sg>0: continue
        n=a_.g(-u,-1,v); ok=not a_.soft(-u,-1,v) and not n.endswith(('_slab','_stairs','_planks')) and 땅인가(n) or n in('prismarine','prismarine_bricks','deepslate_tiles','polished_deepslate','polished_blackstone','smooth_sandstone','polished_blackstone_bricks')
        g=n if ok else 'stone'
        if g=='dirt' and l.soft(u,0,v): g='grass_block'
        l.s_(u,-1,v,g)
    for u in(-1,0,1):
        l.s_(u,-1,v,bed if v%2 else tie)
        if a_.soft(u,-2,v): l.s_(u,-2,v,'stone')
        for h in range(0,3):
            n=a_.g(u,h,v)
            if n not in('air','cave_air') and (n=='rail' or v<0 or h==0): cut[n]+=n!='rail'; put(u,h,v,AIR)
    if v>end: l.rail(0,0,v,'v')
l.rail(0,0,end,('inn','right'))
u=1
while u<=2 or a_.g(u,0,end)=='rail' :
    if u>12: break
    if a_.g(u,0,end)!='rail' or u<=2:
        for v in(end-1,end,end+1): l.s_(u,-1,v,bed if u%2 else tie); l.s_(u,-2,v,'stone') if a_.soft(u,-2,v) else None
    l.rail(u,0,end,'u'); u+=1
print('갈래 끝',u,'막음',a_.g(u,0,end),'치운 것',{k:c for k,c in cut.items() if c})
if '그림' in sys.argv:
    e=[(_M+' 정면',)+tuple([tuple(np.array(l.w(0,2.2,-17),float)),tuple(np.array(l.w(0,3.0,2),float)),70]),(_M+' 위에서',tuple(np.array(l.w(1,13,-13),float)),tuple(np.array(l.w(1,0,-4),float)),85)]
    if _M in('광1',): e[1]=(_M+' 옆에서',tuple(np.array(l.w(-5,4.5,-13),float)),tuple(np.array(l.w(1,0,-5),float)),85)
    찍기(V,O,e,f'_레일_{_M}.png',cols=2,cave=_M in('광1','광5'),size=(600,380))
