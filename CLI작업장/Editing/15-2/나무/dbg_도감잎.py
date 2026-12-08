"""도감 나무마다 줄기(원목) 없이 떨어진 잎 칸 세기. 원목만 줄기로 볼 때 / 원목 아닌 다른 블록(울타리 등)도 이음으로 볼 때.
python -I -X utf8 dbg_도감잎.py"""
import json, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
s3.load_lib(); K = s3.luts()
out = {}
for t, d in s3.LIB.items():
    x, y, z, b = d['x']-d['x'].min(), d['y'], d['z']-d['z'].min(), d['b']
    V = np.zeros((y.max()+1, z.max()+1, x.max()+1), np.int64); V[:] = s3.io.AIR; V[y, z, x] = b
    K = s3.luts()
    LF = K['LF'][V]; LG = K['LOG'][V]; OT = ~K['A'][V] & ~LF
    lab, n = nd.label(LF | LG, structure=np.ones((3, 3, 3)))
    hl = np.zeros(n+1, bool); hl[np.unique(lab[LG])] = True
    o1 = int((LF & ~hl[lab]).sum())
    lab2, n2 = nd.label(LF | OT, structure=np.ones((3, 3, 3)))
    h2 = np.zeros(n2+1, bool); h2[np.unique(lab2[OT])] = True
    o2 = int((LF & ~h2[lab2]).sum())
    if o1: out[t] = (o1, o2, int(LF.sum()))
print(len(out), '그루에 원목 없는 잎(원목만/다른 블록 포함/잎 전체)')
print(sorted(out.items(), key=lambda kv: -kv[1][0])[:40])
json.dump(out, open(HERE/'도감_떨어진잎.json', 'w', encoding='utf-8'), ensure_ascii=False)
