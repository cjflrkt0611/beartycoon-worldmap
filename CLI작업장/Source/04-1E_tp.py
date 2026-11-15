"""04-1E /tp 좌표: 동굴 안 설 수 있는 칸 12곳(+참고 3곳)을 저장된 작업장 월드에서 골라 발밑 블록·바이옴을 판독. 출력 QA/04-1E_tp좌표.json
실행: python -I Source/04-1E_tp.py"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import payload, parse, chunk_biomes, BIO
ED = WS/'Editing'; QA = WS/'QA'
def biome(x, y, z):
    cx, cz = x//16, z//16
    raw = (REGION/f'r.{cx//32}.{cz//32}.mca').read_bytes()
    _, root = parse(payload(raw, 32*(cz % 32)+cx % 32))
    bb = chunk_biomes(root)
    n = (y+64)//16; ly = ((y+64) % 16)//4
    return BIO.names[bb[n][(ly << 4) | (((z % 16)//4) << 2) | ((x % 16)//4)]]
OUT = []
def pick(name, meta, V, box, names, near, label):
    P = props(); best = None
    for (x, y, z, n) in meta['walk']:
        if n not in names: continue
        iy, iz, ix = y-box[4], z-box[1], x-box[0]
        if not (1 <= iy < V.shape[0]-2): continue
        c0, c1, cb = V[iy, iz, ix], V[iy+1, iz, ix], V[iy-1, iz, ix]
        if not (P['air'][c0] and P['air'][c1] and P['full'][cb]): continue
        d = (x-near[0])**2+(z-near[1])**2+(4*(y-near[2])**2 if len(near) > 2 else 0)
        if best is None or d < best[0]: best = (d, x, y, z, REG.names[cb])
    _, x, y, z, below = best
    OUT.append(dict(곳=label, tp=f'/tp {x} {y} {z}', 발밑=below, 바이옴=biome(x, y, z), 동굴=name))
for nm, sel in (('동굴1', None), ('동굴2', None)):
    M = json.loads((ED/f'04-1E_{nm}_meta.json').read_text(encoding='utf8')); box = M['box']
    V = load_box(*box, src=REGION)
    if nm == '동굴1':
        ent = [w for w in M['walk'] if w[3] == '진입 굴']; xe = max(w[0] for w in ent)
        b5 = M['bubble']['cells'][0]; cc = M['crack']['c']
        pick(nm, M, V, box, ['진입 굴'], (xe-4, 1967), '① 진입 굴 끝(홀이 열리는 곳)')
        pick(nm, M, V, box, ['S1 선반'], (4395, 1915), '① S1 북벽 선반(홀 바닥에서 감아 오르는 길, P1 웅덩이 내려다봄)')
        pick(nm, M, V, box, ['P3'], (4425, 2003), '① 중간 단 P3(남동 선반)')
        pick(nm, M, V, box, ['P4'], (b5[0]-6, b5[1]-18), '① P4 걷는 길(커튼 뒤 바위 기둥 옆)')
        pick(nm, M, V, box, ['P5'], (b5[0]+3, b5[1]+1), '① P5 기포 기둥 출구 옆')
        pick(nm, M, V, box, ['P6'], (4388, 1922), '① P6 샘 방')
        pick(nm, M, V, box, ['S3 벽 속 굴'], (M['marks'][0][1], 0) if False else (4352, 1985), '참고 ① S3 벽 속 굴(채광창 W1 곁)')
    else:
        RC = M['rooms_c']
        pick(nm, M, V, box, ['입구 굴'], (5360, 2228), '② 입구 굴 안(R1 앞)')
        pick(nm, M, V, box, ['R1'], (RC['R1'][0]-12, RC['R1'][1]+4), '② R1 물안개 방')
        pick(nm, M, V, box, ['R2'], (RC['R2'][0]+2, RC['R2'][1]+16), '② R2 바람 창 방')
        pick(nm, M, V, box, ['R3'], (M['curtain'][0]-10, M['curtain'][1]+6), '② R3 커튼 회랑 동쪽(커튼 앞)')
        pick(nm, M, V, box, ['R4'], (RC['R4'][0]+8, RC['R4'][1]-8), '② R4 굴뚝 폭포 방')
        pick(nm, M, V, box, ['R5'], (RC['R5'][0]-14, RC['R5'][1]-4), '② R5 운석 방')
        pick(nm, M, V, box, ['문간'], (5392, 2240), '참고 ② 문간 방(철문·버튼)')
        pick(nm, M, V, box, ['지름길 곁굴'], (5418, 2236), '참고 ② 지름길 수직굴 위(뛰어내리는 곳 옆)')
(QA/'04-1E_tp좌표.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
for o in OUT: print(o)
