"""보고용 좌표 판독(정본): 열의 맨 위 땅(물·식물 무시) y와 블록, 위 2칸"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
import scan151 as S
pts = [(4000, 2762), (4040, 2760), (3990, 2769), (3990, 2770), (3938, 2756), (3945, 2758), (2088, 1400), (2088, 1401), (2087, 1401), (2089, 1401), (4165, 2760), (4165, 2761), (2725, 2038), (2740, 2055), (2696, 1964), (2740, 2150), (2034, 1397), (2909, 3241)]
V, (X0, Z0) = read_box(2000, 1380, 4200, 3260, 'after') if False else (None, (0, 0))
for x, z in pts:
    V, (X0, Z0) = read_box(x, z, x, z, 'after'); T = S.tables(); nm = io.REG.keys
    g = T['ground'][V[:, z-Z0, x-X0]]; y = 383-int(np.argmax(g[::-1]))
    col = V[:, z-Z0, x-X0]
    print((x, y-64, z), nm[col[y]], '| 위', nm[col[y+1]].split(':')[-1][:30], nm[col[y+2]].split(':')[-1][:30], '| 아래', nm[col[y-1]].split(':')[-1][:20])
