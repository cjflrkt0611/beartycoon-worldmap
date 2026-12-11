"""/tp 자리 판독(설계 뒤 Vn): 발밑 블록, 발·머리 칸, 바이옴. 읽기만."""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np
C = n0.C; io = n0.io; N = io.REG.names
P = {'아칼라': [(166, 92, 4404), (117, 86, 4468)], '멜레멜레': [(242, 100, 3773), (154, 75, 4063)], '포니': [(3299, 83, 4929), (3131, 98, 4929)]}
for NM, pts in P.items():
    V, X0, Z0, B, bn = n0.load(NM); Vn = n0.loadVn(NM)
    for x, y, z in pts:
        c = Vn[:, z-Z0, x-X0]; print(NM, (x, y, z), '발밑', N[c[y-1-C.YLO]], '발', N[c[y-C.YLO]], '머리', N[c[y+1-C.YLO]], '바이옴', bn[B[z-Z0, x-X0]])
