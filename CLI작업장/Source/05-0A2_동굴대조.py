"""05-0A2(05-0A_동굴대조.py 복사, 출력 이름만 바꿈) r.8.3(04-1B 동굴①·진입로 리전) 3D 대조(읽기만): 백업/05-0시험/r.8.3 와 지금 작업장 r.8.3 의 블록·바이옴을 청크 볼륨 전체로 비교해
바뀐 칸이 동굴① 상자(04-1B_동굴1_meta box)·동굴① 판 칸(carved)·바람 진입로 잠금 16칸(b23 wind_entry_lock)에 몇 개 걸리는지 센다.
출력: QA/05-0A2_동굴대조.json. 실행: python -I Source/05-0A2_동굴대조.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import payload, parse, chunk_volume, chunk_biomes
from b23_접경 import wind_entry_lock
ED = WS/'Editing'; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/05-0시험'
meta = json.loads((ED/'04-1B_동굴1_meta.json').read_text(encoding='utf8')); box = meta['box']
E16, _ = wind_entry_lock(ED)
a = (REGION/'r.8.3.mca').read_bytes(); b = (BK/'r.8.3.mca').read_bytes()
blk = []; bio = []
for i in range(1024):
    pa, pb = payload(a, i), payload(b, i)
    if pa == pb or pa is None: continue
    _, ra = parse(pa); _, rb = parse(pb)
    va, vb = chunk_volume(ra), chunk_volume(rb)
    cx, cz = 8*32 + i % 32, 3*32 + i//32
    yy, zz, xx = np.nonzero(va != vb)
    for y, z, x in zip(yy, zz, xx): blk.append((cx*16+x, y-64, cz*16+z))
    ba, bb = chunk_biomes(ra), chunk_biomes(rb)
    ss, kk = np.nonzero(ba != bb)
    for s, k in zip(ss, kk):
        y4, z4, x4 = k >> 4, (k >> 2) & 3, k & 3
        bio.append((cx*16+x4*4, s*16-64+y4*4, cz*16+z4*4))
blk = np.array(blk).reshape(-1, 3); bio = np.array(bio).reshape(-1, 3)
x0, z0, x1, z1, y0, y1 = box          # 04-1B meta box = [x0, z0, x1, z1, y아래, y위]
def inbox(p, pad=0): return ((p[:, 0] >= x0-pad) & (p[:, 0] <= x1+pad) & (p[:, 2] >= z0-pad) & (p[:, 2] <= z1+pad)) if len(p) else np.zeros(0, bool)
out = dict(r83_바뀐블록=int(len(blk)), r83_바뀐바이옴칸=int(len(bio)),
           바뀐블록_X범위=[int(blk[:, 0].min()), int(blk[:, 0].max())] if len(blk) else None, 바뀐블록_Z범위=[int(blk[:, 2].min()), int(blk[:, 2].max())] if len(blk) else None,
           바뀐바이옴_X범위=[int(bio[:, 0].min()), int(bio[:, 0].max()+3)] if len(bio) else None,
           동굴1_상자=box, 동굴1_상자안_블록변경=int(inbox(blk).sum()), 동굴1_상자둘레16칸_블록변경=int(inbox(blk, 16).sum()),
           동굴1_상자안_바이옴변경=int(inbox(bio, 3).sum()),
           진입로잠금16_블록변경=int(E16[blk[:, 2], blk[:, 0]].sum()) if len(blk) else 0,
           진입로잠금16_바이옴변경=int(sum(E16[z:z+4, x:x+4].any() for x, _, z in bio)))
(QA/'05-0A2_동굴대조.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out, ensure_ascii=False))
