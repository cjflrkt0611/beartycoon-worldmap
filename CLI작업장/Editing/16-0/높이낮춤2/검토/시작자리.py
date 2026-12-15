"""level.dat 시작 지점·플레이어 위치가 땅 속·공중인지(읽기만)."""
import sys, gzip, struct
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import gk
io = gk.io
for W, nm in ((gk.S, '정본'), (gk.B, '백업')):
    r = io.parse(gzip.decompress((W/'level.dat').read_bytes()))[1]
    sp = r['Data'][1]['spawn'][1]; x, y, z = struct.unpack('>3i', sp['pos'][1])
    print(nm, 'level.dat spawn', (x, y, z), {k: v[1] for k, v in sp.items() if k != 'pos'})
    col = [(yy, gk.block(W, x, yy, z)) for yy in range(y - 4, y + 4)]
    print('  열', col)
    print('  설수있음', gk.stand(W, x + .5, y, z + .5))
    # 땅 맨 위
    top = max(yy for yy in range(-64, 320) if gk.block(W, x, yy, z) not in ('minecraft:air', 'minecraft:cave_air'))
    print('  맨 위 비공기', top, gk.block(W, x, top, z))
    for f in sorted((W/'players/data').glob('*.dat')):
        p = io.parse(gzip.decompress(f.read_bytes()))[1]
        P = [struct.unpack('>d', q)[0] for q in p['Pos'][1][1]]; dim = p.get('Dimension', (8, '?'))[1]
        print(' ', f.name, 'Pos', [round(v, 2) for v in P], dim, 'OnGround', io.I(p['OnGround'][1], 1) if 'OnGround' in p else None)
        d = 'minecraft/overworld' if 'overworld' in dim else dim.replace(':', '/')
        print('   ', gk.stand(W, P[0], P[1], P[2], d))
        ld = p.get('LastDeathLocation')
        if ld: print('    마지막 죽은 자리', ld[1]['dimension'][1], struct.unpack('>3i', ld[1]['pos'][1]))
