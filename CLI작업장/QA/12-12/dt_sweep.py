r"""12-12 매크로 묶음 전수 호출(새 판 서버가 떠 있을 때): 매크로는 부를 때 해석되므로 pv·hs·wsm·wlt·wl·cl·s 파일을 모두 한 번씩 콘솔에서 직접 불러 해석 오류를 센다.
cl은 #ym 점수를 -1로 두어 채우기·깎기가 하나도 실행되지 않게 하고(해석만), s는 맨 끝에 돌린 뒤 표시·유령을 지운다. q(설치 단계)는 실제 설치를 하므로 여기서 부르지 않는다.
python -I -X utf8 dt_sweep.py new"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
name = sys.argv[1]; use(name)
from lib12 import send, wait, loglines, fl
from collections import Counter
F = PACKS[name] / 'data/bt_place/function'; T = '@e[tag=tester,limit=1]'
def stems(d): return sorted(p.stem for p in (F / d).glob('*.mcfunction'))
cmds = []
pre = ['forceload remove all', fl(2900, 5030, 3075, 5180), '#wait 5', 'kill @e[tag=tester]', 'summon minecraft:armor_stand 2990.5 110 5100.5 {Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b,Rotation:[180f,0f]}', '#wait 1',
       f'execute as {T} at @s run function bt_place:sel/1181', '#wait 1', 'scoreboard players set #ym bt_pt -1', 'say SWEEP_START']
for s in stems('pv'): cmds.append(f'execute as {T} at @s run function bt_place:pv/{s} {{c:1}}')
for s in stems('hs'): cmds.append(f'execute as {T} at @s run function bt_place:hs/{s} {{v:0}}')
for s in stems('wsm'): cmds.append(f'execute as {T} at @s run function bt_place:wsm/{s} {{v:0}}')
for s in stems('wlt'): cmds.append(f'function bt_place:wlt/{s} {{v:0}}')
for s in stems('wl'): cmds.append(f'function bt_place:wl/{s} {{slot:0}}')
for s in stems('cl'):
    for m in (0, 1): cmds.append(f'execute as {T} at @s run function bt_place:cl/{s} {{m:{m}}}')
ns = len(cmds)
for s in stems('s'): cmds += [f'execute as {T} at @s run function bt_place:s/{s} {{v:0}}', 'kill @e[type=minecraft:marker,tag=bt_anchor]']
post = ['kill @e[type=minecraft:block_display,tag=bt_ghost]', 'kill @e[type=minecraft:marker,tag=bt_anchor]', 'kill @e[type=minecraft:marker,tag=bt_probe]', 'kill @e[tag=tester]', 'forceload remove all', 'say SWEEP_END']
print('부를 함수', {d: len(stems(d)) for d in ('pv', 'hs', 'wsm', 'wlt', 'wl', 'cl', 's')}, '명령 줄', len(cmds))
s0 = len(loglines()); send(pre + cmds + post)
ok, h, n = wait(r'\] SWEEP_END\b', 1, 3000, s0); Ls = loglines()[s0:]
i0 = next(i for i, l in enumerate(Ls) if 'SWEEP_START' in l); Ls = Ls[i0 + 1:]
body = [re.sub(r'^\[[\d:]+\] \[[^\]]+\]: ', '', l) for l in Ls]
okp = re.compile(r'^(Running function|Executed \d+ command|Function .* returned|Killed|No entity was found|Unmarked|\[Not Secure\])')
bad = [l for l in body if not okp.search(l)]
kinds = Counter(re.sub(r'bt_place:[\w/]+', 'bt_place:…', re.sub(r'\d+', 'N', l))[:160] for l in body)
print('끝남' if ok else '시간 초과', '응답 줄', len(body), '정상 아닌 줄', len(bad))
for k, v in kinds.most_common(12): print('   ', v, k)
for l in bad[:30]: print('  !', l[:300])
json.dump(dict(부른수={d: len(stems(d)) for d in ('pv', 'hs', 'wsm', 'wlt', 'wl', 'cl', 's')}, 명령줄=len(cmds), 응답줄=len(body), 정상아닌줄=bad[:200], 종류=kinds.most_common(30)), open(HERE / f'dt_전수호출_{name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
