# 들마다 지금/전 상자를 스크래치에 떠 둔다 (Y40..151, 여백 40)
from lib import *
META = {}
C = {k: cells(f'들{k}') for k in F}
for k in F:
    c = C[k]; X0, Z0 = [max(0, int(c[:, i].min()-40)//16*16) for i in (0, 2)]; X1, Z1 = [min(5999, (int(c[:, i].max()+40)//16+1)*16-1) for i in (0, 2)]; META[k] = (X0, Z0, X1, Z1)
    for t, base in (('V', NOW), ('B', OLD)):
        A = np.lib.format.open_memmap(TMP/f'{t}_{k}.npy', 'w+', np.int16, (NY, Z1-Z0+1, X1-X0+1))
        for z in range(Z0, Z1+1, 128):
            for x in range(X0, X1+1, 512):
                x1, z1 = min(x+511, X1), min(z+127, Z1); v, o = L.read_box(x, z, x1, z1, base=base); A[:, z-Z0:z1-Z0+1, x-X0:x1-X0+1] = v[Y0+64:Y0+64+NY, z-o[1]:z1-o[1]+1, x-o[0]:x1-o[0]+1]
        A.flush(); del A
    reg_save(); json.dump(META, open(TMP/'meta.json', 'w')); print(k, META[k], len(K), flush=True)
