s=open('던전3_설계.py',encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
r("seg('I', 3, 6, 10, 11)","seg('I', 3, 7, 10, 11)")
r("for x in (4517, 4518): S(x, 93, 914,","""for (a, r_) in ((4, 7), (5, 7), (9, 12), (10, 12)):        # 디딤 뒤 얼음 막이: 미끄러져 온 사람이 부딪혀 멈춤(2칸 높이, 위로 못 오름)
    for y in (93, 94, 95, 96): S(4508 + a, y, 914 - r_, 'packed_ice' if y < 96 else 'blue_ice', '①얼음 막이(부딪혀 멈춤)')
for x in (4517, 4518): S(x, 93, 914,""")
open('던전3_설계.py','w',encoding='utf8').write(s)
m=open('미끄럼모의.py',encoding='utf8').read()
m=m.replace("x += vx; z += vz; ny = y + vy","""ox, oz = x, z; x += vx
            if hit(x, z): x = ox; vx = 0
            z += vz
            if hit(x, z): z = oz; vz = 0
            ny = y + vy""").replace("def foot(x, z)","def hit(x, z): return any(C.get((math.floor(x + a), 95, math.floor(z + b)), '') == 'packed_ice' for a in (-.3, .3) for b in (-.3, .3))\ndef foot(x, z)")
open('미끄럼모의.py','w',encoding='utf8').write(m)
