"""새 세계 overworld: BE·개체 안 문자열 속 좌표(3수), 정수3 배열, 빠진 BE·개체의 높이 범위."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import Counter
from multiprocessing import Pool
NUM3 = re.compile(r'(?<![\w.~^])(-?\d+)[ ,]+(-?\d+)[ ,]+(-?\d+)(?![\w.])')
def strs(v, p, out):
    if isinstance(v, dict):
        for k, x in v.items(): strs(x, p+'.'+k, out)
    elif isinstance(v, list):
        if len(v) == 3 and all(isinstance(q, int) for q in v): out.append(('int3', p, v)); return
        for x in v: strs(x, p+'[]', out)
    elif isinstance(v, str) and NUM3.search(v): out.append(('str', p, v[:250]))
def job(name):
    res = {'bemiss': [], 'entmiss': [], 'txt': [], 'ids': Counter()}
    rx, rz = map(int, name.split('.')[1:3])
    po, pn = OLD/'dimensions/minecraft/overworld/region'/name, NEW/'dimensions/minecraft/overworld/region'/name
    nc = {i: r for i, r in chunks(pn)} if pn.exists() else {}
    for i, o in chunks(po):
        nb = {(e['x'], e['y'], e['z']) for e in plain(9, nc[i]['block_entities'][1])} if i in nc else set()
        for e in plain(9, o['block_entities'][1]):
            if (e['x'], e['y']-48, e['z']) not in nb: res['bemiss'].append(e['y']-48)
    for i, n in nc.items():
        for e in plain(9, n['block_entities'][1]):
            res['ids'][e['id']] += 1
            out = []; strs(e, e['id'], out); res['txt'] += [(name, e['x'], e['y'], e['z'])+t for t in out]
    pe, pne = OLD/'dimensions/minecraft/overworld/entities'/name, NEW/'dimensions/minecraft/overworld/entities'/name
    if pe.exists():
        nu = set()
        if pne.exists():
            for i, n in chunks(pne):
                for e in plain(9, n['Entities'][1]):
                    nu.add(tuple(e['UUID'])); res['ids']['E '+e['id']] += 1
                    out = []; strs(e, e['id'], out); res['txt'] += [(name, 'E')+tuple(e['Pos'])+t for t in out]
        for i, o in chunks(pe):
            for e in plain(9, o['Entities'][1]):
                if tuple(e['UUID']) not in nu: res['entmiss'].append((e['id'], e['Pos'][1]-48, 0 <= e['Pos'][0] < 6000 and 0 <= e['Pos'][2] < 6000))
    return res
if __name__ == '__main__':
    names = sorted(p.name for p in (OLD/'dimensions/minecraft/overworld/region').glob('*.mca'))
    bm = []; em = []; tx = []; ids = Counter()
    with Pool(10) as pool:
        for r in pool.imap_unordered(job, names): bm += r['bemiss']; em += r['entmiss']; tx += r['txt']; ids.update(r['ids'])
    print('빠진 BE 수', len(bm), '새 y 최대', max(bm) if bm else None, Counter(bm))
    print('빠진 개체', len(em), '새 y 최대', max(e[1] for e in em) if em else None, '맵안', [e for e in em if e[2]])
    print('새 BE·개체 종류', ids.most_common())
    kinds = Counter((t[-3] if t[1]!='E' else t[-3], t[-2]) for t in tx)
    print('위치형 값 경로', kinds.most_common(40))
    for t in tx[:0]: print(t)
    json.dump([list(map(str, t)) for t in tx], open('결과_BE개체_좌표값.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
