"""판독 도우미: from q7 import S  → S(x,y,z) 상태 문자열(minecraft: 뺌)"""
import json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
_d = np.load(HERE / '판독.npz'); V = _d['V']; X0, Z0 = int(_d['X0']), int(_d['Z0'])
K = [k.replace('minecraft:', '') for k in json.load(open(HERE / 'names.json', encoding='utf8'))]
def S(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def nm(s): return s.split('[')[0]
