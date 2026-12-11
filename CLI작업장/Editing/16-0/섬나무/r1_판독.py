"""세 섬 상자를 지금 정본에서 다시 읽어 vol_<섬>.npz 저장(섬2 s1과 같은 꼴). 읽기만."""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np, time
C = n0.C; io, L = C.io, C.L
if C.game_on(): sys.exit('게임이 켜져 있어 읽지 않음')
for nm in (sys.argv[1:] or n0.ISLS):
    x0, z0, x1, z1 = C.ISL[nm]; X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.zeros((C.YHI-C.YLO, Z1-Z0, X1-X0), np.uint16); B = np.zeros((Z1-Z0, X1-X0), np.int16); cache = {}; t0 = time.time()
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            f = L.AR/f'r.{X//512}.{Z//512}.mca'
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if not p: continue
            root = io.parse(p)[1]; v = io.chunk_volume(root)
            V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = v[C.YLO+64:C.YHI+64]
            bb = io.chunk_biomes(root); sec = bb[(70+64)//16].reshape(4, 4, 4)[1]
            B[Z-Z0:Z-Z0+16, X-X0:X-X0+16] = np.kron(sec, np.ones((4, 4), np.int16))
    np.savez_compressed(n0.HERE/f'vol_{nm}.npz', V=V, keys=np.array(io.REG.keys), origin=np.array([X0, Z0]), BIO=B, bnames=np.array(io.BIO.names))
    print(nm, V.shape, f'{time.time()-t0:.0f}s', flush=True)
