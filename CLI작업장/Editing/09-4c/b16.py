"""09-4c B16 근거: 1배 꽉 찬 칸이 2배에서 몇 칸으로 남았나(8=통째 키움, 4=판 두께 1칸 유지, 1~7 그 밖=모서리 깎기·섞기),
반블록·계단 수 1배→2배, 재료 섞기(extra.py 결과). 읽기만. 실행: python -I -X utf8 b16.py"""
import sys, json, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.argv = [sys.argv[0], 'none']
import check_schem as C
K2 = C.K2
ex = json.load(open(C.QA/'덧검사.json', encoding='utf8'))
out = {}
for stem in C.STEMS:
    _, O1, _ = C.loadp(C.BK/f'{stem}.schem'); _, O2, _ = C.loadp(C.SCH/f'{stem}.schem')
    N1 = np.vectorize(lambda k: K2.short(K2.parse_key(k)[0]), otypes=[object])(O1)
    N2 = np.vectorize(lambda k: K2.short(K2.parse_key(k)[0]), otypes=[object])(O2)
    full1 = np.vectorize(lambda s: not (s in C.AIRS or K2.THIN(s) or K2.SINGLE(s) or s.endswith(('_slab', '_stairs', '_carpet')) or s in ('vine', 'ladder', 'water')))(N1)
    na2 = ~np.isin(N2, C.AIRS)
    H, L, W = N1.shape
    occ = na2.reshape(H, 2, L, 2, W, 2).sum((1, 3, 5))[full1]
    c = collections.Counter(occ.tolist())
    sl = lambda N: int(np.vectorize(lambda s: s.endswith('_slab'))(N).sum()); stt = lambda N: int(np.vectorize(lambda s: s.endswith('_stairs'))(N).sum())
    out[stem] = dict(일배꽉찬칸=int(full1.sum()), 통째8칸=c.get(8, 0), 판4칸=c.get(4, 0), 그밖=sum(v for k, v in c.items() if k not in (8, 4)),
                     판비율=round(c.get(4, 0) / max(1, full1.sum()), 3), 반블록=(sl(N1), sl(N2)), 계단=(stt(N1), stt(N2)), 재료섞기_같은2x2x2비율=ex[stem]['재료섞기']['비율'])
    print(stem, out[stem])
json.dump(out, open(C.QA/'B16_근거.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
