"""검사: 사본 ↔ 백업 리전을 칸 단위로 비교. 바뀐 칸을 리전마다 npz로(x,y,z, 전·후 상태 문자열, 블록 엔티티)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from multiprocessing import Pool
import hashlib
def work(st):
    a = (BK / RG / f'{st}.mca').read_bytes(); b = (WD / RG / f'{st}.mca').read_bytes()
    rx, rz = map(int, st.split('.')[1:3]); X = []; Y = []; Z = []; KA = []; KB = []; bea = {}; beb = {}; nch = 0
    for i in range(1024):
        pa, pb = io.payload(a, i), io.payload(b, i)
        if pa == pb: continue
        if pa is None or pb is None: X.append(np.array([-1])); continue
        _, ra = io.parse(pa); _, rb = io.parse(pb)
        if 'sections' not in ra or 'sections' not in rb: continue
        va, vb = io.chunk_volume(ra), io.chunk_volume(rb); d = va != vb
        def bes(r): return {(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')): e for e in r.get('block_entities', (9, (10, [])))[1][1]}
        ea, eb = bes(ra), bes(rb)
        for k in set(ea) | set(eb):
            if k not in ea or k not in eb or io.serialize('', ea.get(k)) != io.serialize('', eb.get(k)):
                bea[k] = py(10, ea[k]) if k in ea else None; beb[k] = py(10, eb[k]) if k in eb else None
        if not d.any(): continue
        nch += 1; yy, zz, xx = np.nonzero(d); cx, cz = rx * 32 + i % 32, rz * 32 + i // 32
        X.append(xx + cx * 16); Y.append(yy - 64); Z.append(zz + cz * 16); keys = np.array(io.REG.keys, object); KA.append(keys[va[d]]); KB.append(keys[vb[d]])
    if not X: return st, 0, 0, 0
    X = [x for x in X if x[0] != -1 or len(x) > 1]
    if not X: return st, 0, 0, len(bea)
    x, y, z = np.concatenate(X), np.concatenate(Y), np.concatenate(Z); ka, kb = np.concatenate(KA).astype(str), np.concatenate(KB).astype(str)
    np.savez_compressed(E / f'바뀐칸_{st}.npz', x=x.astype(np.int32), y=y.astype(np.int16), z=z.astype(np.int32), 전=ka, 후=kb,
                        블록엔티티_전=json.dumps({','.join(map(str, k)): v for k, v in bea.items()}, ensure_ascii=False, default=str), 블록엔티티_후=json.dumps({','.join(map(str, k)): v for k, v in beb.items()}, ensure_ascii=False, default=str))
    return st, len(x), nch, len(bea)
if __name__ == '__main__':
    h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    A = {f.stem for f in (BK / RG).glob('*.mca')}; B = {f.stem for f in (WD / RG).glob('*.mca')}
    print('리전 수 백업', len(A), '사본', len(B), '한쪽에만', sorted(A ^ B))
    dif = [s for s in sorted(A & B) if h(BK / RG / f'{s}.mca') != h(WD / RG / f'{s}.mca')]
    print('파일이 다른 리전', len(dif), dif)
    with Pool(6) as pool: res = pool.map(work, dif)
    out = {st: dict(바뀐칸=n, 청크=c, 블록엔티티차이=b) for st, n, c, b in res}
    for k, v in out.items(): print(k, v)
    json.dump(dict(파일다른리전=dif, 칸비교=out, 바뀐리전=[k for k, v in out.items() if v['바뀐칸'] or v['블록엔티티차이']]), open(Q / '리전비교.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    (WS / '산출물' / '12-4_변경리전.txt').write_text('\n'.join(f'{k}.mca' for k, v in out.items() if v['바뀐칸']) + '\n', encoding='utf8')
