"""목록 밖 변경: 항목 k 백업 → (같은 리전을 다음에 쓴 항목의 백업 | 정본) 차이 = 항목 k 목록인지. 그리고 첫 백업→정본 = 합친 목록."""
import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *

def norm(k): return k if k.startswith('minecraft:') else 'minecraft:'+k

def region_diff(pa, pb, reg):
    ra, rb = raw(pa), raw(pb); rx, rz = map(int, reg.split('.')[1:3]); out = []
    for i in range(1024):
        a = io.payload(ra, i); b = io.payload(rb, i)
        if a == b: continue
        va = io.chunk_volume(io.parse(a)[1]) if a else None; vb = io.chunk_volume(io.parse(b)[1]) if b else None
        if va is None or vb is None: out.append(('청크없음', i)); continue
        d = np.nonzero(va != vb)
        cz, cx = divmod(i, 32)
        for y, z, x in zip(*d):
            out.append((rx*512+cx*16+int(x), int(y)-64, rz*512+cz*16+int(z), io.REG.keys[va[y, z, x]], io.REG.keys[vb[y, z, x]]))
    return out

res = {}; items = [it for it, _ in ORDER]
for k, it in enumerate(items):
    cells = cells_of(it); cs = {(c['x'], c['y'], c['z']): c for c in cells}
    r_it = {}
    for reg in regions_of(it):
        nxt = None
        for it2 in items[k+1:]:
            if reg in regions_of(it2): nxt = BK/f'{it2}_전/region'; tag = it2; break
        if nxt is None: nxt = AR; tag = '정본'
        D = region_diff(BK/f'{it}_전/region'/reg, Path(nxt)/reg, reg)
        rx, rz = map(int, reg.split('.')[1:3])
        inreg = {p for p in cs if p[0]//512 == rx and p[2]//512 == rz}
        dset = {(d[0], d[1], d[2]) for d in D if d[0] != '청크없음'}
        outside = [d for d in D if d[0] == '청크없음' or (d[0], d[1], d[2]) not in inreg]
        missing = sorted(inreg-dset)
        badval = [(p, cs[p]['후'], d[4]) for d in D if d[0] != '청크없음' for p in [(d[0], d[1], d[2])] if p in cs and norm(cs[p]['후']) != d[4]]
        badpre = [(p, cs[p]['전'], d[3]) for d in D if d[0] != '청크없음' for p in [(d[0], d[1], d[2])] if p in cs and norm(cs[p]['전']) != d[3]]
        r_it[reg] = dict(비교대상=tag, 다른칸=len(dset), 목록칸=len(inreg), 목록밖=len(outside), 목록밖_보기=[list(map(str, o)) for o in outside[:10]],
                         안바뀐목록칸=len(missing), 안바뀐_보기=missing[:10], 후값불일치=len(badval), 후값_보기=[list(map(str, b)) for b in badval[:5]],
                         전값불일치=len(badpre), 전값_보기=[list(map(str, b)) for b in badpre[:5]])
        print(it, reg, tag, r_it[reg]['다른칸'], r_it[reg]['목록칸'], '목록밖', len(outside), '안바뀜', len(missing), '후불일치', len(badval), '전불일치', len(badpre), flush=True)
    res[it] = r_it
json.dump(res, open(ED/'재검토/a_목록밖.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
