"""1단계: 태그마다 (그 태그 백업) ↔ (다음 태그 백업 또는 정본) 블록 차이를 청크 단위로 모두 뽑는다. 블록 엔티티 차이도.
결과: d1_<tag>.npz (x,y,z,b,a 번호) + d1_keys.json(번호표) + d1_요약.json"""
import json, collections, sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *

def be_set(root, cx, cz):
    out = set()
    if 'block_entities' in root:
        for e in root['block_entities'][1][1]:
            try: out.add((io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'), e['id'][1]))
            except Exception: pass
    return out

def after_of(t, fn):
    i = ORDER.index(t)
    for u in ORDER[i+1:]:
        f = bkdir(u)/fn
        if f.exists(): return f, u
    return L.AR/fn, '정본'

summary = {}
for t in ORDER:
    regs = sorted(p.name for p in bkdir(t).glob('*.mca'))
    rec = json.load(open(WS/'QA/16-0'/f'{t}_write.json', encoding='utf8'))
    X = []; BE = []; per_reg = {}
    for fn in regs:
        fb = bkdir(t)/fn; fa, src = after_of(t, fn)
        rb = fb.read_bytes(); ra = fa.read_bytes(); n0 = len(X); nch = 0
        rx, rz = map(int, fn.split('.')[1:3])
        for i in range(1024):
            pb = io.payload(rb, i); pa = io.payload(ra, i)
            if pb == pa: continue
            if pb is None or pa is None:
                BE.append(('청크 있음/없음 다름', fn, i)); continue
            nch += 1
            Rb = io.parse(pb)[1]; Ra = io.parse(pa)[1]
            vb = io.chunk_volume(Rb); va = io.chunk_volume(Ra)
            cz, cx = divmod(i, 32); X0 = rx*512+cx*16; Z0 = rz*512+cz*16
            yy, zz, xx = np.nonzero(vb != va)
            for y_, z_, x_ in zip(yy.tolist(), zz.tolist(), xx.tolist()):
                X.append((X0+x_, y_-64, Z0+z_, int(vb[y_, z_, x_]), int(va[y_, z_, x_])))
            sb = be_set(Rb, X0, Z0); sa = be_set(Ra, X0, Z0)
            for e in sb - sa: BE.append(('없어짐', fn) + e)
            for e in sa - sb: BE.append(('생김', fn) + e)
        per_reg[fn] = dict(다음=src, 바뀐청크=nch, 바뀐칸=len(X)-n0)
    A = np.array(X, np.int64).reshape(-1, 5)
    np.savez_compressed(HERE/f'd1_{t}.npz', x=A[:, 0], y=A[:, 1], z=A[:, 2], b=A[:, 3], a=A[:, 4])
    rr = sorted(rec.get('리전', []))
    summary[t] = dict(바뀐칸=len(X), 리전_백업=regs, 리전_기록=rr, 백업과기록리전같음=(regs == rr), 리전별=per_reg, 블록엔티티차이=BE[:50], 블록엔티티차이수=len(BE))
    print(t, '바뀐칸', len(X), '백업리전', len(regs), '기록리전같음', regs == rr, 'BE차이', len(BE), flush=True)
json.dump(io.REG.keys, open(HERE/'d1_keys.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(summary, open(HERE/'d1_요약.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

# 정본에서 최근(백업 중 가장 이른 시각 이후) 바뀐 리전 vs 기록 리전 합
import os, time
allrec = set()
for t in ORDER: allrec |= set(json.load(open(WS/'QA/16-0'/f'{t}_write.json', encoding='utf8')).get('리전', []))
t0 = min(os.path.getmtime(WS/'QA/16-0'/f'{t}_write.json') for t in ORDER) - 600
recent = sorted(p.name for p in L.AR.glob('*.mca') if p.stat().st_mtime >= t0)
print('첫 쓰기 기록 1시간 전 이후 바뀐 정본 리전', len(recent), '기록 리전 합', len(allrec))
print(' 기록 밖인데 최근 바뀜:', sorted(set(recent) - allrec))
print(' 기록 안인데 최근 안 바뀜:', sorted(allrec - set(recent)))
print(' 기준 시각', time.strftime('%m-%d %H:%M', time.localtime(t0)))
