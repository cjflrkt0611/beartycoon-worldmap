"""09-5 뒷정리: 로비 창(2560–4095)에서 원목·받침에 닿지 않은 잎 덩어리(떠 있는 잎)를 지운다. 실행: python -I Source/09-5_뜬잎지우기.py [plan|write]"""
import sys, numpy as np
from pathlib import Path
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'; tot = 0
for a in range(3):
    for b in range(3):
        x0, z0 = 2560+a*512, 2560+b*512
        V, (X0, Z0) = L.read_box(x0-16, z0-16, x0+527, z0+527); V0 = V.copy(); N = io.REG.names
        leaf = np.array([n.endswith('_leaves') for n in N])[V]; lg = np.array([n.endswith(('_log', '_wood', '_fence')) for n in N])[V]
        op = np.array([n in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'bush', 'vine', 'glow_lichen') for n in N])[V]
        lab, n = nd.label(leaf, np.ones((3, 3, 3)))
        if not n: continue
        sup = nd.binary_dilation(lg | (~op & ~leaf), nd.generate_binary_structure(3, 1)) & leaf
        ok = np.zeros(n+1, bool); ok[np.unique(lab[sup])] = True
        fl = leaf & ~ok[lab]; fl[:, :16] = fl[:, -16:] = False; fl[:, :, :16] = fl[:, :, -16:] = False
        if fl.any():
            V[fl] = io.REG.get('air'); tot += int(fl.sum())
            if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print('떠 있는 잎 지움', tot, MODE)
