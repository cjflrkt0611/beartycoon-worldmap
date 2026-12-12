s=open('시험3.py',encoding='utf8').read()
s=s.replace("replace force')","strict replace force')",1)
s=s.replace("'setblock 4548 95 925 minecraft:air'","'setblock 4548 95 925 minecraft:cave_air'").replace("'setblock 4548 95 926 minecraft:air'","'setblock 4548 95 926 minecraft:cave_air'")
s=s.replace("T('3 차례","L.append('scoreboard players set #d3_fresh bt_dg 0')   # 사람이 안에 있을 때와 같게\nT('3 차례").replace("T('7 두 번째 풀기')","L.append('scoreboard players set #d3_fresh bt_dg 0'); T('7 두 번째 풀기')")
open('시험3.py','w',encoding='utf8').write(s)
src=s.split("L += ['scoreboard players set #reset_sec")[0]
t=src+r'''
# 시험5: 붙임 전 과녁3 실패 원인 — 같은 화살을 여러 번, 화살·과녁·줄을 찍음
L += ['forceload add 4496 880 4560 944']; w(8)
def probe():
    L.append('data get entity @e[type=arrow,limit=1,sort=nearest,x=4547,y=97,z=900] Pos')
    cond('과녁3힘', 'block 4547 97 900 minecraft:target[power=0]')
    for n, p in (('중계899', '4547 97 899'), ('중계897a', '4547 97 897'), ('중계897b', '4548 97 897')): cond(n, f'block {p} minecraft:repeater[powered=true]')
T('가 붙임 전, 1→2→3 그대로')
for i in (1, 2): shoot(i); w(2)
shoot(3); w(0.3); probe(); w(0.3); probe(); w(1.5); state()
for r in range(6):
    T(f'나{r} 화살3 다시'); L.append('kill @e[type=arrow]'); shoot(3); w(0.3); probe(); w(0.3); probe(); w(1.5); state()
L += ['scoreboard players set #d3_built bt_dg 1']
for r in range(12):
    T(f'다{r} 붙임 뒤 세 과녁'); L += ['function bt_dungeon:now3']; w(2); L += ['scoreboard players set #d3_fresh bt_dg 0']
    for i in [(1,2,3),(2,3,1),(3,1,2),(3,2,1),(1,3,2),(2,1,3)][r % 6]: shoot(i, r); w(1.2); 
    state()
T('끝'); w(1); L.append('stop'); (HERE / '서버/in/01.txt').write_text('\n'.join(L) + '\n', encoding='utf8'); print(len(L))
'''
open('시험5.py','w',encoding='utf8').write(t)
