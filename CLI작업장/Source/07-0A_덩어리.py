"""07-0A 읽기만: 3D 연결 덩어리 나누기.
마술학원: 인공 블록(Y>=YMIN)을 팽창 후 연결 → 덩어리. 바람: 공기 아닌 모든 블록(보이드 월드)을 연결.
출력 Editing/07-0A_<세이브>_lab.npz (lab int16 [y,z,x]), QA/07-0A_덩어리_<세이브>.json
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from scipy import ndimage as ndi
from b70_save import cat, short
WS = Path(__file__).resolve().parents[1]

def run(name, tag, mode, ymin, dil):
    d = np.load(WS/f'Editing/07-0A_{name}_{tag}_vol.npz'); vol = d['vol']; keys = list(d['keys']); X0, Y0, Z0 = int(d['X0']), int(d['Y0']), int(d['Z0'])
    cats = np.array([cat(k) for k in keys], np.int8)
    if mode == 'art': m = cats[vol] == 9
    else: m = cats[vol] != 0
    if ymin is not None: m[:max(0, ymin-Y0)] = False
    st = ndi.generate_binary_structure(3, 3)
    md = ndi.binary_dilation(m, st, iterations=dil) if dil else m
    lab, n = ndi.label(md, st); lab[~m] = 0
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    order = np.argsort(-sizes)
    rows = []; remap = np.zeros(len(sizes), np.int16)
    for rank, i in enumerate(order[:200], 1):
        if sizes[i] == 0: break
        remap[i] = rank
    lab = remap[lab]
    objs = ndi.find_objects(lab)
    for rank, sl in enumerate(objs, 1):
        if sl is None: continue
        mm = lab[sl] == rank; bc = np.bincount(vol[sl][mm].ravel(), minlength=len(keys))
        top = sorted(((short(keys[i]), int(c)) for i, c in enumerate(bc) if c), key=lambda t: -t[1])
        agg = {}
        for k, c in top: agg[k] = agg.get(k, 0)+c
        rows.append(dict(id=rank, n=int(mm.sum()), X=[sl[2].start+X0, sl[2].stop-1+X0], Y=[sl[0].start+Y0, sl[0].stop-1+Y0],
                         Z=[sl[1].start+Z0, sl[1].stop-1+Z0], top=list(agg.items())[:10]))
    np.savez_compressed(WS/f'Editing/07-0A_{name}_lab.npz', lab=lab, X0=X0, Y0=Y0, Z0=Z0)
    (WS/f'QA/07-0A_덩어리_{name}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding='utf8')
    for r in rows[:40]: print(r['id'], r['n'], 'X', r['X'], 'Z', r['Z'], 'Y', r['Y'], r['top'][:6])

if __name__ == '__main__':
    if sys.argv[1] == '바람': run('바람', '전체', 'all', None, 0)
    else: run('마술학원', '본체', 'art', int(sys.argv[2]) if len(sys.argv) > 2 else 45, 2)
