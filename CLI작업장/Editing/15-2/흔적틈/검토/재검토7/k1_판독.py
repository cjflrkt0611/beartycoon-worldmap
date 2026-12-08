"""구역칠 7판 독립 검토(읽기만): 정본을 새로 읽어 열마다 지면·위 칸·주변 표식, 4×4 지표 바이옴과 세로 바이옴 묶음을 저장.
python -I -X utf8 r1_판독.py → k1_판독.npz"""
import sys, importlib.util
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io, b94_lib as L
sp = importlib.util.spec_from_file_location('c121', str(SRC / '12-1_공통.py')); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
OUT = Path(__file__).parent
OX, OZ, X1, Z1 = 1280, 1536, 3968, 2960     # 4·16 정렬, 끝 미포함
W, H = X1 - OX, Z1 - OZ
kc = np.zeros(0, np.int8)
def kinds():
    global kc
    n = len(io.REG.names)
    if len(kc) < n: kc = np.concatenate([kc, np.array([C.kind_of(x) for x in io.REG.names[len(kc):]], np.int8)])
    return kc
gy = np.full((H, W), -999, np.int16); gk = np.zeros((H, W), np.int32); u1 = np.zeros((H, W), np.int32); u2 = np.zeros((H, W), np.int32)
ty = np.full((H, W), -999, np.int16); tk = np.zeros((H, W), np.int32)
f_path = np.zeros((H, W), bool); f_wat = np.zeros((H, W), bool); f_tree = np.zeros((H, W), bool); f_art = np.zeros((H, W), bool)
f_snow = np.zeros((H, W), bool)
bh, bw = H // 4, W // 4
bsurf = np.full((bh, bw), -1, np.int32); bnother = np.zeros((bh, bw), np.int16); bother = np.full((bh, bw), -1, np.int32)
bbelow = np.full((bh, bw), -1, np.int32)   # 지면-8 바로 아래 칸 바이옴(지하 확인)
for rz in range(OZ // 512, (Z1 - 1) // 512 + 1):
    for rx in range(OX // 512, (X1 - 1) // 512 + 1):
        p = L.AR / f'r.{rx}.{rz}.mca'
        if not p.exists(): continue
        raw = p.read_bytes()
        for i in range(1024):
            cx, cz = rx * 32 + (i & 31), rz * 32 + (i >> 5)
            if cx * 16 < OX or cx * 16 >= X1 or cz * 16 < OZ or cz * 16 >= Z1: continue
            pl = io.payload(raw, i)
            if pl is None: continue
            _, root = io.parse(pl); v = io.chunk_volume(root); k = kinds()[v]
            names = io.REG.names
            sol = k >= 4; gi = 383 - np.argmax(sol[::-1], 0); gi[~sol.any(0)] = 0
            ne = k != 0; ti = 383 - np.argmax(ne[::-1], 0); ti[~ne.any(0)] = 0
            zz, xx = np.mgrid[0:16, 0:16]
            d = (slice(cz * 16 - OZ, cz * 16 - OZ + 16), slice(cx * 16 - OX, cx * 16 - OX + 16))
            gy[d] = gi - 64; gk[d] = v[gi, zz, xx]; u1[d] = v[np.clip(gi + 1, 0, 383), zz, xx]; u2[d] = v[np.clip(gi + 2, 0, 383), zz, xx]
            ty[d] = ti - 64; tk[d] = v[ti, zz, xx]
            isp = np.array([n == 'minecraft:dirt_path' or n == 'dirt_path' for n in names]); 
            isw = np.array([('water' in n) for n in names]); iss = np.array([n.split(':')[-1] in ('snow', 'snow_block', 'powder_snow') for n in names])
            fp = np.zeros((16, 16), bool); fw = fp.copy(); ft = fp.copy(); fa = fp.copy(); fs = fp.copy()
            for dy in range(-2, 4):
                vv = v[np.clip(gi + dy, 0, 383), zz, xx]; kk = k[np.clip(gi + dy, 0, 383), zz, xx]
                fp |= isp[vv]; fw |= (kk == 1) | isw[vv]; ft |= kk == 3; fa |= (kk == 5) & ~isp[vv]; fs |= iss[vv]
            f_path[d] = fp; f_wat[d] = fw; f_tree[d] = ft; f_art[d] = fa; f_snow[d] = fs
            cb = io.chunk_biomes(root)
            for bz in range(4):
                for bx in range(4):
                    g4 = gi[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4]
                    y4t = min(95, (int(g4.max()) + 1) // 4); y4s = max(0, (int(g4.min()) - 8) // 4)

                    stack = np.array([cb[y // 4, ((y % 4) << 4) | (bz << 2) | bx] for y in range(96)])
                    s = stack[y4t]; I, J = (cz * 16 - OZ) // 4 + bz, (cx * 16 - OX) // 4 + bx
                    bsurf[I, J] = s
                    up = stack[y4s:]; oth = up[up != s]
                    bnother[I, J] = len(oth); bother[I, J] = oth[0] if len(oth) else -1
                    bbelow[I, J] = stack[y4s - 1] if y4s > 0 else -1
        print('읽음', p.name, flush=True)
np.savez_compressed(OUT / 'k1_판독.npz', gy=gy, gk=gk, u1=u1, u2=u2, ty=ty, tk=tk, f_path=f_path, f_wat=f_wat, f_tree=f_tree, f_art=f_art, f_snow=f_snow,
                    bsurf=bsurf, bnother=bnother, bother=bother, bbelow=bbelow, keys=np.array(io.REG.keys), bionames=np.array(io.BIO.names), origin=np.array([OX, OZ]))
print('저장', gy.shape)
