"""검토4 p2b: 새로 생긴 반쪽 두 칸 식물 자리 몇 곳의 열(전/후)을 찍어 본다. 읽기만. python -I -X utf8 p2b_반쪽.py 빈1|빈2"""
import os, sys, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
io = rd.io
R = sys.argv[1]
d = json.load(open(rd.HERE/f'p2_{R}_결과.json', encoding='utf8'))
pts = d['목록'].get('반쪽식물_새로', [])
kinds = collections.Counter(); hgt = collections.Counter(); out = []
for i, (x, y, z, n) in enumerate(pts):
    rows = {}
    for st in ('before', 'after'):
        V, (RX, RZ) = rd.read_box(x, z, x, z, st)
        col = V[:, z-RZ, x-RX]
        rows[st] = [(yy, io.REG.keys[col[yy+64]].replace('minecraft:', '')) for yy in range(y-3, y+3)]
    a = dict(rows['after']); b = dict(rows['before'])
    kinds[a[y].split('[')[0]+('/위' if 'half=upper' in a[y] else '/아래')] += 1
    # 아래 칸이 무엇인가
    hgt[(a[y-1].split('[')[0])] += 1
    if i < 6: out.append(dict(자리=[x, y, z], 전=rows['before'], 후=rows['after']))
print(json.dumps(dict(종류=dict(kinds), 밑칸=dict(hgt), 예=out), ensure_ascii=False, indent=0)[:5000])
