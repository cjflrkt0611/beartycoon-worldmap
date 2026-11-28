r"""12-12 비교: 스냅(리전 4개)끼리 칸 단위 비교. python -I -X utf8 dt_cmp.py
 - 옛 판 Sx ↔ 새 판 Sx (S0, S1..S5, U): 두 판 결과가 같은지
 - 각 판 U ↔ S0: 되돌리기 뒤 설치 전과 같은지
 - 각 판 S(k) ↔ S(k-1): 그 사례가 실제로 바꾼 칸 수(0이면 설치가 안 된 것)
 - 설치 기록(log) 항목 비교(자리·상자·둘레 범위·옵션; 시각 t는 뺌)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
from lib12 import logof
from collections import Counter
SN = HERE / 'snap'
def chunks(d, r):
    raw = (d / f'{r}.mca').read_bytes(); return raw
def diff(da, db):
    """다른 칸 수, 예시, 블록 엔티티 차이 수"""
    tot = 0; ex = []; be = 0; cnt = Counter()
    for r in REGS:
        a = (da / f'{r}.mca').read_bytes(); b = (db / f'{r}.mca').read_bytes()
        if a == b: continue
        rx, rz = map(int, r.split('.')[1:3])
        for i in range(1024):
            pa, pb = io.payload(a, i), io.payload(b, i)
            if pa == pb: continue
            if pa is None or pb is None: tot += 1; ex.append((r, i, '한쪽에만 있는 청크')); continue
            _, ra = io.parse(pa); _, rb = io.parse(pb)
            if 'sections' not in ra or 'sections' not in rb: continue
            va, vb = io.chunk_volume(ra), io.chunk_volume(rb); d = va != vb
            def bes(q): return {(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')): io.serialize('', e) for e in q.get('block_entities', (9, (10, [])))[1][1]}
            ea, eb = bes(ra), bes(rb); be += sum(1 for k in set(ea) | set(eb) if ea.get(k) != eb.get(k))
            if d.any():
                yy, zz, xx = np.nonzero(d); tot += len(yy); cx, cz = rx * 32 + i % 32, rz * 32 + i // 32
                for j in range(len(yy)): cnt[(io.REG.keys[va[yy[j], zz[j], xx[j]]].replace('minecraft:', '')[:40], io.REG.keys[vb[yy[j], zz[j], xx[j]]].replace('minecraft:', '')[:40])] += 1
                if len(ex) < 12: ex += [(int(xx[j] + cx * 16), int(yy[j] - 64), int(zz[j] + cz * 16), io.REG.keys[va[yy[j], zz[j], xx[j]]][10:50], io.REG.keys[vb[yy[j], zz[j], xx[j]]][10:50]) for j in range(min(4, len(yy)))]
    return tot, ex, be, cnt.most_common(8)
tags = ['S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'U']; rep = {}
print('== 옛 판 ↔ 새 판')
for t in tags:
    a, b = SN / f'old_{t}', SN / f'new_{t}'
    if not (a.exists() and b.exists()): print(t, '미실행(스냅 없음)'); rep[f'옛↔새 {t}'] = '미실행'; continue
    n, ex, be, top = diff(a, b); rep[f'옛↔새 {t}'] = dict(다른칸=n, 블록엔티티차이=be, 예=ex, 종류=top); print(t, '다른 칸', n, '블록 엔티티 차이', be, ex[:4], top[:4])
for name in ('old', 'new'):
    print('==', name)
    for k in range(1, 6):
        a, b = SN / f'{name}_S{k - 1}', SN / f'{name}_S{k}'
        if a.exists() and b.exists():
            n, ex, be, top = diff(a, b); rep[f'{name} S{k - 1}→S{k}'] = dict(바뀐칸=n, 블록엔티티=be, 종류=top[:5]); print(f'S{k - 1}→S{k} 바뀐 칸', n, '블록 엔티티', be, top[:3])
    a, b = SN / f'{name}_S0', SN / f'{name}_U'
    if a.exists() and b.exists():
        n, ex, be, top = diff(a, b); rep[f'{name} 되돌린 뒤 ↔ 설치 전'] = dict(다른칸=n, 블록엔티티차이=be, 예=ex, 종류=top); print('되돌린 뒤 ↔ 설치 전: 다른 칸', n, '블록 엔티티 차이', be, ex[:6], top[:5])
print('== 설치 기록')
def clean(e): return {k: v for k, v in e.items() if k not in ('t',)}
for t in tags[1:]:
    fa, fb = SN / f'old_{t}' / 'command_storage.dat', SN / f'new_{t}' / 'command_storage.dat'
    if not (fa.exists() and fb.exists()): continue
    la, lb = logof(fa), logof(fb); same = [clean(x) for x in la] == [clean(x) for x in lb]
    rep[f'기록 {t}'] = dict(옛=len(la), 새=len(lb), 같음=same); print(t, '기록 수', len(la), len(lb), '내용 같음(시각 빼고)' if same else '다름')
    if not same:
        for x, y in zip(la, lb):
            if clean(x) != clean(y): print('   옛', {k: v for k, v in x.items() if clean(y).get(k) != v}, '\n   새', {k: v for k, v in y.items() if clean(x).get(k) != v})
    elif t != 'U': e = lb[-1]; print('    ', {k: e.get(k) for k in ('n', 'label', 'x', 'y', 'z', 'r', 'm', 'gm', 'ym', 'gd', 'v', 'slot')}, 'box', e['box'])
json.dump(rep, open(HERE / 'dt_비교.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
