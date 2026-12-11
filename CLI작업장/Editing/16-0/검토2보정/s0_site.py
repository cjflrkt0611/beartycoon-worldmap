"""현장 판독(읽기만): 열마다 지반 높이 H, 물 맨 위 WT, 윗면 블록, 나무·인공 유무 → site_<이름>.npz"""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토2보정')
import c0, numpy as np
from c0 import io
def site(nm, x0, z0, x1, z1, base=None):
    V, (X0, Z0) = c0.read(x0, z0, x1, z1, base=base)
    V = V[:, z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]
    H = c0.ground(V)
    w = c0.WATER()[V]; WT = np.where(w.any(0), 383-np.argmax(w[::-1], 0)-64, -999)
    TOP = np.take_along_axis(V, (H+64)[None], 0)[0]
    tr = c0.TREE()[V].any(0); ar = c0.ART()[V].any(0)
    np.savez_compressed(c0.HERE/f'site_{nm}.npz', H=H, WT=WT, TOP=TOP, TREE=tr, ART=ar, origin=np.array([x0, z0]))
    return V, H, WT, TOP
if __name__ == '__main__':
    nm, *a = sys.argv[1:]
    V, H, WT, TOP = site(nm, *map(int, a[:4]))
    print(nm, H.shape, H.min(), H.max(), (WT > -999).sum())
