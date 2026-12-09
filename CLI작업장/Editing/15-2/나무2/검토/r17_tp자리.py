"""독립 검토 17: 보고서 /tp 자리 판독 — 대상 둘레(반지름 3–8)에서 발밑이 단단하고 머리 위 2칸이 빈 곳, 바이옴. 세계 쓰기 0."""
import os, json, importlib.util
import numpy as np
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
d_ = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz'); bn = [str(s).split(':')[-1] for s in d_['bnames']]; gb = d_['gbio']
T = {'C구멍 t078': (2120, 896), 'C구멍 t078 b': (2195, 946), 'C뜬원목 t029': (2557, 1883), 'C뜬눈1': (3033, 1294), 'C뜬눈2': (3327, 1113),
     'C선줄기무리': (2555, 905), 'B고목뿌리맞닿음 t037': (947, 2777), 'B상자모서리 두그루터기집': (1105, 2936), 'B같은설계 t291 쌍': None, 'A빼기 덮임최대': (464, 3200),
     'B조명나무 어두운곳': (1022, 2791)}
r2 = json.load(open(os.path.join(OUT, 'r2_결과.json'), encoding='utf8'))
import itertools
best = None
pts = [d for d in r2['info'] if d['t'] == 't291']
for a, b in itertools.combinations(pts, 2):
    dd = ((a['x'] - b['x']) ** 2 + (a['z'] - b['z']) ** 2) ** .5
    if best is None or dd < best[0]: best = (dd, a, b)
T['B같은설계 t291 쌍'] = ((best[1]['x'] + best[2]['x']) // 2, (best[1]['z'] + best[2]['z']) // 2)
out = {}
for k, (x, z) in T.items():
    V, (OX, OZ) = L.read_box(x - 10, z - 10, x + 10, z + 10); K = S.luts(); N = io.REG.names
    G = K['G'][V] | K['LOG'][V]
    found = None
    for r in range(0, 11):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if max(abs(dx), abs(dz)) != r: continue
                X, Z = x + dx - OX, z + dz - OZ
                if not (0 <= X < V.shape[2] and 0 <= Z < V.shape[1]): continue
                col = V[:, Z, X]
                # 하늘에서 내려와 처음 닿는 단단한 땅(잎 위 제외) — 고목 아래는 땅을 찾음
                for y in range(V.shape[0] - 3, 0, -1):
                    if K['G'][col[y]] and not K['WAT'][col[y]] and K['A'][col[y + 1]] | K['SOFT'][col[y + 1]] and K['A'][col[y + 2]] | K['SOFT'][col[y + 2]]:
                        found = (x + dx, int(y - 64 + 1), z + dz, N[col[y]], bn[gb[(z + dz) // 4, (x + dx) // 4]]); break
                if found: break
            if found: break
        if found: break
    out[k] = found
    print(k, found, flush=True)
out['t291쌍'] = (round(best[0], 1), (best[1]['x'], best[1]['z']), (best[2]['x'], best[2]['z']))
json.dump(out, open(os.path.join(OUT, 'r17_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
