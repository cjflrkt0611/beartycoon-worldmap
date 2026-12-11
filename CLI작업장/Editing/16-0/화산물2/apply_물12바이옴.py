"""16-0 물12 바이옴: 옛 물 12번 자리(x1910–1974 z750–893 둘레, r.3.1)의 바다 바이옴을 둘레 땅 바이옴(창백한 정원·바람 언덕)으로 이어 칠함.
python -I -X utf8 apply_물12바이옴.py 보기|쓰기
 - 칸 목록: 칸_물12바이옴.json (b3_바이옴설계.py, 4×4×4 바이옴 칸마다 x,y,z = 칸 최소 모서리 세계 좌표, 전·후 바이옴)
 - 블록은 하나도 바꾸지 않는다(섹션 biomes 만 다시 씀, 블록 상태·높이지도·빛·틱·블록 엔티티 그대로).
 - 쓰기: 게임(javaw) 꺼짐 → 세계잠금 다른 줄 없음 → 백업 CLI작업장/백업/16-0/16-0_물12바이옴_전/region(있으면 덮지 않음)
   → 잠금 줄 → 칸마다 지금 바이옴 = 전 일 때만 후로(다르면 건너뜀) → 다시 읽어 후 일치·블록 불변 대조 → 잠금 지움
   → 기록 CLI작업장/QA/16-0/16-0_물12바이옴_write.json (씀, 다시읽기_불일치, 건너뜀_수, 블록_바뀐청크)
 - 보기: 정본을 읽어 대조만 → 이 폴더 16-0_물12바이옴_보기.json"""
import sys, json, shutil, collections, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
io, L, WS = w.io, w.L, w.WS
TAG = '16-0_물12바이옴'
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'칸_물12바이옴.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    assert c['x'] % 4 == 0 and c['y'] % 4 == 0 and c['z'] % 4 == 0, c
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후']

def bid(n): return io.BIO.get(n)
def idx_of(c):            # (청크 색인, 섹션 번호 0..23, 섹션 안 64칸 색인)
    i = ((c['z'] & 511) >> 4)*32+((c['x'] & 511) >> 4)
    y4 = (c['y']+64)//4
    return i, y4//4, ((y4 % 4) << 4) | (((c['z'] & 15) >> 2) << 2) | ((c['x'] & 15) >> 2)

by = collections.defaultdict(list)
for c in cells: by[(c['x'] >> 9, c['z'] >> 9)].append(c)
res = dict(항목=TAG, 모드=mode, 칸=len(cells), 리전=sorted(f'r.{a}.{b}.mca' for a, b in by), 건너뜀=[], 씀=0, 같음이미=0, 청크=0,
           전후=collections.Counter())
if mode == '쓰기':
    if w.game_on(): sys.exit('게임이 켜져 있어 쓰지 않음')
    ol = w.other_lock(TAG)
    if ol: sys.exit('다른 잠금 줄이 있어 쓰지 않음: '+' / '.join(ol))
    bk = WS/f'백업/16-0/{TAG}_전/region'; bk.mkdir(parents=True, exist_ok=True)
    for a, b in by:
        fn = f'r.{a}.{b}.mca'
        if not (bk/fn).exists(): shutil.copy2(L.AR/fn, bk/fn)
    if sum((bk/f'r.{a}.{b}.mca').exists() for a, b in by) < len(by): sys.exit('백업 개수 부족')
    res['백업'] = str(bk)
    w.lock(TAG, True)
try:
    vol0 = {}
    for (a, b), cl in sorted(by.items()):
        f = L.AR/f'r.{a}.{b}.mca'; raw = f.read_bytes(); patches = {}
        ch = collections.defaultdict(list)
        for c in cl: ch[idx_of(c)[0]].append(c)
        for i, cc in sorted(ch.items()):
            pl = io.payload(raw, i)
            if pl is None:
                res['건너뜀'] += [dict(c, 이유='청크 없음') for c in cc]; continue
            name, root = io.parse(pl); cb = io.chunk_biomes(root); old = cb.copy(); n0 = 0
            vol0[(a, b, i)] = io.digest(io.chunk_volume(root))
            for c in cc:
                _, s, k = idx_of(c); cur = cb[s, k]; w0, w1 = bid(c['전']), bid(c['후'])
                if cur == w1: res['같음이미'] += 1; continue
                if cur != w0:
                    res['건너뜀'].append(dict(c, 지금=io.BIO.names[cur] if cur >= 0 else '섹션 없음')); continue
                cb[s, k] = w1; n0 += 1; res['전후'][f"{c['전']} → {c['후']}"] += 1
            if n0 == 0: continue
            res['씀'] += n0; res['청크'] += 1
            if mode != '쓰기': continue
            io.store_biomes(root, cb, old); patches[i] = io.serialize(name, root)
        if patches and mode == '쓰기':
            io.write_region(f, raw, patches); print('씀', f.name, '청크', len(patches), flush=True)
    if mode == '쓰기':
        ok = bad = 0; vchg = 0; skipped = {(s['x'], s['y'], s['z']) for s in res['건너뜀']}
        for (a, b), cl in sorted(by.items()):
            raw = (L.AR/f'r.{a}.{b}.mca').read_bytes(); cache = {}
            for c in cl:
                if (c['x'], c['y'], c['z']) in skipped: continue
                i, s, k = idx_of(c)
                if i not in cache:
                    r_ = io.parse(io.payload(raw, i))[1]; cache[i] = io.chunk_biomes(r_)
                    if io.digest(io.chunk_volume(r_)) != vol0[(a, b, i)]: vchg += 1
                if cache[i][s, k] == bid(c['후']): ok += 1
                else: bad += 1
        res['다시읽기_후일치'] = ok; res['다시읽기_불일치'] = bad; res['블록_바뀐청크'] = vchg
finally:
    if mode == '쓰기': w.lock(TAG, False)
res['건너뜀_수'] = len(res['건너뜀']); res['건너뜀'] = res['건너뜀'][:200]; res['전후'] = dict(res['전후'])
out = (WS/f'QA/16-0/{TAG}_write.json') if mode == '쓰기' else (HERE/f'{TAG}_보기.json')
out.parent.mkdir(parents=True, exist_ok=True)
json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != '건너뜀'}, ensure_ascii=False))
