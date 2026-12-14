import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def col(W, x, z, ys):
    rx, rz = x >> 9, z >> 9; cx, cz = x >> 4, z >> 4; i = (cx & 31) + (cz & 31)*32
    raw = (W/f'dimensions/minecraft/overworld/region/r.{rx}.{rz}.mca').read_bytes()
    v = io.chunk_volume(io.parse(io.payload(raw, i))[1])
    return [(y, io.REG.names[int(v[y+64, z & 15, x & 15])]) for y in ys]
print('시작점 새', col(NEW, 3082, 3219, range(119, 125)))
print('시작점 옛', col(OLD, 3082, 3219, range(167, 173)))
print('플레이어 새', col(NEW, 4503, 969, range(92, 97)))
print('플레이어 옛', col(OLD, 4503, 969, range(140, 145)))
