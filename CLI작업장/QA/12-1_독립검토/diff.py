import sys, struct, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
res = {}; allc = []
files = sorted(p.name for p in POST.glob('r.*.mca'))
tagdiff = collections.Counter(); hmkeys = collections.Counter(); light = collections.Counter()
for fn in files:
    a = (PRE/fn).read_bytes(); b = (POST/fn).read_bytes()
    _, rx, rz, _ = fn.split('.'); rx = int(rx); rz = int(rz)
    na = nb = 0; err = 0; chg = 0; cells = []
    same = a == b
    for i in range(1024):
        try:
            pa = io.payload(a, i); pb = pa if same else io.payload(b, i)
        except Exception as e:
            err += 1; print('ERR', fn, i, e); continue
        na += pa is not None; nb += pb is not None
        if same:
            if pb is not None and False: io.parse(pb)
            continue
        if pa == pb: continue
        ra = io.parse(pa)[1]; rb = io.parse(pb)[1]
        cx = io.gint(rb, 'xPos'); cz = io.gint(rb, 'zPos')
        assert (cx & 31)+(cz & 31)*32 == i and cx >> 5 == rx and cz >> 5 == rz, (fn, i, cx, cz)
        chg += 1
        va = io.chunk_volume(ra); vb = io.chunk_volume(rb)
        d = np.argwhere(va != vb)
        if len(d):
            cells.append(np.column_stack([d[:, 2]+cx*16, d[:, 0]-64, d[:, 1]+cz*16, va[va != vb], vb[va != vb]]))
        else: tagdiff['블록같은데 바이트 다름'] += 1
        for k in set(ra) | set(rb):
            if k == 'sections': continue
            if k not in ra: tagdiff['+'+k] += 1
            elif k not in rb: tagdiff['-'+k] += 1
            elif ra[k] != rb[k]: tagdiff['~'+k] += 1
        ha = set(ra['Heightmaps'][1]) if 'Heightmaps' in ra else set(); hb = set(rb['Heightmaps'][1]) if 'Heightmaps' in rb else set()
        hmkeys[('전', tuple(sorted(ha)))] += 1; hmkeys[('후', tuple(sorted(hb)))] += 1
        sa = {struct.unpack('>b', s['Y'][1])[0]: s for s in ra['sections'][1][1]}; sb = {struct.unpack('>b', s['Y'][1])[0]: s for s in rb['sections'][1][1]}
        if set(sa) != set(sb): tagdiff['섹션 집합 다름'] += 1
        for y in sb:
            s2 = sb[y]; s1 = sa.get(y, {})
            for k in set(s1) | set(s2):
                if k in ('block_states', 'Y'): continue
                if k not in s1: light['+sec.'+k] += 1
                elif k not in s2: light['-sec.'+k] += 1
                elif s1[k] != s2[k]: light['~sec.'+k] += 1
        # 저장된 WORLD_SURFACE 가 실제와 맞는지
        if 'WORLD_SURFACE' in hb:
            w = np.frombuffer(rb['Heightmaps'][1]['WORLD_SURFACE'][1], '>u8').astype(np.uint64)
            idx = np.arange(256); h = ((w[idx//7] >> ((idx % 7)*9).astype(np.uint64)) & np.uint64(511)).astype(int).reshape(16, 16)
            nonair = ~np.isin(vb, [io.REG.idx[k] for k in io.REG.idx if k.split('[')[0] in ('minecraft:air', 'minecraft:cave_air', 'minecraft:void_air')])
            real = np.where(nonair.any(0), 384-np.argmax(nonair[::-1], 0), 0)
            if (real != h).any(): tagdiff['WORLD_SURFACE 불일치 청크'] += 1; tagdiff['WORLD_SURFACE 불일치 칸'] += int((real != h).sum())
    # 같은 리전도 청크 전부 풀어 읽기 확인
    if same:
        for i in range(1024):
            pb = io.payload(b, i)
            if pb is not None: io.parse(pb)
    res[fn] = dict(same=same, pre=na, post=nb, err=err, chunks=chg, cells=int(sum(len(c) for c in cells)))
    print(fn, res[fn], flush=True)
    if cells:
        c = np.concatenate(cells); allc.append(c)
C = np.concatenate(allc)
np.save(OUT/'cells.npy', C)
json.dump(io.REG.keys, open(OUT/'regkeys.json', 'w', encoding='utf8'), ensure_ascii=False)
print('합계 칸', len(C), '바뀐 리전', sum(1 for v in res.values() if not v['same']))
print('태그', dict(tagdiff)); print('높이지도', dict(hmkeys)); print('섹션', dict(light))
json.dump(dict(res=res, tag={k: v for k, v in tagdiff.items()}, hm={str(k): v for k, v in hmkeys.items()}, sec=dict(light)), open(OUT/'diff.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
