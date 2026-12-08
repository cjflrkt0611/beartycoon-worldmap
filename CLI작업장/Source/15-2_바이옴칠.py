"""15-2 정본 바이옴 칠 도구. 4×4 바이옴 칸 목록(json)을 정본에 쓴다(블록은 15-2_고침.py 로 따로).
python -I -X utf8 15-2_바이옴칠.py <바이옴목록.json> <항목이름> [plan|write]
목록: {"칸":[{"x":4의 배수,"z":4의 배수,"전":"지표 바이옴 이름","후":"바이옴 이름(beartycoon: 이면 접두어 포함)"}]}
칠하는 높이: 그 4×4 칸 지면(자연·인공 단단한 칸) 가장 낮은 곳 −8칸부터 Y319까지, 지금 바이옴이 '전'과 같은 칸만.
순서(write): 게임 꺼짐 확인 → 세계잠금 줄 → 리전을 CLI작업장/백업/15-2/<항목>_전/region 에 복사 → 쓰기 → 다시 읽어 지표 칸 일치 셈 → 잠금 줄 지움.
결과: CLI작업장/QA/15-2/<항목>_<plan|write>.json"""
import os, sys, json, shutil, collections, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import b31_io as io
import b94_lib as L
sp = importlib.util.spec_from_file_location('g152', os.path.join(os.path.dirname(os.path.abspath(__file__)), '15-2_고침.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
sp2 = importlib.util.spec_from_file_location('c121', os.path.join(os.path.dirname(os.path.abspath(__file__)), '12-1_공통.py')); C = importlib.util.module_from_spec(sp2); sp2.loader.exec_module(C)
WS = G.WS
CUSTOM = {'amber', 'copper', 'maple', 'old_lakebed', 'olive', 'russet'}
def bid(n):
    n = n.split(':')[-1]
    return io.BIO.get(('beartycoon:' if n in CUSTOM else 'minecraft:') + n)
_kc = [np.zeros(0, np.int8)]
def kinds():
    n = len(io.REG.names)
    if len(_kc[0]) < n: _kc[0] = np.concatenate([_kc[0], np.array([C.kind_of(x) for x in io.REG.names[len(_kc[0]):]], np.int8)])
    return _kc[0]
def run(cells, tag, mode):
    by = collections.defaultdict(list)
    for c in cells: by[(c['x'] >> 9, c['z'] >> 9)].append(c)
    res = dict(항목=tag, 모드=mode, 칸=len(cells), 리전=sorted(f'r.{a}.{b}.mca' for a, b in by), 다름=0, 다름예=[], 바꾼_4x4x4=0, 청크=0, 같음이미=0)
    if mode == 'write':
        if G.game_on(): sys.exit('게임이 켜져 있어 쓰지 않음')
        bk = WS / f'백업/15-2/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
        for a, b in by:
            fn = f'r.{a}.{b}.mca'
            if not (bk / fn).exists(): shutil.copy2(L.AR / fn, bk / fn)
        if len(list(bk.glob('*.mca'))) < len(by): sys.exit('백업 개수 부족')
        res['백업'] = str(bk); G.lock(tag, True)
    try:
        for (a, b), cl in sorted(by.items()):
            f = L.AR / f'r.{a}.{b}.mca'; raw = f.read_bytes(); patches = {}
            ch = collections.defaultdict(list)
            for c in cl: ch[((c['z'] & 511) >> 4) * 32 + ((c['x'] & 511) >> 4)].append(c)
            for i, cc in ch.items():
                pl = io.payload(raw, i)
                if pl is None: res['다름'] += len(cc); continue
                name, root = io.parse(pl); v = io.chunk_volume(root); k = kinds()[v]
                sol = k >= 4; gi = 383 - np.argmax(sol[::-1], 0); gi[~sol.any(0)] = 0
                cb = io.chunk_biomes(root); old = cb.copy(); n0 = 0
                for c in cc:
                    bx, bz = (c['x'] & 15) >> 2, (c['z'] & 15) >> 2
                    gtop = gi[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4]
                    y4s = max(0, (int(gtop.min()) - 8) // 4); y4t = min(95, (int(gtop.max()) + 1) // 4)
                    want0, want1 = bid(c['전']), bid(c['후'])
                    surf = cb[y4t // 4, ((y4t % 4) << 4) | (bz << 2) | bx]
                    fl = c.get('바닥')                                     # 틈 밑 Y(있으면 그 높이부터 지면-8 위까지는 무엇이든 '후'로)
                    if surf == want1 and fl is None: res['같음이미'] += 1; continue
                    if surf not in (want0, want1):
                        res['다름'] += 1
                        if len(res['다름예']) < 20: res['다름예'].append(dict(c, 지금=io.BIO.names[surf]))
                        continue
                    y4b = y4s if fl is None else max(0, min(y4s, (int(fl) + 64) // 4))
                    for y4 in range(y4b, 96):
                        sec, yy = y4 // 4, y4 % 4; idx = (yy << 4) | (bz << 2) | bx
                        if y4 < y4s:
                            if cb[sec, idx] != want1:
                                res.setdefault('틈밑_바꾼', collections.Counter())[io.BIO.names[cb[sec, idx]]] += 1; cb[sec, idx] = want1; n0 += 1
                        elif cb[sec, idx] == want0 and want0 != want1: cb[sec, idx] = want1; n0 += 1
                if n0 == 0: continue
                res['바꾼_4x4x4'] += n0; res['청크'] += 1
                if mode != 'write': continue
                io.store_biomes(root, cb, old); patches[i] = io.serialize(name, root)
            if patches and mode == 'write':
                io.write_region(f, raw, patches); print('씀', f.name, '청크', len(patches), flush=True)
        if mode == 'write':
            ok = bad = 0
            for (a, b), cl in sorted(by.items()):
                raw = (L.AR / f'r.{a}.{b}.mca').read_bytes(); cache = {}
                for c in cl:
                    i = ((c['z'] & 511) >> 4) * 32 + ((c['x'] & 511) >> 4)
                    if i not in cache:
                        pl = io.payload(raw, i); r_ = io.parse(pl)[1]; v = io.chunk_volume(r_); k = kinds()[v]
                        sol = k >= 4; gi = 383 - np.argmax(sol[::-1], 0); gi[~sol.any(0)] = 0
                        cache[i] = (io.chunk_biomes(r_), gi)
                    cb, gi = cache[i]; bx, bz = (c['x'] & 15) >> 2, (c['z'] & 15) >> 2
                    y4t = min(95, (int(gi[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4].max()) + 1) // 4)
                    if cb[y4t // 4, ((y4t % 4) << 4) | (bz << 2) | bx] == bid(c['후']): ok += 1
                    else: bad += 1
            res['다시읽기_지표일치'] = ok; res['다시읽기_불일치'] = bad
    finally:
        if mode == 'write': G.lock(tag, False)
    out = WS / f'QA/15-2/{tag}_{mode}.json'; out.parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != '다름예'}, ensure_ascii=False))
    return res
if __name__ == '__main__':
    d = json.load(open(sys.argv[1], encoding='utf8')); cells = d['칸'] if isinstance(d, dict) else d
    run(cells, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'plan')
