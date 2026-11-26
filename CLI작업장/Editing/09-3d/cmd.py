"""명령 파일 넣기: cmd.py <원본 .txt> <번호>. 원본 안 '#poll N 표지' 줄은 0.5초마다 'bt_busy 없으면 say 표지' N줄로 펼침.
'#idle 표지' = bt_busy 없을 때 표지를 한 번 말할 때까지 기다리게 하지는 못하므로 #poll로 씀."""
import sys, os
SRV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3d\srv\in'
src, no = sys.argv[1], sys.argv[2]
out = []
for l in open(src, encoding='utf8').read().splitlines():
    if l.startswith('#GND'):
        if 'gnd' in sys.argv[3:]: out.append('execute as @e[tag=tester] at @s run function bt_place:gnd')
        continue
    if l.startswith('#poll '):
        _, n, tag = l.split()
        for _ in range(int(n)):
            out += ['#wait 0.5', f'execute unless entity @e[type=minecraft:marker,tag=bt_busy] run say {tag}']
    else: out.append(l)
tmp = os.path.join(SRV, f'_{no}.tmp'); open(tmp, 'w', encoding='utf8').write('\n'.join(out) + '\n')
os.replace(tmp, os.path.join(SRV, f'{no}.txt')); print('넣음', no, len(out), '줄')
