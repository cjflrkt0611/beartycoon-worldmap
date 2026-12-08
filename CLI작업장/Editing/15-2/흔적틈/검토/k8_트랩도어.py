"""세계 팔레트에 트랩도어·울타리 상태 문자열이 어떤 속성 묶음으로 있는지(읽기만). python -I -X utf8 k8_트랩도어.py"""
from pathlib import Path
import numpy as np
R = np.load(Path(__file__).parent / 'k1_판독.npz')
ks = [str(k) for k in R['keys']]
for w in ('trapdoor', '_fence[', 'lantern'):
    m = [k for k in ks if w in k]
    print(w, len(m), m[:3])
