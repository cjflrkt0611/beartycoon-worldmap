"""05-0B4 3차원 대조(읽기만): 27리전 바뀐 청크마다 백업과 작업장 블록을 모두 비교해, 바뀐 블록이 설계 칸(지면 y=G 바닥, G+1 덮개, G+2 윗칸)에만 있는지 센다.
또 폭포 동굴 파낸 칸·구조물 블록(판자·반블록·계단·울타리·벽돌·통나무 등)·물·얼음 변경 수. 출력 QA/05-0B4_3D대조.json. 실행: python -I Source/05-0B4_3D대조.py"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/05-0B4'
KW = ('planks', 'slab', 'stairs', 'fence', 'bricks', 'wall', '_log', '_wood', 'lantern', 'torch', 'door', 'glass', 'chain', 'ladder', 'water', 'lava', 'ice', 'bubble', 'glow', 'amethyst', 'magma', 'vine')
def job(rn):
    from b31_io import payload, parse, chunk_volume, REG
    S = np.load(ED/'05-0B4_전판독.npz'); G = S['g']; del S
    Z = np.load(ED/'05-0B4_설계.npz'); J = json.loads((ED/'05-0B4_설계.json').read_text(encoding='utf8')); w = J['창']
    ED_ = np.zeros((6144, 6144), bool); h, ww = Z['EDIT'].shape; ED_[w['z0']:w['z0']+h, w['x0']:w['x0']+ww] = (Z['NT'] >= 0) | (Z['NC'] >= 0)
    CAVEY = np.load(ED/'05-0B4_동굴발자국.npz')['CAVEY']
    rx, rz = map(int, rn.split('.')[1:3]); a = (REGION/(rn+'.mca')).read_bytes(); b = (BK/(rn+'.mca')).read_bytes()
    r = dict(청크=0, 바뀐블록=0, 설계칸밖=0, 지면아래=0, 동굴발자국열_지면아래=0, 민감블록변경={}, 밖목록=[])
    for i in range(1024):
        pa = payload(a, i); pb = payload(b, i)
        if pa is None or pa == pb: continue
        _, ra = parse(pa); _, rb = parse(pb); va = chunk_volume(ra); vb = chunk_volume(rb)
        d = va != vb
        if not d.any(): continue
        r['청크'] += 1
        yy, zz, xx = np.nonzero(d); gx = rx*512 + (i % 32)*16 + xx; gz = rz*512 + (i//32)*16 + zz; y = yy - 64
        gg = G[np.minimum(gz, 5999), np.minimum(gx, 5999)].astype(int)
        ok = ED_[gz, gx] & (y >= gg) & (y <= gg+2)
        r['바뀐블록'] += int(d.sum()); r['설계칸밖'] += int((~ok).sum()); r['지면아래'] += int((y < gg).sum())
        r['동굴발자국열_지면아래'] += int(((CAVEY[np.minimum(gz, 5999), np.minimum(gx, 5999)] < 999) & (y < gg)).sum())
        for k in np.nonzero(~ok)[0][:3]:
            if len(r['밖목록']) < 8: r['밖목록'].append((int(gx[k]), int(y[k]), int(gz[k]), REG.names[vb[yy[k], zz[k], xx[k]]], REG.names[va[yy[k], zz[k], xx[k]]]))
        for nb_, na_ in zip(vb[d], va[d]):
            for nm in (REG.names[nb_], REG.names[na_]):
                if any(k in nm for k in KW):
                    key = f'{REG.names[nb_]}→{REG.names[na_]}'; r['민감블록변경'][key] = r['민감블록변경'].get(key, 0) + 1; break
    return rn, r
if __name__ == '__main__':
    t0 = time.time()
    RS = json.loads((ED/'05-0B4_설계.json').read_text(encoding='utf8'))['리전']
    out = {}
    with Pool(6) as p:
        for rn, r in p.imap_unordered(job, RS): out[rn] = r; print(rn, {k: v for k, v in r.items() if k != '밖목록'}, flush=True)
    tot = {k: sum(v[k] for v in out.values()) for k in ('청크', '바뀐블록', '설계칸밖', '지면아래', '동굴발자국열_지면아래')}
    sens = {}
    for v in out.values():
        for k, c in v['민감블록변경'].items(): sens[k] = sens.get(k, 0) + c
    (QA/'05-0B4_3D대조.json').write_text(json.dumps(dict(합=tot, 민감블록변경=sens, 리전=out), ensure_ascii=False, indent=1), encoding='utf8')
    print('합', tot, '민감', sens, f'{time.time()-t0:.0f}s')
