"""16-0 섬나무 공통(읽기만). 섬2의 c0(상자·판독 꼴)를 쓰되 판독 파일은 이 폴더에 새로 둔다(섬2 길·등이 정본에 들어간 뒤 상태)."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
S2 = HERE.parent/'섬2'
sys.path.insert(0, str(S2))
import c0 as C          # ISL, YLO, YHI, game_on, parse_state, placed, io, L
io, L = C.io, C.L
PV = C.PV
spec = importlib.util.spec_from_file_location('s3', C.WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
ISLS = ('아칼라', '멜레멜레', '포니')
def load(nm):
    """지금 정본 판독(r1) → V[y-YLO, z-Z0, x-X0], X0, Z0, BIO, bnames"""
    d = np.load(HERE/f'vol_{nm}.npz', allow_pickle=False)
    m = np.array([C.parse_state(str(k)) for k in d['keys']], np.int32)
    return m[d['V']], int(d['origin'][0]), int(d['origin'][1]), d['BIO'], [str(s) for s in d['bnames']]
def loadVn(nm):
    keys = json.load(open(HERE/f'Vn_{nm}_keys.json', encoding='utf8')); m = np.array([C.parse_state(k) for k in keys], np.int32); return m[np.load(HERE/f'Vn_{nm}.npy')]
def saveVn(nm, V):
    np.save(HERE/f'Vn_{nm}.npy', V.astype(np.uint16)); json.dump(io.REG.keys, open(HERE/f'Vn_{nm}_keys.json', 'w', encoding='utf8'))
