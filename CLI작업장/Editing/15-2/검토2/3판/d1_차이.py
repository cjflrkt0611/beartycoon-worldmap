"""검토2-1: 백업 대비 바뀐 칸 전수 목록(단계별).
황혼·엘프 나무: 전 = 나무_*_전, 후 = (가운데들지형_전에 있는 리전이면 그 백업, 아니면 정본) — 지형 단계가 나무 뒤에 같은 리전을 다시 썼으므로.
지형: 전 = 가운데들지형_전, 후 = 정본.
결과: 검토2/diff_<단계>.npz (x,y,z,a,b) + keys.json"""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
OUT = WS/'Editing/15-2/검토2/3판'
BK = WS/'백업/15-2'
TER = BK/'가운데들지형_전/region'
def after_of(name):
    return (TER/name) if (TER/name).exists() else (L.AR/name)
stages = {'지형': (TER, lambda n: L.AR/n)}
k0 = json.load(open(OUT/'keys.json', encoding='utf8'))
for k in k0:
    nm = k.split('[')[0]; pr = {}
    if '[' in k:
        for kv in k[k.index('[')+1:-1].split(','): a_, b_ = kv.split('='); pr[a_] = b_
    io.REG.get(nm, **pr)
assert io.REG.keys[:len(k0)] == k0
summary = {}
for st, (bdir, aft) in stages.items():
    xs, ys, zs, aa, bb = [], [], [], [], []
    per = {}
    for f in sorted(bdir.glob('r.*.mca')):
        rx, rz = map(int, f.stem.split('.')[1:3])
        raw0 = f.read_bytes(); raw1 = aft(f.name).read_bytes()
        nch = 0; ncell = 0
        for i in range(1024):
            p0 = io.payload(raw0, i); p1 = io.payload(raw1, i)
            if p0 == p1: continue
            if not p0 or not p1: per.setdefault('청크없음', []).append((f.name, i)); continue
            v0 = io.chunk_volume(io.parse(p0)[1]); v1 = io.chunk_volume(io.parse(p1)[1])
            d = np.nonzero(v0 != v1)
            nch += 1
            if not len(d[0]): continue
            cz, cx = divmod(i, 32)
            xs.append(d[2]+rx*512+cx*16); zs.append(d[1]+rz*512+cz*16); ys.append(d[0]-64); aa.append(v0[d]); bb.append(v1[d]); ncell += len(d[0])
        per[f.name] = (nch, ncell)
        print(st, f.name, '바뀐청크', nch, '칸', ncell, flush=True)
    cat = lambda l: np.concatenate(l) if l else np.zeros(0, np.int32)
    np.savez_compressed(OUT/f'diff_{st}.npz', x=cat(xs), y=cat(ys), z=cat(zs), a=cat(aa), b=cat(bb))
    summary[st] = {k: v for k, v in per.items()}
json.dump(io.REG.keys, open(OUT/'keys.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(summary, open(OUT/'d1_요약_지형.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('끝')
