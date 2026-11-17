"""07-0B 뒷정리(월드 쓰기 없음): 쌍둥이산 r.3.7 새 뜬 블록(06-9 검토 방식 = 바뀐 청크 안, 6방향이 모두 공기인 고체).
06-9 전(백업/06-9/r.3.7)과 지금(백업/07-0B/r.3.7)을 청크마다 비교해, 지금 뜬 칸 중 06-9 전에는 뜬 칸이 아니던 것을 공기로 바꾼다.
출력: Editing/07-0B_편집_뒷정리.npz (load_edits 형식), QA/07-0B_뒷정리.json
실행: python -I Source/07-0B_설계_뒷정리.py"""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, payload, parse, chunk_volume
OLD = (WS/'백업/06-9/r.3.7.mca').read_bytes(); NOW = (WS/'백업/07-0B/r.3.7.mca').read_bytes()
rx, rz = 3, 7
def flo(v):
    nm = REG.names
    air = np.array([n in ('air', 'cave_air', 'void_air') for n in nm])[v]
    wat = np.array([n in ('water', 'bubble_column') for n in nm])[v]
    s = ~air & ~wat
    f = np.zeros(v.shape, bool)
    f[1:-1, 1:-1, 1:-1] = s[1:-1, 1:-1, 1:-1] & air[2:, 1:-1, 1:-1] & air[:-2, 1:-1, 1:-1] & air[1:-1, 2:, 1:-1] & air[1:-1, :-2, 1:-1] & air[1:-1, 1:-1, 2:] & air[1:-1, 1:-1, :-2]
    return f
E = []; OLDV = []; LIST = []; before = after = 0
for i in range(1024):
    po, pn = payload(OLD, i), payload(NOW, i)
    if po == pn or po is None: continue
    _, a = parse(po); _, b = parse(pn)
    va, vb = chunk_volume(a), chunk_volume(b)
    if (va == vb).all(): continue
    fa, fb = flo(va), flo(vb)
    before += int(fa.sum()); after += int(fb.sum())
    new = fb & ~fa
    for y, z, x in np.argwhere(new):
        X = rx*512+(i % 32)*16+x; Z = rz*512+(i//32)*16+z; Y = y-64
        E.append((X, Y, Z, AIR)); OLDV.append(int(vb[y, z, x])); LIST.append(dict(x=int(X), y=int(Y), z=int(Z), 블록=REG.names[vb[y, z, x]]))
# 같은 자리 둘레(±10칸)에 땅에 닿지 않은 작은 나무 조각 덩어리(줄기·잎·덩굴, 40칸 이하)가 더 있으면 함께 걷는다
from b41_vol import load_box
from scipy import ndimage as ndi
nm = np.array(REG.names, dtype=object)
EXTRA = []
done = {(a, b, c) for a, b, c, _ in E}
for p in list(LIST):
    x0, y0, z0 = p['x']-10, p['y']-10, p['z']-10
    Vb = load_box(x0, z0, x0+21, z0+21, y0, y0+21, src=WS/'백업/07-0B', fallback=None)
    isv = np.vectorize(lambda n: n.endswith('_log') or n.endswith('_leaves') or n == 'vine')(nm[Vb])
    solid = ~np.isin(nm[Vb], ['air', 'cave_air', 'void_air', 'water'])
    lab, n = ndi.label(solid, structure=np.ones((3, 3, 3)))
    for li in range(1, n+1):
        m = lab == li
        if m.sum() > 40 or not isv[m].all(): continue
        if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any() or m[:, :, 0].any() or m[:, :, -1].any(): continue
        for y, z, x in np.argwhere(m):
            k = (int(x+x0), int(y+y0), int(z+z0))
            if k in done: continue
            done.add(k); E.append((*k, AIR)); OLDV.append(int(Vb[y, z, x])); EXTRA.append(dict(x=k[0], y=k[1], z=k[2], 블록=REG.names[Vb[y, z, x]]))
e = np.array(E, np.int32).reshape(-1, 4); old = np.array(OLDV, np.int32)
np.savez_compressed(WS/'Editing/07-0B_편집_뒷정리.npz', e=e, old=old, tag=np.zeros(len(e), np.uint8), keys=np.array(REG.keys, dtype=object), box=np.zeros(6, np.int32))
out = dict(방식='06-9 검토 v38c와 같음(바뀐 청크 안, 6방향 공기 고체)', 전_뜬칸=before, 지금_뜬칸=after, 새뜬칸=len(LIST), 목록=LIST,
           함께걷은_떨어진나무조각=EXTRA, 걷는칸합=len(E))
(WS/'QA/07-0B_뒷정리.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out, ensure_ascii=False))
