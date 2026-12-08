"""15-2 ③ 구역 칠 판독(읽기만): 가운데 들 x1300–3950, z1550–2950 의 지면 지도.
g 지면 Y(자연+인공 단단한 칸, 나무 뺌), gid 지면 블록 전역 번호, up 바로 위 블록, top 윗면(나무 포함),
tree3 지면 -3..+4 안 나무, art 지면 -3..+4 안 인공, wet 지면 위 유체, bio 지표 바이옴(4×4, 지면+1 높이).
python -I -X utf8 z1_판독.py → 판독.npz"""
import sys, importlib.util
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
sp = importlib.util.spec_from_file_location('c121', str(SRC / '12-1_공통.py')); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
import b94_lib as L
io = C.io
OUT = Path(__file__).parent
OX, OZ, X1, Z1 = 1300, 1550, 3951, 2951          # 끝 미포함
W, H = X1 - OX, Z1 - OZ
_kc = [np.zeros(0, np.int8)]
def kinds():
    n = len(io.REG.names)
    if len(_kc[0]) < n: _kc[0] = np.concatenate([_kc[0], np.array([C.kind_of(x) for x in io.REG.names[len(_kc[0]):]], np.int8)])
    return _kc[0]
g = np.full((H, W), -999, np.int16); gid = np.zeros((H, W), np.int32); up = np.zeros((H, W), np.int32); top = np.full((H, W), -999, np.int16)
tree3 = np.zeros((H, W), bool); art = np.zeros((H, W), bool); wet = np.zeros((H, W), bool)
bio = np.full(((H + 3) // 4 + 1, (W + 3) // 4 + 1), -1, np.int32)
for rz in range(OZ // 512, (Z1 - 1) // 512 + 1):
    for rx in range(OX // 512, (X1 - 1) // 512 + 1):
        p = L.AR / f'r.{rx}.{rz}.mca'
        if not p.exists(): continue
        raw = p.read_bytes()
        for i in range(1024):
            cx, cz = rx * 32 + (i & 31), rz * 32 + (i >> 5)
            if cx * 16 + 16 <= OX or cx * 16 >= X1 or cz * 16 + 16 <= OZ or cz * 16 >= Z1: continue
            pl = io.payload(raw, i)
            if pl is None: continue
            _, root = io.parse(pl); v = io.chunk_volume(root); k = kinds()[v]
            sol = k >= 4; gi = 383 - np.argmax(sol[::-1], 0); gi[~sol.any(0)] = 0
            ne = (k != 0) & (k != 2); ti = 383 - np.argmax(ne[::-1], 0); ti[~ne.any(0)] = 0
            fl = k == 1; fi = 383 - np.argmax(fl[::-1], 0); fi[~fl.any(0)] = -1
            zz, xx = np.mgrid[0:16, 0:16]
            t3 = np.zeros((16, 16), bool); a3 = np.zeros((16, 16), bool)
            for dy in range(-3, 5):
                kk = k[np.clip(gi + dy, 0, 383), zz, xx]; t3 |= kk == 3; a3 |= kk == 5
            ax0, az0 = max(OX, cx * 16), max(OZ, cz * 16); ax1, az1 = min(X1, cx * 16 + 16), min(Z1, cz * 16 + 16)
            s_ = (slice(az0 - cz * 16, az1 - cz * 16), slice(ax0 - cx * 16, ax1 - cx * 16)); d_ = (slice(az0 - OZ, az1 - OZ), slice(ax0 - OX, ax1 - OX))
            g[d_] = (gi - 64)[s_]; top[d_] = (ti - 64)[s_]; gid[d_] = v[gi, zz, xx][s_]; up[d_] = v[np.clip(gi + 1, 0, 383), zz, xx][s_]
            tree3[d_] = t3[s_]; art[d_] = a3[s_]; wet[d_] = (fi > gi)[s_]
            cb = io.chunk_biomes(root)
            for bz in range(4):
                for bx in range(4):
                    wx, wz = cx * 16 + bx * 4, cz * 16 + bz * 4
                    if not (OX - 3 <= wx < X1 and OZ - 3 <= wz < Z1): continue
                    gy = int(gi[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4].max()); y4 = min(95, (gy + 1) // 4); sec, yy = y4 // 4, y4 % 4
                    bio[(wz - OZ + 3) // 4, (wx - OX + 3) // 4] = cb[sec, (yy << 4) | (bz << 2) | bx]
        print('읽음', p.name, flush=True)
# bio 칸 (i,j) 는 세계 4×4 칸 x = OX-3+... 가 아니라 정렬된 4배수 칸: 원점 bx0 = (OX//4)*4
np.savez_compressed(OUT / '판독.npz', g=g, gid=gid, up=up, top=top, tree3=tree3, art=art, wet=wet, bio=bio, keys=np.array(io.REG.keys),
                    bionames=np.array(io.BIO.names), origin=np.array([OX, OZ]), bio_origin=np.array([(OX // 4) * 4, (OZ // 4) * 4]))
print('저장', g.shape, bio.shape)
