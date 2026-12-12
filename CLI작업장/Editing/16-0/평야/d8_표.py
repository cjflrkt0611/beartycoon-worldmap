# -*- coding: utf-8 -*-
"""리전별 칸·예상 쓰기 시간·백업 크기, 그리고 이미 쓴 합친 안 칸 목록의 뜬 잎 검사(세계 읽기 없음)"""
import json, re, os, glob
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
H = Path(__file__).resolve().parent; WS = H.parents[2]; T = []
for t in ('평야_합친', '늪숲', '늪물길', '쌍둥이다듬기', '길지우기_가운데들', '바람고원들'):
    j = WS/f'QA/16-0/16-0_{t}_write.json'; b = WS/f'백업/16-0/16-0_{t}_전/region'; q = json.load(open(j, encoding='utf8')); T.append((t, os.path.getmtime(j)-os.stat(b).st_ctime, q['칸'], q['청크']))
A = np.array([[c, n/1e5] for _, _, n, c in T]); s = np.array([r[1] for r in T]); k = np.linalg.lstsq(A, s, rcond=None)[0]; print(T, '청크당', k[0], '10만 칸당', k[1], '맞춤 오차', (A@k-s).round(2))
CAL = 222089/214363
for b in ('1c', '4'):
    q = json.load(open(H/f'칸가상_{b}_수치.json', encoding='utf8')); sm = [0, 0, 0, 0]
    for r, v in q['리전'].items():
        fs = [f for f in glob.glob(str(WS/f'백업/**/region/{r}'), recursive=True)]; f = max(fs, key=lambda f: os.path.getmtime(f)) if fs else None; mb = os.path.getsize(f)/1048576 if f else float('nan'); n = v['칸']*CAL; t = max(k[0]*v['청크']+k[1]*n/1e5, 0)
        print(b, r, '칸', v['칸'], '보정', round(n), '청크', v['청크'], f'{t:.1f}초 {mb:.1f}MB', f[len(str(WS)):] if f else '백업 없음'); sm = [sm[0]+v['칸'], sm[1]+v['청크'], sm[2]+t, sm[3]+mb]
    print(b, '합', sm[0], round(sm[0]*CAL), sm[1], f'{sm[2]:.1f}초 {sm[3]:.1f}MB')
txt = (H/'평야시안_합친_칸.json').read_text(encoding='utf8'); P = np.array([(int(a), int(b), int(c), 1 if re.search('_(log|wood)$', n) else 2 if n.endswith('_leaves') else 3 if n.endswith(('_fence', 'vine', 'bee_nest', 'roots')) else 0) for a, b, c, n in re.findall(r'\{"x": (\d+), "y": (-?\d+), "z": (\d+), "전": "[^"]*", "후": "minecraft:([a-z_]+)', txt)])
t = P[P[:, 3] > 0]; o = t[:, :3].min(0); V = np.zeros(t[:, :3].max(0)-o+3, np.int8); i = t[:, :3]-o+1; V[i[:, 0], i[:, 1], i[:, 2]] = t[:, 3]; S = np.load(H/'시안_합친.npz'); B0 = S['origin']
g = S['H'][t[:, 2]-B0[1], t[:, 0]-B0[0]]; low = t[:, 1] == g+1
for nm, st in (('26방향', np.ones((3, 3, 3))), ('면 이웃', None)):
    lb, n = nd.label(V > 0, structure=st); l = lb[i[:, 0], i[:, 1], i[:, 2]]; gr = np.zeros(n+1, bool); gr[np.unique(l[low])] = True; print('이미 쓴 합친 안', nm, '나무·덤불 칸', len(t), '덩어리', n, '땅에 안 닿는 덩어리', int((~gr[1:]).sum()), '칸', int((~gr[l]).sum()))
