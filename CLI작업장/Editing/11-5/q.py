r"""판독(_후)에서 자리별 땅 높이·맨 위 블록·바이옴: q.py x,z x,z ..."""
import sys, json, numpy as np
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
A = np.load(WS + r'\Editing\11-5\wind_후.npz'); N = json.load(open(WS + r'\Editing\11-5\wind_후_names.json', encoding='utf8'))
X0, Z0 = 4096, 1024
for a in sys.argv[1:]:
    x, z = map(int, a.split(','))
    i, j = z - Z0, x - X0
    print(x, z, '땅', int(A['g'][i, j]), '물높이', int(A['fl'][i, j]), N['블록'][A['gid'][i, j]], '꼭대기', int(A['top'][i, j]), N['블록'][A['tid'][i, j]], N['바이옴'][A['bio'][i, j]])
