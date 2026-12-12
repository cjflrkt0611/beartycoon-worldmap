"""정본(읽기만): 사막·가운데 들의 맨 땅 높이, 윗면, 지은 것(원목·흙·돌 아닌 블록), 땅속(Y+10 밑 45칸) 빈칸 여부를 지도로."""
import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from walk import *
SC = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad')
for nm, (X0, Z0, X1, Z1) in {'사막': (4096, 2816, 5632, 4608), '가운데': (1536, 1792, 4096, 3584)}.items():
    S = (Z1-Z0, X1-X0); H = np.zeros(S, np.int16); T = np.zeros(S, np.int32); HOL = np.zeros(S, np.int16); WAT = np.zeros(S, bool); TR = np.zeros(S, bool)
    for z in range(Z0, Z1, 256):
        for x in range(X0, X1, 256):
            V, o = box(L.AR, x, z, x+255, z+255); V = V[:, z-o[1]:z-o[1]+256, x-o[0]:x-o[0]+256]
            soft = lut(lambda n: n in ('air','cave_air','water','vine','bee_nest','bush','leaf_litter') or n in PLANT or n.endswith(('_leaves','_log','_wood','_fence','carpet','_tulip')))[V]; ai = lut(lambda n: n in ('air','cave_air','water','lava'))[V]; w = lut(lambda n: n == 'water')[V]; tr = lut(lambda n: n.endswith(('_log','_wood','_leaves')))[V]
            h = 383-np.argmax(~soft[::-1], 0); zi, xi = np.indices(h.shape); s = slice(z-Z0, z-Z0+256), slice(x-X0, x-X0+256); H[s] = h-64; T[s] = V[h, zi, xi]; WAT[s] = w[h+1, zi, xi]; TR[s] = tr[100:].any(0)
            c = np.cumsum(ai, 0); HOL[s] = np.clip(c[h-5, zi, xi]-c[np.maximum(h-60, 0), zi, xi], 0, 999)
    np.savez_compressed(SC/f'옮김_{nm}.npz', H=H, T=T, HOL=HOL, WAT=WAT, TR=TR, org=(X0, Z0), N=np.array(N)); print(nm, H.min(), H.max(), flush=True)
