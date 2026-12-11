"""설계 Vn 과 지금 정본 판독 V 의 차이 → <섬>_칸.json(x,y,z,전,후). 세계 쓰기 0."""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np, json, collections
C = n0.C; io = n0.io
for NM in (sys.argv[1:] or n0.ISLS):
    V, X0, Z0, _, _ = n0.load(NM); Vn = n0.loadVn(NM); D = V != Vn; yy, zz, xx = np.nonzero(D); K_ = io.REG.keys
    cells = [dict(x=int(x+X0), y=int(y+C.YLO), z=int(z+Z0), 전=K_[V[y, z, x]], 후=K_[Vn[y, z, x]]) for y, z, x in zip(yy, zz, xx)]
    json.dump(cells, open(n0.HERE/f'{NM}_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
    be = [c for c in cells if any(s in c['전'] for s in ('chest', 'sign', 'barrel', 'spawner', 'banner', 'bed', 'pot'))]
    print(NM, len(cells), sorted({f'r.{c["x"] >> 9}.{c["z"] >> 9}.mca' for c in cells}), 'Y', int(yy.min()+C.YLO), int(yy.max()+C.YLO), '블록엔티티 있던 칸', len(be), flush=True)
