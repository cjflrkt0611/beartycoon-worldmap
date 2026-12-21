"""22-1 독립검토 1: 백업 vs 정본 다섯 리전 칸 비교(읽기만)."""
import sys, json, os, time
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
BK = WS/'백업/15-1/22-1_화산재_전/region'
t=time.time()
diff = {}; bediff=0; chg_chunks=0
for rn in ('r.1.1','r.1.2','r.1.3','r.2.2','r.2.3'):
    rx, rz = map(int, rn.split('.')[1:])
    a = (BK/f'{rn}.mca').read_bytes(); b = (L.AR/f'{rn}.mca').read_bytes()
    for i in range(1024):
        pa, pb = io.payload(a, i), io.payload(b, i)
        if pa == pb: continue
        chg_chunks += 1
        if pa is None or pb is None: print('청크 있음/없음 다름', rn, i); continue
        ra, rb = io.parse(pa)[1], io.parse(pb)[1]
        va, vb = io.chunk_volume(ra), io.chunk_volume(rb)
        cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
        for y, z, x in zip(*np.nonzero(va != vb)):
            diff[(X+int(x), int(y)-64, Z+int(z))] = (io.REG.keys[va[y,z,x]], io.REG.keys[vb[y,z,x]])
print('바뀐 청크', chg_chunks, '바뀐 칸', len(diff), '초', round(time.time()-t,1))
out = {}
for nm in ('재바꿈.json','재바꿈_씀.json'):
    lst = json.load(open(WS/'QA/22-1'/nm, encoding='utf8'))
    want = {(e['x'],e['y'],e['z']): (e['전'], e['후']) for e in lst}
    miss = [p for p in want if p not in diff]
    extra = [p for p in diff if p not in want]
    badv = [p for p in want if p in diff and (diff[p][0] != want[p][0] or diff[p][1].split('[')[0] != want[p][1].split('[')[0])]
    print(nm, '목록', len(want), '목록인데 안 바뀜', len(miss), '목록 밖 변경', len(extra), '전후 다름', len(badv), miss[:5], extra[:5], badv[:5])
    out[nm] = dict(목록=len(want), 안바뀜=miss, 목록밖=extra, 전후다름=badv)
a = {(e['x'],e['y'],e['z']):(e['전'],e['후']) for e in json.load(open(WS/'QA/22-1/재바꿈.json', encoding='utf8'))}
b = {(e['x'],e['y'],e['z']):(e['전'],e['후']) for e in json.load(open(WS/'QA/22-1/재바꿈_씀.json', encoding='utf8'))}
print('두 목록 자리 같음', set(a)==set(b), '값 다른 자리', sum(1 for p in a if p in b and a[p]!=b[p]))
ex=[(p,a[p],b[p]) for p in a if p in b and a[p]!=b[p]][:3]; print(ex)
import pickle; pickle.dump(diff, open(Path(__file__).parent/'diff.pkl','wb'))
json.dump({k:[list(x) for x in v] if isinstance(v,list) else v for k,v in out.items()}, open(Path(__file__).parent/'d1_결과.json','w',encoding='utf8'), ensure_ascii=False, default=str)
