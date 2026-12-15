"""낮춘 세계 사본의 작은 파일 높이를 48 내린다(사본만 고침). python -I -X utf8 작은파일낮춤.py <세계 폴더>
- level.dat: Data/spawn/pos
- players/data/*.dat(+_old): Pos[1], LastDeathLocation/pos (overworld 일 때)
- data/bt_place/command_storage.dat: 이름이 y·y1·y2·ay 인 정수(설치 기록·되돌리기 상자·현재 작업)"""
import sys, gzip, struct, json
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
D = int(__import__('os').environ.get('BT_D', '48'))  # 낮출 칸 수(16의 배수). 12/14 1차 48, 2차 32
W = Path(sys.argv[1]); log = []

def rd(f):
    b = f.read_bytes(); gz = b[:2] == b'\x1f\x8b'
    return gz, io.parse(gzip.decompress(b) if gz else b)
def wr(f, gz, name, root):
    b = io.serialize(name, root); f.write_bytes(gzip.compress(b) if gz else b)
def a3(v):
    a = list(struct.unpack('>3i', v[1])); old = a[1]; a[1] -= D; return (11, struct.pack('>3i', *a)), old, a[1]

f = W/'level.dat'; gz, (n, r) = rd(f)
sp = r['Data'][1]['spawn'][1]; sp['pos'], o, nw = a3(sp['pos']); log.append(f'level.dat 시작 지점 y {o} → {nw}'); wr(f, gz, n, r)

for f in sorted((W/'players/data').glob('*.dat*')):
    gz, (n, r) = rd(f)
    et, P = r['Pos'][1]; y = struct.unpack('>d', P[1])[0]; P = list(P); P[1] = struct.pack('>d', y - D); r['Pos'] = (9, (et, P))
    log.append(f'{f.name} Pos y {y:.2f} → {y-D:.2f}')
    ld = r.get('LastDeathLocation')
    if ld and ld[1].get('dimension', (8, ''))[1] in ('minecraft:overworld', 'overworld'):
        ld[1]['pos'], o, nw = a3(ld[1]['pos']); log.append(f'{f.name} 마지막 죽은 자리 y {o} → {nw}')
    wr(f, gz, n, r)

f = W/'data/bt_place/command_storage.dat'; gz, (n, r) = rd(f); cnt = {}
def walk(v):
    t, x = v
    if t == 10:
        for k, vv in x.items():
            if k in ('y', 'y1', 'y2', 'ay') and vv[0] == 3:
                x[k] = (3, struct.pack('>i', io.I(vv[1], 3) - D)); cnt[k] = cnt.get(k, 0) + 1
            elif vv[0] in (9, 10): walk(vv)
    elif t == 9:
        et, L = x
        if et in (9, 10):
            for e in L: walk((et, e))
walk((10, r)); wr(f, gz, n, r); log.append(f'설치 기록 고친 값 {cnt}')
print('\n'.join(log))
