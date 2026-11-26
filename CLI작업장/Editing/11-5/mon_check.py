r"""수도원 자리(5039,1749 둘레 ±130) 지금 작업장 월드에 건물 블록이 있는지(읽기만). python -I -X utf8 -B mon_check.py"""
import json, numpy as np
from collections import Counter
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
A = np.load(WS + r'\Editing\11-5\wind.npz'); N = json.load(open(WS + r'\Editing\11-5\wind_names.json', encoding='utf8'))['블록']
X0, Z0 = 4096, 1024
sl = (slice(1749 - 130 - Z0, 1749 + 130 - Z0), slice(5039 - 130 - X0, 5039 + 130 - X0))
g = A['g'][sl].astype(int); top = A['top'][sl].astype(int); tid = A['tid'][sl]
print('꼭대기 최고', int(top.max()), '땅 최고', int(g.max()), '꼭대기−땅 >8 칸', int(((top - g) > 8).sum()))
print('꼭대기 블록', Counter(N[k] for k in tid[(top - g) > 3]).most_common(12))
