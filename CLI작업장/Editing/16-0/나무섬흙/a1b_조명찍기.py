"""도감 조명 나무 하나의 조명 둘레를 층마다 글자로 찍는다(읽기만). python -I -X utf8 a1b_조명찍기.py t289"""
import sys, numpy as np
from pathlib import Path
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); T = ROOT/'review/claude/나무분류/나무'
t = sys.argv[1]
d = np.load(T/f'{t}.npz'); pal = [str(p).replace('minecraft:', '') for p in d['pal']]; v = d['v']
nm = np.array([p.split('[')[0] for p in pal]); N = nm[v]
def ch(n):
    if n == 'air': return '.'
    if n == 'glowstone': return 'G'
    if n.endswith('stained_glass') or n == 'glass': return 'g'
    if n.endswith('_wood'): return 'W'
    if n.endswith('_log'): return 'L'
    if n.endswith('_leaves'): return ','
    if n.endswith('fence'): return 'f'
    if n == 'chain' or n.endswith('chain'): return 'c'
    return '?'
glow = np.argwhere(N == 'glowstone'); glass = np.argwhere(np.char.endswith(N, 'stained_glass'))
pts = np.vstack([glow, glass])
y0, z0, x0 = pts.min(0)-2; y1, z1, x1 = pts.max(0)+3
y0 = max(y0, 0); z0 = max(z0, 0); x0 = max(x0, 0)
print(t, 'pal', pal)
print('발광석', glow.tolist()[:30])
for y in range(y1-1, y0-1, -1):
    print(f'--- y={y}')
    for z in range(z0, min(z1, N.shape[1])):
        print(''.join(ch(N[y, z, x]) for x in range(x0, min(x1, N.shape[2]))))
