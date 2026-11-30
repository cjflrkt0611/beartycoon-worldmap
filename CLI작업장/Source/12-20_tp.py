# -*- coding: utf-8 -*-
"""12-20 /tp 자리 판독(읽기만): 정본에서 설 수 있는지(발밑 단단·발·머리 빔), 발밑 블록, 그 칸 바이옴. 결과 Editing\\12-20\\tp.json"""
import sys, json, math, struct
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import b31_io as io
import importlib.util
sp = importlib.util.spec_from_file_location('w', str(Path(__file__).resolve().parent/'12-20_걷기.py')); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
REGION = ROOT/'output'/'월드정본'/'BearTycoon_W07_건축배치_정본_20261130_1502'/'dimensions'/'minecraft'/'overworld'/'region'
PTS = [('C1', '① 입구 앞 바깥(문턱 보기)', 4305, 73, 1972, (4320, 74, 1972)),
       ('C1', '① P4 서쪽 사다리 33칸 밑', 4358, 155, 1948, (4358, 175, 1948)),
       ('C1', '① 사다리 중간 쉼턱(1칸)', 4358, 166, 1949, (4358, 175, 1948)),
       ('C1', '① P5 사다리 위', 4359, 188, 1948, (4380, 188, 1925)),
       ('C1', '① P4 남동 끝(선반 오르막 시작 자리)', 4405, 155, 2000, (4460, 170, 1975)),
       ('C1', '① P5 동끝(선반 오르막 끝 자리)', 4405, 188, 1925, (4460, 172, 1960)),
       ('C1', '① 출구 계단 위(06-7)', 4423, 220, 1898, (4658, 215, 1894)),
       ('C2', '② 입구 앞 1칸 턱 2단', 5328, 78, 2257, (5350, 81, 2254)),
       ('C2', '② R2 덩굴 27칸 밑', 5445, 112, 2185, (5444, 125, 2168)),
       ('C2', '② R3 사다리 22칸 앞(어두운 곳)', 5466, 140, 2162, (5475, 150, 2162)),
       ('C2', '② R4 사다리 9칸 밑', 5522, 184, 2168, (5522, 192, 2168)),
       ('C2', '② R5 앞 좁은 굴(폭3·높이3)', 5521, 194, 2176, (5521, 195, 2190)),
       ('C2', '② 출구 계단 위(06-7)', 5484, 223, 2153, (5278, 225, 2096))]
cache = {}
def chunk(x, z):
    cx, cz = x >> 4, z >> 4; rx, rz = cx >> 5, cz >> 5
    k = (cx, cz)
    if k not in cache:
        raw = (REGION/f'r.{rx}.{rz}.mca').read_bytes(); i = (cz & 31)*32+(cx & 31)
        _, root = io.parse(io.payload(raw, i)); cache[k] = (io.chunk_volume(root), io.chunk_biomes(root))
    return cache[k]
out = []
for nm, cap, x, y, z, tgt in PTS:
    v, b = chunk(x, z); lx, lz = x & 15, z & 15
    names = [io.REG.keys[v[yy+64, lz, lx]].split('[')[0].split(':')[-1] for yy in (y-1, y, y+1)]
    T = W.tables([io.REG.keys[v[yy+64, lz, lx]] for yy in (y-1, y, y+1)])
    ok = bool(T['support'][0] and T['nocol'][1] and T['nocol'][2])
    if not ok and T['slab'][0]: ok = bool(T['nocol'][1] and T['nocol'][2])
    sec = (y+64)//16; bi = ((y+64) % 16)//4*16+(lz//4)*4+(lx//4)
    biome = io.BIO.names[b[sec, bi]].split(':')[-1] if b[sec, bi] >= 0 else '?'
    dx, dy, dz = tgt[0]-x, tgt[1]-(y+1.62), tgt[2]-z
    yaw = math.degrees(math.atan2(-dx, dz)); pitch = -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    r = dict(자리=cap, tp=f'/tp @s {x} {y} {z} {yaw:.0f} {pitch:.0f}', 설수있음=ok, 발밑=names[0], 발=names[1], 머리=names[2], 바이옴=biome)
    out.append(r); print(json.dumps(r, ensure_ascii=False))
json.dump(out, open(W.ED/'tp.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
