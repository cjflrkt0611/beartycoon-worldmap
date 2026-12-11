"""동쪽 해안 판독(읽기만): x5560-5999, z1240-2720 맨 위 고체 y, 물 맨 위 y, 윗면 블록, 바이옴(지면 높이 4칸 칸), 인공 블록 표."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
XA, XB, ZA, ZB = 5552, 6000, 1232, 2720
SX, SZ = XB-XA, ZB-ZA
H = np.full((SZ, SX), -99, np.int16); WT = np.full((SZ, SX), -999, np.int16); TB = np.zeros((SZ, SX), np.int32); TT = np.zeros((SZ, SX), np.int32)
BI = np.full((SZ//4, SX//4), -1, np.int32)
for z0 in range(ZA, ZB, 128):
    for x0 in range(XA, XB, 128):
        V, (X0, Z0) = L.read_box(x0, z0, min(x0+127, XB-1), min(z0+127, ZB-1))
        nm = io.REG.names
        air = np.array([n in ('air', 'cave_air', 'void_air') for n in nm]); wat = np.array([n in ('water', 'bubble_column') for n in nm])
        soft = np.array([n in ('air', 'cave_air', 'void_air', 'water', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'dandelion', 'poppy', 'leaf_litter', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'sugar_cane', 'lily_pad') or n.endswith(('_leaves', 'tulip', '_carpet', 'sapling')) for n in nm])
        sv = soft[V]; top = 383-np.argmax(~sv[::-1], 0)
        na = ~air[V]; tt = 383-np.argmax(na[::-1], 0)
        w = wat[V]; wt = np.where(w.any(0), 383-np.argmax(w[::-1], 0), -999+64)
        a0, b0 = x0-X0, z0-Z0; sx = min(128, XB-x0); sz = min(128, ZB-z0)
        H[z0-ZA:z0-ZA+sz, x0-XA:x0-XA+sx] = (top-64)[b0:b0+sz, a0:a0+sx]
        WT[z0-ZA:z0-ZA+sz, x0-XA:x0-XA+sx] = (wt-64)[b0:b0+sz, a0:a0+sx]
        T = np.take_along_axis(V, top[None], 0)[0]; TB[z0-ZA:z0-ZA+sz, x0-XA:x0-XA+sx] = T[b0:b0+sz, a0:a0+sx]
        T2 = np.take_along_axis(V, tt[None], 0)[0]; TT[z0-ZA:z0-ZA+sz, x0-XA:x0-XA+sx] = T2[b0:b0+sz, a0:a0+sx]
    print('z', z0, flush=True)
# 바이옴(청크마다)
for z in range(ZA, ZB, 16):
    for x in range(XA, XB, 16):
        f = L.AR/f'r.{x//512}.{z//512}.mca'
        raw = f.read_bytes(); p = io.payload(raw, (z % 512//16)*32+x % 512//16)
        if not p: continue
        b = io.chunk_biomes(io.parse(p)[1])
        for k in range(16):
            for zz in range(4):
                for xx in range(4):
                    hz, hx = (z-ZA)+zz*4+2, (x-XA)+xx*4+2
                    y = int(H[hz, hx]); sec = (y+64)//16; cy = ((y+64) % 16)//4
                    BI[(z-ZA)//4+zz, (x-XA)//4+xx] = b[sec, (cy << 4) | (zz << 2) | xx]
            break
np.savez_compressed('판독_동해안.npz', H=H, WT=WT, TB=TB, TT=TT, BI=BI, origin=np.array([XA, ZA]))
json.dump(dict(names=io.REG.keys, bio=io.BIO.names), open('판독_동해안_이름.json', 'w', encoding='utf8'), ensure_ascii=False)
print('끝')
