"""05-0B1b 조사2(읽기만): r.3.7 남긴띠 밖 windswept 칸이 B1 설계에서 무엇이었는지(잠금·설계 바이옴)"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
S, names, bn = load_read('05-0B1b_전')
E = np.load(ED/'05-0B1_경계.npz'); w = E['창']; Z = np.load(ED/'05-0B1_설계.npz'); J = json.loads((ED/'05-0B1_설계.json').read_text(encoding='utf8'))
BNL = J['BIONAMES']
X0, Z0, X1, Z1 = 1536, 3584, 2048, 4096
sl = (slice(Z0, Z1), slice(X0, X1)); bsl = (slice(Z0-w[1], Z1-w[1]), slice(X0-w[0], X1-w[0]))
bnA = np.array(bn, dtype=object)
ws = bnA[S['bio'][sl]] == 'windswept_hills'
left = E['남긴띠'][bsl]; zm = E['ZM'][bsl]
out = ws & ~left
o = dict(남긴띠밖_windswept=int(out.sum()), 그중_B1ZM=int((out & zm).sum()))
FIN = Z['FIN']; CUR = Z['CUR']; BIO = Z['BIO']
fc = FIN[(Z0-w[1])//4:(Z1-w[1])//4, (X0-w[0])//4:(X1-w[0])//4]; cc = CUR[(Z0-w[1])//4:(Z1-w[1])//4, (X0-w[0])//4:(X1-w[0])//4]
bc = BIO[(Z0-w[1])//4:(Z1-w[1])//4, (X0-w[0])//4:(X1-w[0])//4]
oc = out.reshape(128, 4, 128, 4).any((1, 3))
v, c = np.unique(np.array(BNL, dtype=object)[fc[oc]], return_counts=True); o['B1_FIN'] = dict(zip(v.tolist(), c.tolist()))
v, c = np.unique(np.array(BNL, dtype=object)[cc[oc]], return_counts=True); o['B1_CUR'] = dict(zip(v.tolist(), c.tolist()))
o['B1_BIO바꿈칸'] = int((bc[oc] >= 0).sum())
lab, n = ndi.label(out)
zz, xx = np.mgrid[Z0:Z1, X0:X1]
o['덩어리'] = [dict(칸=int((lab == j).sum()), x=[int(xx[lab == j].min()), int(xx[lab == j].max())], z=[int(zz[lab == j].min()), int(zz[lab == j].max())],
               남긴띠까지거리=float(ndi.distance_transform_edt(~left)[lab == j].min())) for j in range(1, n+1) if (lab == j).sum() > 20]
print(json.dumps(o, ensure_ascii=False, indent=1))
