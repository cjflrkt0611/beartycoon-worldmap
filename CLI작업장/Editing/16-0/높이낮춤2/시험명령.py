"""32칸 낮춘 사본 시험 서버 명령 만들기. 던전길찾기 칸_N.json의 '후' 블록(상태 없는 것)을 y-D 자리에서 확인한다.
python -I -X utf8 시험명령.py <D> <출력 in 파일>  → 리전 목록도 찍음"""
import json, sys
from pathlib import Path
D = int(sys.argv[1]); OUT = Path(sys.argv[2])
G = Path(__file__).resolve().parents[1]/'던전길찾기'
L = ['say A 시작', 'scoreboard players get #token_v2 bt_dg']
regs = set(); chk = []
for n in range(1, 8):
    c = json.load(open(G/f'{n}/칸_{n}.json', encoding='utf8')); c = c['칸'] if isinstance(c, dict) else c
    xs = [k['x'] for k in c]; zs = [k['z'] for k in c]
    L.append(f'forceload add {min(xs)} {min(zs)} {max(xs)} {max(zs)}')
    for k in c: regs.add(f"{k['x']>>9}.{k['z']>>9}")
    ok = [k for k in c if not k['후'].split('[')[0].endswith('air') and 'water' not in k['후']][:4]  # 상태는 떼고 블록 이름만
    for i, k in enumerate(ok):
        b = k['후'].split('[')[0]
        chk.append(f"execute if block {k['x']} {k['y']-D} {k['z']} {b} run say OK{n}_{i} {b}")
        chk.append(f"execute if block {k['x']} {k['y']} {k['z']} {b} run say 옛높이{n}_{i}")
    if not ok: chk.append(f'say 칸{n} 확인할 블록 없음')
L.append('#wait 25')
L += chk
for n in range(1, 8): L += [f'function bt_dungeon:now{n}', '#wait 3']
L += ['scoreboard players get #token_v2 bt_dg', 'execute if block 3082 -64 3219 minecraft:bedrock run say OK0 기반암', 'say B 끝', 'stop']
OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text('\n'.join(L) + '\n', encoding='utf8')
print(','.join(sorted(regs))); print('확인줄', sum(1 for x in chk if 'OK' in x))
