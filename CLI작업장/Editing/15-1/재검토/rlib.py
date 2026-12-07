"""15-1 재검토 공용(읽기만). 리전별 출처(백업/정본)를 골라 상자를 읽는다."""
import os, sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
import b94_lib as L
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
ED = WS/'Editing/15-1'; BK = WS/'백업/15-1'; QA = WS/'QA/15-1'
AR = L.AR
# 쓰기 순서(쓰기 기록 시각 순)
ORDER = [('가운데들보정', ['고침_가운데들.json']), ('D1보정', ['고침_D1.json']), ('뼈보정', ['고침_뼈.json']),
         ('길보정', ['고침_길.json']), ('흑암', ['고침_흑암.json']), ('R4이음', ['고침_R4이음.json']), ('건물보정', ['고침_건물.json'])]

def regions_of(item):
    return json.load(open(QA/f'{item}_write.json', encoding='utf8'))['리전']

def cells_of(item):
    fs = dict(ORDER)[item]; out = []
    for f in fs:
        d = json.load(open(ED/f, encoding='utf8'))
        out += d['칸'] if isinstance(d, dict) else d
    return out

def first_backup(reg):
    """오늘 밤 5항목 중 이 리전을 처음 쓴 항목의 백업 폴더(=전 상태). 없으면 None"""
    for it, _ in ORDER:
        if reg in regions_of(it): return BK/f'{it}_전/region'
    return None

_raw = {}
def raw(path):
    p = str(path)
    if p not in _raw:
        _raw[p] = open(p, 'rb').read() if os.path.exists(p) else None
        if len(_raw) > 12: _raw.pop(next(iter(_raw)))
    return _raw[p]

def read_box(x0, z0, x1, z1, which='after'):
    """which='after' 정본, 'before' 각 리전의 첫 백업(없으면 정본)"""
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32)
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            reg = f'r.{X//512}.{Z//512}.mca'
            base = AR
            if which == 'before':
                b = first_backup(reg)
                if b is not None: base = b
            r = raw(Path(base)/reg)
            if r is None: continue
            p = io.payload(r, (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0)
