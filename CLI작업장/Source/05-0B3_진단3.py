"""05-0B3 진단 3(읽기만): 05-0B1b 칸 북쪽 끝 곧은 경계 주변 칸 출력. 표기: 바이옴 앞 3글자 + A(허용)/b(B1b칸)/.(그 밖) + *(바꿀 수 있는 칸)"""
import numpy as np, json
from pathlib import Path
ED = Path(__file__).resolve().parents[1]/'Editing'
Z = np.load(ED/'05-0B3_설계.npz'); J = json.loads((ED/'05-0B3_설계.json').read_text(encoding='utf8')); B = J['BIONAMES']
x0, z0 = J['창']['x0'], J['창']['z0']
f = Z['FIN']; al = Z['ALLOW'].reshape(f.shape[0], 4, f.shape[1], 4).all((1, 3)); b1 = Z['B1BZM'][2::4, 2::4]; chb = Z['CHB']
for z in range(3568, 3616, 4):
    i = (z-z0)//4
    print(z, ' '.join(B[f[i, j]][:3]+('A' if al[i, j] else ('b' if b1[i, j] else '.'))+('*' if chb[i, j] else ' ') for j in range((2076-x0)//4, (2168-x0)//4, 2)))
