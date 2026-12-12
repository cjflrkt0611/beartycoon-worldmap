from fld import *
R = json.load(open(HERE/'c3_3.json', encoding='utf8'))
def show(k, x, z, r):
    V, B, X0, Z0 = load(k, False); hb, hv, D, M = geo(k); h = hv[z-Z0-r:z-Z0+r+1, x-X0-r:x-X0+r+1]+Y0; n = np.array(N)[at(V, hv)][z-Z0-r:z-Z0+r+1, x-X0-r:x-X0+r+1]; print(k, x, z, '땅 Y (북→남, 서→동), x', x-r, 'z', z-r); [print(f'{z-r+i:5d} ', ' '.join(f'{v:3d}{m[0]}' for v, m in zip(a, b))) for i, (a, b) in enumerate(zip(h, n))]
show('3', 311, 1891, 9); show('3', 863, 1814, 6); show('1', 2126, 3504, 5); show('2', 5172, 2492, 5); show('1', 2583, 2863, 5)
