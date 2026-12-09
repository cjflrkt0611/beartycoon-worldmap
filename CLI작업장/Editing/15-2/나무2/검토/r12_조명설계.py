"""독립 검토 12: 조명 나무 도감(t289–t298) 설계별 크기·발광석 수·유리 색, 고목 둘레에 쓴 그루 수. 세계 쓰기 0."""
import os, json, collections, importlib.util
import numpy as np
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io = S.io
S.load_lib()
r2 = json.load(open(os.path.join(OUT, 'r2_결과.json'), encoding='utf8'))
use = collections.Counter(d['t'] for d in r2['info'])
rot = collections.defaultdict(collections.Counter)
for d in r2['info']: pass
out = []
for t in S.LIT:
    if t not in S.LIB: out.append(dict(t=t, 없음=True)); continue
    d = S.LIB[t]; N = [io.REG.names[int(b)] for b in d['b']]
    out.append(dict(t=t, 키=d['h'], 폭=d['w'], 등급=d['cls'], 발광석=sum(n == 'glowstone' for n in N), 유리=dict(collections.Counter(n for n in N if 'glass' in n).most_common(3)),
                    잎=dict(collections.Counter(n for n in N if n.endswith('_leaves'))), 고목둘레그루=use[t], 모양=S.CSVR[t]['모양']))
print(json.dumps(out, ensure_ascii=False, indent=0))
json.dump(out, open(os.path.join(OUT, 'r12_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
