p='만들기3.py'; s=open(p,encoding='utf8').read()
a=s.index("R += [f'setblock {P(p)} minecraft:air' for p in mem]"); b=s.index("R.append('# 상자 다시 채움')")
s=s[:a]+"""tor = [tuple(p) for p in DV['횃불'] if p[1] == 96]; WIRING = dust + reps
R += [f'setblock {P(p)} minecraft:air' for p in mem + main + dust] + [f'setblock {P(p)} minecraft:{CELL[tuple(p)]}' for p in DV['등']]
R += ['# 중계기를 떼자마자 다시 놓으면 예약된 동작이 남아 기억줄에 짧은 신호가 돌며 등이 깜박임(서버 시험에서 확인) → 10틱 뒤에 놓음', 'schedule function bt_dungeon:d3/wire 10t replace']
LASTW = (WIRING[-1], mem[0])
W('d3/wire', ['# ② 줄 → 중계기 → 반전 횃불 차례로 다시 놓음(실제 힘으로 깨어남). 청크가 내려가 못 놓았으면 다음에 다시 되돌림']
  + [f'setblock {P(p)} minecraft:{CELL[p]}' for p in mdust + mem] + [f'setblock {P(p)} minecraft:{CELL[p]}' for p in ldust + main]
  + [x for p in tor for x in (f'setblock {P(p)} minecraft:air', f'setblock {P(p)} minecraft:{CELL[p]}')]
  + ['scoreboard players set #d3_ok bt_dg 0', f'execute if block {P(mem[-1])} minecraft:repeater if block {P(main[-1])} minecraft:repeater if block {P(ldust[0])} minecraft:redstone_wire run scoreboard players set #d3_ok bt_dg 1',
     'execute if score #d3_ok bt_dg matches 0 run scoreboard players set #d3_dirty bt_dg 1', 'execute if score #d3_ok bt_dg matches 0 run scoreboard players operation #d3_idle bt_dg = #reset_sec bt_dg'])
"""+s[b:]
s=s.replace("LASTW = (WIRING[-1], mem[0])\n","").replace("; WIRING = dust + reps","")
s=s.replace("           loop=['# 3호는","           off=['schedule clear bt_dungeon:d3/wire'],\n           loop=['# 3호는")
s=s.replace("기억 중계기를 떼어 줄 힘을 0으로(줄도 다시 놓아 실제 값으로) → 중계기 다시 놓기 → 반전 횃불·모음줄 다시 놓기(문 닫힘)","중계기·줄을 떼고 10틱 뒤 다시 놓음(기억 지움 → 문 닫힘)")
open(p,'w',encoding='utf8').write(s)
p='시험3.py'; s=open(p,encoding='utf8').read()
for k,v in (('맨발','bare'),('장화','boots')): s=s.replace(f'tag={k}]',f'tag={v}]').replace(f'Tags:["{k}"]',f'Tags:["{v}"]')
s=s.replace("for t in ('맨발', '장화')","for t in ('bare', 'boots')").replace("tag=가짜","tag=fake").replace('"가짜","bt_d3_in"','"fake","bt_d3_in"')
s=s.replace("def stock():","""def quiet():                                            # 되돌린 뒤 기억줄에 신호가 도는지: 0.1초 간격 12번
    for _ in range(12):
        L.append('execute ' + 'unless block {} 97 897 minecraft:repeater[powered=true] ' * 0 + ' '.join(f'unless block {x} 97 897 minecraft:repeater[powered=true]' for x in (4541, 4542, 4544, 4545, 4547, 4548)) + ' ' + ' '.join(f'if block {x} 97 900 minecraft:redstone_lamp[lit=false]' for x in (4542, 4545, 4548)) + ' run scoreboard players add #quiet bt_dg 1'); w(0.1)
    L.append('scoreboard players get #quiet bt_dg'); L.append('scoreboard players set #quiet bt_dg 0')
SL = [(82, 91), (92, 101)]
def base():
    for a, b in SL: L.append(f'clone 4507 {a} 896 4549 {b} 927 4507 {a - 142} 896 replace force')
def same():
    for a, b in SL: cond(f'처음과 같음 Y{a}-{b}', f'blocks 4507 {a} 896 4549 {b} 927 4507 {a - 142} 896 all')
def stock():""")
i=s.index("T('기준 복사')"); j=s.index("T('3 차례"); s=s[:i]+"T('기준 복사'); quiet(); base(); w(1); same()\n"+s[j:]
s=s.replace("T('7 두 번째 풀기')","quiet(); same()\nT('7 두 번째 풀기')").replace("T('7b 되돌림'); state(); stock()","T('7b 되돌림'); state(); stock(); quiet(); same()")
s=s.replace("w(2); T('7b","w(3); T('7b")
open(p,'w',encoding='utf8').write(s)
