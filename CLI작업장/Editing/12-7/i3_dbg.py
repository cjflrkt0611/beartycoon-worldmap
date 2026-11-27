import sys, os, json, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib7 import *
import entrycheck as E, passcheck as PC
import work, work2
print(open(os.path.join(HERE, 'light구멍.json'), encoding='utf-8').read()[:1500])
d = pickle.load(open(os.path.join(HERE, 'snap', 'vol_stack2.pkl'), 'rb'))
B, raw = d['b'], d['raw']
print('규칙이 바꾼 칸', [(p, a, c) for p, a, c in diff(raw, B)])
print('유리 문제', [(p, k, B[p]) for p, k, _ in E.window_issues(B)])
R = work2.nojump_reach(B)
DZ = -9
for (x, z) in ((0, 9), (0, 8), (0, 7), (0, 6), (0, 5), (0, 4), (0, 3), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (2, -1), (2, -2)):
    print((x, z), 'reach', sorted(h for (a, c, h) in R if (a, c) == (x, z + DZ)), [(y, B.get((x, y, z + DZ))) for y in (-1, 0, 1, 2)])
