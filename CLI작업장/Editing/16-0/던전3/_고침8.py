s=open('던전3_설계.py',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("S(4535, 94, 905, 'polished_deepslate', '②문 밑 바닥')","""S(4535, 94, 905, 'polished_deepslate', '②문 밑 바닥')
BTN = (4534, 96, 904); S(*BTN, 'stone_button[face=wall,facing=north,powered=false]', '②문 안쪽 단추')      # 2층에서 접속을 끊은 사이 되돌려져 문이 닫혀도 안에서 열고 나오게
sign(4533, 96, 904, 'north', ['문이 닫혀 있으면', '옆 단추를 눌러라', '잠깐 열린다', ''])""")
r("'light_blue_stained_glass', SIGN}\n","'light_blue_stained_glass', 'stone_button', SIGN}\n")
r("if nm(s) == 'lever' and prop(s, 'powered') == 'true': strong","if nm(s) in ('lever', 'stone_button') and prop(s, 'powered') == 'true': strong")
r("if n == 'lever': return 15","if n in ('lever', 'stone_button'): return 15")
r("'iron_trapdoor', 'chest', SIGN}","'iron_trapdoor', 'chest', 'stone_button', SIGN}")
r("{'ladder', 'candle', SIGN, 'lever', ","{'ladder', 'candle', SIGN, 'lever', 'stone_button', ")
r("OPEN = dict(OPENST)","stB, pwB = settle({BTN: 'stone_button[face=wall,facing=north,powered=true]'}); SIM['문 안쪽 단추 → 철문(등은 그대로 꺼짐)'] = [door_open(stB), any('lit=true' in after(p, stB) for p in LAMPS)]; SIM['단추 뒤 철문 닫힘'] = not door_open(settle({**stB, BTN: D[BTN]})[0])\nOPEN = dict(OPENST)")
open('던전3_설계.py','w',encoding='utf8').write(s)
t=open('시험3.py',encoding='utf8').read()
a="T('8 가루눈"; assert t.count(a)==1
t=t.replace(a,"""T('7c 문 안쪽 단추(눌린 상태를 흉내)')
def poke(): L.extend(['setblock 4535 95 904 minecraft:stone', 'setblock 4535 95 904 minecraft:cave_air'])
L.append('setblock 4534 96 904 minecraft:stone_button[face=wall,facing=north,powered=true]'); poke(); w(1); state()
L.append('setblock 4534 96 904 minecraft:stone_button[face=wall,facing=north,powered=false]'); poke(); w(1); state(); same()
"""+a)
open('시험3.py','w',encoding='utf8').write(t)
