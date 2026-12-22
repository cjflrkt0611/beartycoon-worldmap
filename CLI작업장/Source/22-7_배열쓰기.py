"""칸이 수백만인 지형 고침을 배열(npz)로 정본에 씀. 15-1_고침과 같은 순서(게임 꺼짐 → 잠금 → 백업 → 전 블록 대조 → 쓰기 → 다시 읽기), 리전마다 나란히.
python -X utf8 22-7_배열쓰기.py plan|write|check <항목> <npz>...   npz: c(N,3 = x y z), b·a(전·후 번호), keys(블록 상태 이름)
check: 백업 ↔ 지금 세계 전 청크를 대조해 바뀐 칸이 npz와 똑같은지."""
import sys, json, shutil, importlib.util, collections; from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
def ids(keys):
    o = []
    for k in keys:
        k = str(k); n = k.split('[')[0].split(':')[-1]; pr = dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {}; o.append(io.REG.get(n, **pr)); assert io.REG.keys[o[-1]] == k, k
    return np.array(o)
def load(fs, rx, rz):
    C, B, A = [], [], []
    for f in fs:
        d = np.load(f); c = d['c']; m = (c[:, 0] >> 9 == rx) & (c[:, 2] >> 9 == rz)
        if m.any(): i = ids(d['keys']); C.append(c[m]); B.append(i[d['b'][m]]); A.append(i[d['a'][m]])
    return np.concatenate(C), np.concatenate(B), np.concatenate(A)
def work(a):
    mode, tag, fs, rx, rz = a; fn = f'r.{rx}.{rz}.mca'; f = L.AR/fn; raw = f.read_bytes(); bk = WS/f'백업/15-1/{tag}_전/region'/fn; c, b, h = load(fs, rx, rz); y, z, x = c[:, 1]+64, c[:, 2] & 15, c[:, 0] & 15; ci = ((c[:, 2] & 511) >> 4)*32+((c[:, 0] & 511) >> 4)
    od = np.argsort(ci, kind='stable'); y, z, x, b, h, ci = y[od], z[od], x[od], b[od], h[od], ci[od]; u, s = np.unique(ci, return_index=True); e = np.append(s[1:], len(ci)); r = collections.Counter(); P = {}
    if mode == 'check':
        old = bk.read_bytes(); at = {int(i): (p, q) for i, p, q in zip(u, s, e)}
        for i in range(1024):
            p, q = io.payload(old, i), io.payload(raw, i)
            if p == q: r['빠짐'] += (at[i][1]-at[i][0]) if i in at else 0; continue
            R0, R1 = io.parse(p)[1], io.parse(q)[1]; v0, v1 = io.chunk_volume(R0), io.chunk_volume(R1); d = v0 != v1; r['바뀐 칸'] += int(d.sum())
            if [len(R['block_entities'][1][1]) if 'block_entities' in R else 0 for R in (R0,)] != [len(R['block_entities'][1][1]) if 'block_entities' in R else 0 for R in (R1,)]: r['블록 엔티티 수 다름'] += 1
            if i in at: j = slice(*at[i]); r['후 다름'] += int((v1[y[j], z[j], x[j]] != h[j]).sum()); d[y[j], z[j], x[j]] = False
            r['목록 밖'] += int(d.sum())
        r['목록'] = len(c); return fn, dict(r)
    for i, p, q in zip(u, s, e):
        nm, root = io.parse(io.payload(raw, int(i))); v = io.chunk_volume(root); j = slice(p, q); ok = v[y[j], z[j], x[j]] == b[j]; r['전 다름'] += int((~ok).sum()); yy, zz, xx = y[j][ok], z[j][ok], x[j][ok]; new = v.copy(); new[yy, zz, xx] = h[j][ok]; d_ = new != v; r['씀'] += int(d_.sum())
        if mode != 'write' or not d_.any(): continue
        for t in ('fluid_ticks', 'block_ticks', 'block_entities'):
            if t in root: et, arr = root[t][1]; root[t] = (9, (et, [g for g in arr if not d_[io.gint(g, 'y')+64, io.gint(g, 'z') % 16, io.gint(g, 'x') % 16]]))
        io.store_volume(root, new, v); na = ~L.lut(lambda i_, n: n in ('air', 'cave_air', 'void_air'))[new]; t_ = 384-np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_)); [hms.pop(k, None) for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR')]
        for sc in root['sections'][1][1]: [sc.pop(k, None) for k in ('BlockLight', 'SkyLight')]
        root['isLightOn'] = (1, b'\x00'); P[int(i)] = io.serialize(nm, root)
    if P: io.write_region(f, raw, P); r['청크'] = len(P)
    return fn, dict(r)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    mode, tag, *fs = sys.argv[1:]; sp = importlib.util.spec_from_file_location('G', WS/'Source/15-1_고침.py'); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
    cs = np.concatenate([np.load(f)['c'] for f in fs]); key = (cs[:, 0].astype(np.int64) << 40)+(cs[:, 2].astype(np.int64) << 16)+cs[:, 1]+64; assert len(np.unique(key)) == len(key), '두 목록이 같은 칸을 바꿈'
    RG = sorted({(int(a), int(b)) for a, b in np.unique(cs[:, [0, 2]] >> 9, axis=0)}); del key
    if mode == 'write':
        if G.game_on(): sys.exit('게임이 켜져 있어 쓰지 않음')
        bk = WS/f'백업/15-1/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
        for a, b in RG: (bk/f'r.{a}.{b}.mca').exists() or shutil.copy2(L.AR/f'r.{a}.{b}.mca', bk)
        G.lock(tag, True)
        q_ = np.unique(cs[:, [0, 2]] >> 4, axis=0); json.dump([dict(x=int(a)*16, y=0, z=int(b)*16) for a, b in q_], open(WS/f'QA/22-7/{tag}_청크.json', 'w'))
    try:
        T = collections.Counter()
        with ProcessPoolExecutor(6) as ex:
            for fn, r in ex.map(work, [(mode, tag, fs, a, b) for a, b in RG]): T.update(r)
    finally:
        if mode == 'write': G.lock(tag, False)
    print(mode, tag, '리전', len(RG), '칸', len(cs), dict(T))
