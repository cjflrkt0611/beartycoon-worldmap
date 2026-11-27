"""12-1 전체 검사: 작업본 리전을 원본(정본 백업)과 청크·칸 단위로 비교한다.
대상 상자 밖 변경 0, 건물 상자(+8) 변경 0, 유체 칸 변경(M15 용암만), 새로 뜬 블록 0, 청크 수 그대로, 블록 엔티티 수 그대로.
바뀐 칸 목록 Editing\\12-1\\바뀐칸_<리전>.npz, 산출물\\12-1_변경리전.txt, QA\\12-1_저장해시.txt 를 쓴다."""
import sys, importlib.util, json, collections, time
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
io = C.io
BOXES = {'M2': (3600, 3801, 3000, 3151), 'M9': (3700, 3781, 345, 441), 'M12': (1250, 2350, 3982, 4003), 'M14': (90, 1750, 60, 2100),
         'M15': (1125, 1236, 1080, 1113), 'M16': (2690, 3170, 2000, 2310), 'M17': (3863, 3927, 1890, 2096)}
bb = C.building_boxes()
res = {}; tot = collections.Counter(); per_item = collections.Counter(); changed_regions = []
pairs = collections.Counter()
for p in sorted(C.DST.glob('r.*.mca')):
    rx, rz = map(int, p.stem.split('.')[1:])
    raw1 = p.read_bytes(); raw0 = (C.SRC / p.name).read_bytes()
    n0 = sum(1 for i in range(1024) if raw0[i * 4:i * 4 + 4] != b'\0\0\0\0'); n1 = sum(1 for i in range(1024) if raw1[i * 4:i * 4 + 4] != b'\0\0\0\0')
    X, Y, Z, A, Bf = [], [], [], [], []
    st = collections.Counter(청크0=n0, 청크1=n1)
    for i in range(1024):
        p0, p1 = io.payload(raw0, i), io.payload(raw1, i)
        if (p0 is None) != (p1 is None): st['청크 있고 없음 다름'] += 1; continue
        if p0 is None or p0 == p1: continue
        _, r0 = io.parse(p0); _, r1 = io.parse(p1)
        v0, v1 = io.chunk_volume(r0), io.chunk_volume(r1)
        d = v0 != v1
        be0 = len(r0['block_entities'][1][1]) if 'block_entities' in r0 else 0; be1 = len(r1['block_entities'][1][1]) if 'block_entities' in r1 else 0
        if be0 != be1: st['블록 엔티티 수 다름'] += 1
        if not d.any(): st['칸 변화 없이 다시 쓴 청크'] += 1; continue
        st['바뀐 청크'] += 1
        names = np.array(io.REG.names); kind = np.array([C.kind_of(n) for n in io.REG.names], np.int8)
        ys, zs, xs = np.nonzero(d)
        cx, cz = rx * 32 + (i & 31), rz * 32 + (i >> 5)
        wx, wz = xs + cx * 16, zs + cz * 16
        X.append(wx); Y.append(ys - 64); Z.append(wz); A.append(v0[d]); Bf.append(v1[d])
        inany = np.zeros(len(wx), bool)
        for k, (a0, a1, c0, c1) in BOXES.items():
            m = (wx >= a0) & (wx < a1) & (wz >= c0) & (wz < c1) & ~inany
            per_item[k] += int(m.sum()); inany |= m
        st['대상 상자 밖 변경'] += int((~inany).sum())
        for bx1, bz1, bx2, bz2, _ in bb:
            st['건물 상자(+8) 변경'] += int(((wx >= min(bx1, bx2) - 8) & (wx <= max(bx1, bx2) + 8) & (wz >= min(bz1, bz2) - 8) & (wz <= max(bz1, bz2) + 8)).sum())
        k0, k1 = kind[v0], kind[v1]
        st['유체 칸 변경(물)'] += int((d & np.isin(names[v0], ['water', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'])).sum())
        st['유체 칸 변경(용암)'] += int((d & (names[v0] == 'lava')).sum())
        st['새 유체 칸'] += int((d & (k1 == 1)).sum())
        st['나무 칸 변경'] += int((d & ((k0 == 3) | (k1 == 3))).sum())
        st['인공 블록 칸 변경'] += int((d & ((k0 == 5) | (k1 == 5))).sum())
        # 새로 뜬 것: 바뀐 뒤 고체·덮개 칸의 아래가 공기(전에도 그랬던 칸은 빼고), 바뀐 뒤 공기 칸 위의 중력 블록·덮개
        below_air1 = np.zeros_like(d); below_air1[1:] = (k1[:-1] == 0)
        below_air0 = np.zeros_like(d); below_air0[1:] = (k0[:-1] == 0)
        newfloat = (k1 >= 2) & below_air1 & (d | np.roll(d, 1, 0)) & ~((k0 >= 2) & below_air0 & (v0 == v1))
        grav = np.isin(names[v1], ['sand', 'red_sand', 'gravel']) | (k1 == 2)
        st['새로 뜬 블록(고체·덮개 밑 공기)'] += int((newfloat & ((k1 == 2) | grav)).sum())
        st['새 고체 칸 밑이 공기'] += int((d & (k1 >= 4) & below_air1).sum())
        for a, b in zip(*np.unique(np.stack([v0[d], v1[d]]), axis=1, return_counts=True)[0:1][0]) if False else []: pass
        u, c = np.unique(v0[d].astype(np.int64) * 100000 + v1[d], return_counts=True)
        for uu, cc in zip(u, c): pairs[(names[uu // 100000], names[uu % 100000])] += int(cc)
    if X:
        keys = np.array(io.REG.keys)
        np.savez_compressed(C.ED / f'바뀐칸_{p.stem}.npz', x=np.concatenate(X).astype(np.int32), y=np.concatenate(Y).astype(np.int16), z=np.concatenate(Z).astype(np.int32),
                            전=keys[np.concatenate(A)].astype(str), 후=keys[np.concatenate(Bf)].astype(str))
        st['바뀐 칸'] = int(sum(len(a) for a in X)); changed_regions.append(p.name)
    res[p.name] = dict(st, 해시=C.sha(p), 수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(p.stat().st_mtime)), 원본해시=C.sha(C.SRC / p.name))
    tot.update({k: v for k, v in st.items()})
    print(p.name, dict(st), flush=True)
print('합계', dict(tot)); print('항목별 바뀐 칸', dict(per_item))
print('전→후 상위', pairs.most_common(25))
(C.ROOT / '산출물/12-1_변경리전.txt').write_text('\n'.join(changed_regions) + '\n', encoding='utf8')
with open(C.QA / '12-1_저장해시.txt', 'w', encoding='utf8') as f:
    for n, r in res.items(): f.write(f"{n}\t{r['해시']}\t{'바뀜' if n in changed_regions else '복사만(원본과 같음)' if r['해시'] == r['원본해시'] else '칸 변화 없음'}\t{r['수정시각']}\n")
# 확인 자리 판독(바뀐 뒤)
tps = [('M2', 3700, 3059), ('M2', 3712, 3046), ('M9', 3740, 390), ('M9', 3735, 402), ('M12', 2050, 3990), ('M12', 1474, 3988), ('M12', 2046, 3996), ('M14', 904, 156), ('M14', 179, 1050), ('M14', 1160, 136), ('M14', 111, 1572),
       ('M15', 1190, 1074), ('M15', 1189, 1095), ('M15', 1157, 1096), ('M16', 2860, 2045), ('M16', 3130, 2240), ('M16', 2820, 2092), ('M17', 3892, 1950), ('M17', 3878, 2050), ('M17', 3900, 1915)]
out = []
for k, x, z in tps:
    b = C.Box(x, z, x + 1, z + 1).analyze()
    names, kind = C.tables()
    y = int(b.g[0, 0]); col = b.V[:, 0, 0]
    head = [str(names[col[y + 64 + j]]) for j in (1, 2)]
    out.append(dict(항목=k, tp=f'/tp @s {x} {y + 1} {z}', 발밑=str(b.gname[0, 0]), 머리위=head, 물=bool(b.wet[0, 0])))
    print(out[-1])
json.dump(dict(리전=res, 합계=tot, 항목별=per_item, tp=out, 전후=[(a, b, c) for (a, b), c in pairs.most_common(60)]), open(C.ED / '전체검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
