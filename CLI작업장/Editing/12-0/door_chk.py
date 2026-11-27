import os, sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
R = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region')
cache = {}
def blk(x, y, z):
    k = (x >> 9, z >> 9)
    if k not in cache: cache[k] = (open(os.path.join(R, f'r.{k[0]}.{k[1]}.mca'), 'rb').read(), {})
    raw, ch = cache[k]
    i = ((x >> 4) & 31) + ((z >> 4) & 31) * 32
    if i not in ch: ch[i] = io.chunk_volume(io.parse(io.payload(raw, i))[1])
    return io.REG.keys[int(ch[i][y + 64, z & 15, x & 15])][10:]
print('길드 회관 동쪽 문 줄(z=3231, x 3239–3247)')
for y in (207, 206, 205, 204):
    print(y, [blk(x, y, 3231).split('[')[0] for x in range(3239, 3248)])
print('새 발전소 기준점 둘레', [blk(3087, y, 5050).split('[')[0] for y in (98, 99, 100)])
print('옛 발전소 자리', [blk(3093, y, 5020).split('[')[0] for y in (96, 98, 100, 110)])
