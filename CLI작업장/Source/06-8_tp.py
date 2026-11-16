"""06-8 /tp 10곳 판독(저장 월드): 열 맨 위 고체 위를 발 칸으로, 발·머리 칸 빈칸 확인, 발밑 블록·바이옴 → QA/06-8_tp.json
실행: python -I Source/06-8_tp.py"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import props
from b41_vol import load_box, raw_of
from b31_io import REG, BIO, payload, parse, chunk_biomes
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
SJ = {c['번호']: c for c in json.loads((WS/'QA/06-8_선인장조형_설계.json').read_text(encoding='utf8'))['목록'] if '새중심' in c}
def face(x, z, tx, tz): return round(math.degrees(math.atan2(-(tx-x), tz-z)))
spots = [('보스 바닥 가운데(위 보기: 벽·하늘)', 1768, 3852, None, -60, None),
         ('서봉 정상(보스 바닥 쪽 보기)', 1748, 3792, (1768, 3852), 45, None),
         ('동봉 정상(보스 바닥 쪽 보기)', 1841, 3789, (1768, 3852), 40, None),
         ('남쪽 약 300블록(두 산 실루엣·틈 보기)', 1776, 4152, (1785, 3800), -5, None),
         ('북쪽 협곡 입구 길(남쪽 보스 공간 보기)', 1797, 3780, (1772, 3852), 0, None)]
for n in (5, 14, 13, 16, 9):
    c = SJ[n]; x, y, z = c['새중심']
    spots.append((f"선인장 조형 {n}번({c['종류']}, 높이 {c['높이']}, 팔 {c['팔수']})", x+11, z+7, (x, z), 15, None))
P = None; out = []
for name, x, z, tgt, pitch, _ in spots:
    V = load_box(x, z, x+1, z+1, -60, 300, src=REGION, fallback=None)
    P = props(); nm = REG.names
    col = P['solid'][V[:, 0, 0]] & ~P['plant'][V[:, 0, 0]] | P['leaf'][V[:, 0, 0]]
    ty = int(np.nonzero(col)[0].max())
    feet = ty+1-60
    ok = P['passable'][V[ty+1, 0, 0]] and P['passable'][V[ty+2, 0, 0]]
    rn = f'r.{x//512}.{z//512}.mca'; raw = raw_of(REGION, rn); i = ((z//16) % 32)*32+(x//16) % 32
    b = chunk_biomes(parse(payload(raw, i))[1]); yy = feet+64
    bio = BIO.names[b[yy//16, ((yy % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]]
    yaw = face(x, z, *tgt) if tgt else 0
    out.append(dict(자리=name, 명령=f'/tp @s {x} {feet} {z} {yaw} {pitch}', 발밑=nm[V[ty, 0, 0]], 바이옴=bio.replace('minecraft:', ''), 발머리빈칸=bool(ok)))
    print(out[-1])
(WS/'QA/06-8_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
