"""정본(읽기만)에서 한 높이 평면 글자 그림. python -I -X utf8 층보기.py x0 x1 z0 z1 y [y …]
글자: # 막힘 . 설 수 있음(발 칸·머리 칸 빔, 밑 막힘) _ 빔(밑도 빔) w 물 H 사다리 D 철문(열림 d) T 다락문 B 단추 V 레버 P 판 C 상자 S 표지 o 항아리 J 소리통 ~ 그 밖"""
import sys; from pathlib import Path
WS = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
x0, x1, z0, z1 = map(int, sys.argv[1:5]); ys = list(map(int, sys.argv[5:]))
V, (ox, oz) = L.read_box(x0, z0, x1, z1); K = io.REG.keys
nm = lambda s: s.split('[')[0].replace('minecraft:', '')
AIR = ('air', 'cave_air')
def b(x, y, z): return K[V[y+64, z-oz, x-ox]]
def ch(x, y, z):
    s = b(x, y, z); n = nm(s)
    if n in AIR:
        u = nm(b(x, y-1, z)); h = nm(b(x, y+1, z))
        if u not in AIR and u not in ('water',) and h in AIR + ('ladder',): return '.'
        return '_'
    if n == 'water': return 'w'
    if n == 'ladder': return 'H'
    if n == 'iron_door': return 'd' if 'open=true' in s else 'D'
    if n.endswith('_door'): return 'd' if 'open=true' in s else 'D'
    if n.endswith('trapdoor'): return 't' if 'open=true' in s else 'T'
    if n.endswith('button'): return 'B'
    if n == 'lever': return 'V'
    if n.endswith('pressure_plate'): return 'P'
    if n in ('chest', 'barrel', 'trapped_chest'): return 'C'
    if n.endswith('sign'): return 'S'
    if n == 'decorated_pot': return 'o'
    if n == 'jukebox': return 'J'
    if n == 'lectern': return 'L'
    if n in ('candle',) or n.endswith('_candle') or 'torch' in n or 'lantern' in n: return 'i'
    if n in ('note_block',): return 'N'
    return '#'
for y in ys:
    print(f'--- Y{y}  x{x0}..{x1} (가로), z{z0}..{z1} (세로)')
    print('      ' + ''.join(str(x//10 % 10) if x % 10 == 0 else ' ' for x in range(x0, x1+1)))
    for z in range(z0, z1+1):
        print(f'{z:5d} ' + ''.join(ch(x, y, z) for x in range(x0, x1+1)))
