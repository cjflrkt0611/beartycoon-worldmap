import sys; from 공통 import *
V = load(sys.argv[1])[0] if sys.argv[1] != '지금' else snap('쌍둥이'); x0, x1, z0, z1, y0, y1 = BOX['쌍둥이']; T = C.tables(); w = T['water'][V[-14-y0]] & T['air'][V[-13-y0]]; w[:, :1750-x0] = 0; w[:, 1840-x0:] = 0
lab, n = ndi.label(w); print('북 강과 남 강이 한 덩어리', lab[3640-z0, 1786-x0], lab[3990-z0, 1790-x0])
wd = [(z, int((lab[z-z0] == lab[3640-z0, 1786-x0]).sum())) for z in range(3640, 3992)]; print('가장 좁은 곳', sorted(wd, key=lambda t: t[1])[:5])
for z in list(range(3646, 3666, 2))+list(range(3900, 3924, 4))+list(range(3950, 3964, 3)): print(z, *(''.join('W' if T['water'][V[y-y0, z-z0, x-x0]] else '.' if T['air'][V[y-y0, z-z0, x-x0]] else '#' for x in range(1770, 1815)) for y in (-14, -13)))
