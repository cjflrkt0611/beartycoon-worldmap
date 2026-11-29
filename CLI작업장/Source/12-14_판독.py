# -*- coding: utf-8 -*-
"""12-14 M4 시안 준비: 정본(_20261128_2014) 전체 열 판독(읽기만) + 설치 기록 상자 뽑기"""
import sys, os, gzip, json, struct
W_ = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261128_2014'
os.environ['C12_REGION'] = W_+r'\dimensions\minecraft\overworld\region'
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\12-2')
from c12 import *
import b31_io as io
if __name__ == '__main__':
    d = read_box('전체_20261128_2014', 0, 0, 6000, 6000, procs=10)
    print('판독', d['ground'].shape, d['top'].max())
    raw = open(W_+r'\data\bt_place\command_storage.dat', 'rb').read()
    try: raw = gzip.decompress(raw)
    except Exception as e: print('gzip 아님', e)
    name, root = io.parse(raw)
    def show(v, t, dep, key=''):
        if dep > 5: return
        if t == 10:
            for k, (tt, vv) in list(v.items())[:14]:
                print('  '*dep+k, 'tag', tt, (vv if tt == 8 else (len(vv[1]) if tt == 9 else (struct.unpack('>'+{1: 'b', 2: 'h', 3: 'i', 4: 'q', 5: 'f', 6: 'd'}[tt], vv)[0] if tt in (1, 2, 3, 4, 5, 6) else ''))))
                show(vv, tt, dep+1, k)
        elif t == 9:
            et, items = v
            if items and et == 10: show(items[0], 10, dep+1)
    show(root, 10, 0)
