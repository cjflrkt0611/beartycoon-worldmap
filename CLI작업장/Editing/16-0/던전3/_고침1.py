p='던전3_설계.py'; s=open(p,encoding='utf8').read()
a="""    for yy in (96, 98):                                  # 과녁 테"""
assert a in s
s=s.replace(a,"""    S(x + 2, TY, 896, 'light_blue_stained_glass', n + ' 횃불 위 유리(힘이 옆 기억줄로 새지 않게)')
"""+a)
b=s[s.index("for z in range(897, 906): S(4537, 94, z"):s.index("S(4536, 94, 905, 'redstone_wall_torch")]
s=s.replace(b,"""for z in range(897, 900): S(4537, 94, z, 'polished_deepslate', '②모음줄 받침'); wire(4537, 95, z, '②모음줄')
S(4537, 94, 900, 'polished_deepslate', '②모음줄 받침'); S(4537, 95, 900, 'repeater[delay=1,facing=north,locked=false,powered=true]', '②모음줄 내림 중계기')
S(4537, 95, 901, 'polished_deepslate', '②내림 블록(중계기가 힘 → 밑 줄)')
for z in range(901, 905): S(4537, 93, z, 'polished_deepslate', '②모음줄 받침'); wire(4537, 94, z, '②모음줄(아래)')
for z in range(902, 906): S(4537, 95, z, 'polished_deepslate', '②모음줄 덮개')
S(4537, 94, 905, 'polished_deepslate', '②문 횃불 받침(모음줄이 힘)')
""")
open(p,'w',encoding='utf8').write(s)
