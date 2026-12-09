"""황혼 목록을 얹은 뒤 12/08 심은 나무 설계 칸이 공기가 되는지(구멍) 재기(읽기만)."""
import os, json, importlib.util, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3', os.path.join(TD, 's3_배정.py')); S3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(S3)
io = S3.io; S3.load_lib()
plan = {(c['x'], c['y'], c['z']): c['후'] for c in json.load(open(os.path.join(H, 'plan_황혼가문비.json'), encoding='utf8'))['칸']}
hole = collections.Counter(); ex = []
for p in json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8'))['황혼']:
    d = S3.LIB.get(p['t']); vx, vz, vb = S3.variant(p['t'], p['rot'] // 90)
    for a, b, c, bb in zip(vx + p['x'], d['y'] + p['y'], vz + p['z'], vb):
        k = (int(a), int(b), int(c))
        if k in plan and plan[k] == 'minecraft:air' and 'leaves' in io.REG.keys[int(bb)] or (k in plan and plan[k] == 'minecraft:air' and ('_log' in io.REG.keys[int(bb)] or '_wood' in io.REG.keys[int(bb)])):
            hole[p['t']] += 1
            if len(ex) < 8: ex.append((k, p['t']))
print('심은 나무 설계 칸이 공기로 되는 칸', sum(hole.values()), dict(hole.most_common(10)), ex)
