"""05-0B3 진단 4(읽기만): B1BEDGE(05-0B1b 칸 가장자리) 칸 수와 곧은 경계 검출 여부."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
import b50_검사 as K
ED = Path(__file__).resolve().parents[1]/'Editing'
Z = np.load(ED/'05-0B3_설계.npz'); J = json.loads((ED/'05-0B3_설계.json').read_text(encoding='utf8'))
x0, z0 = J['창']['x0'], J['창']['z0']
f = Z['FIN'].astype(int); HC, WC = f.shape
ALc = Z['ALLOW'].reshape(HC, 4, WC, 4).all((1, 3)); b1 = Z['B1BZM'][2::4, 2::4]
d = ndi.distance_transform_edt(~ALc)
E = b1 & (d <= 6)
print('b1칸', int(b1.sum()), 'B1BEDGE', int(E.sum()), 'ALc', int(ALc.sum()))
i = (3592-z0)//4; j0 = (2088-x0)//4
print('d at line', d[i:i+3, j0:j0+3].tolist(), 'b1', b1[i:i+3, j0:j0+3].tolist())
E2 = (Z['DONE'] & ~Z['ALLOW'])[2::4, 2::4] & (d <= 6)
print('E2', int(E2.sum()), 'line cells E2', E2[i-1:i+2, j0:j0+16].sum(1).tolist(), 'ALc', ALc[i-1:i+2, j0:j0+16].sum(1).tolist())
for m, nm in ((ALc, 'ALc'), (ALc | E, 'ALc|E'), (ALc | E2, 'ALc|E2'), (np.ones_like(ALc), '전체')):
    n0, l0, k0 = K.biome_lines(f, m, 16, 0)
    print(nm, n0, [(l['x']*4+x0, l['z']*4+z0, l['길이']) for l in l0])
