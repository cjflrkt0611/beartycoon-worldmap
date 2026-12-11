"""16-0 R1 동해안 만 A·B 바이옴 쓰기(블록은 바꾸지 않음).
python -I -X utf8 apply_만바이옴.py 보기|쓰기 [--Y63까지]
 - 칸 목록: 바이옴칸_만바이옴.json (설계 d2_만바이옴.py). 칸 = 바이옴 4×4×4 칸의 모서리 블록 x,y,z 와 '전'·'후' 바이옴 이름.
   만 A·B 물 열·R6 뒤 물 열·물가 열의 Y48–63 얼음·눈 바이옴(snowy_taiga) → 둘레 바다 바이옴(만 A cold_ocean, 만 B ocean)
   덧붙임: 만 B 북서 물가 땅(땅 Y63–64)의 눈 자리 Y64–67 칸 12개 → 바로 위 Y68 땅 바이옴(forest·plains)
 - 본보기: Source/03-1B_적용.py 등(io.chunk_biomes/store_biomes), 안전 규칙은 16-0 _쓰기공용.py 와 같음:
   게임(javaw.exe) 꺼짐 → 세계잠금 다른 줄 없음 → 바뀔 리전 백업 CLI작업장/백업/16-0/16-0_만바이옴_전/region(있으면 덮지 않음) → 잠금 줄
   → 청크마다 칸의 지금 바이옴 = '전' 인 칸만 '후'로(이미 '후'면 같음이미, 그 밖은 건너뛰고 셈) → 바뀐 섹션의 biomes 만 다시 씀
   → 다시 읽어 '후' 일치 셈 → 잠금 줄 지움 → 기록 CLI작업장/QA/16-0/16-0_만바이옴_write.json (보기는 이 폴더 16-0_만바이옴_보기.json)"""
import sys, json, shutil, collections, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
io, L, WS = w.io, w.L, w.WS
TAG = '16-0_만바이옴'
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
TEST = None
if '--시험' in sys.argv:            # 사본 region 폴더에 써 보는 시험(잠금·백업·QA 기록 없음, 기록은 이 폴더)
    TEST = Path(sys.argv[sys.argv.index('--시험')+1]); L.AR = TEST
cells = json.load(open(HERE/'바이옴칸_만바이옴.json', encoding='utf8'))['칸']
if '--Y63까지' in sys.argv: cells = [c for c in cells if not c.get('범위')]     # 물가 Y64–67 덧붙임 12칸 빼고
seen = set()
for c in cells:
    assert c['x'] % 4 == 0 and c['y'] % 4 == 0 and c['z'] % 4 == 0, c
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 48 <= c['y'] <= 67, c
by = collections.defaultdict(list)
for c in cells: by[(c['x'] >> 9, c['z'] >> 9)].append(c)
res = dict(항목=TAG, 모드=mode, 칸=len(cells), 리전=sorted(f'r.{a}.{b}.mca' for a, b in by), 건너뜀=[], 씀=0, 같음이미=0, 청크=0, 섹션=0)
def idx(c): return (c['y']+64) >> 4, (((c['y'] & 15) >> 2) << 4) | (((c['z'] & 15) >> 2) << 2) | ((c['x'] & 15) >> 2)
if mode == '쓰기' and not TEST:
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
    for (a, b), cl in sorted(by.items()):
        f = L.AR/f'r.{a}.{b}.mca'; raw = f.read_bytes(); patches = {}
        ch = collections.defaultdict(list)
        for c in cl: ch[((c['z'] & 511) >> 4)*32+((c['x'] & 511) >> 4)].append(c)
        for i, cc in ch.items():
            pl = io.payload(raw, i)
            if pl is None: res['건너뜀'] += [dict(c, 이유='청크 없음') for c in cc]; continue
            name, root = io.parse(pl); old = io.chunk_biomes(root); new = old.copy(); n = 0
            for c in cc:
                s_, k_ = idx(c); cur = io.BIO.names[int(old[s_, k_])] if old[s_, k_] >= 0 else None
                if cur == c['후']: res['같음이미'] += 1; continue
                if cur != c['전']: res['건너뜀'].append(dict(c, 지금=cur)); continue
                new[s_, k_] = io.BIO.get(c['후']); n += 1
            if not n: continue
            res['씀'] += n; res['청크'] += 1
            if mode != '쓰기': res['섹션'] += int((new != old).any(1).sum()); continue
            res['섹션'] += io.store_biomes(root, new, old)
            patches[i] = io.serialize(name, root)
        if patches and mode == '쓰기':
            io.write_region(f, raw, patches); print('씀', f.name, '청크', len(patches), flush=True)
    if mode == '쓰기':
        ok = bad = 0; skipped = {(s['x'], s['y'], s['z']) for s in res['건너뜀']}
        for (a, b), cl in sorted(by.items()):
            raw = (L.AR/f'r.{a}.{b}.mca').read_bytes(); cache = {}
            for c in cl:
                if (c['x'], c['y'], c['z']) in skipped: continue
                i = ((c['z'] & 511) >> 4)*32+((c['x'] & 511) >> 4)
                if i not in cache:
                    pl = io.payload(raw, i); cache[i] = io.chunk_biomes(io.parse(pl)[1]) if pl else None
                s_, k_ = idx(c)
                if cache[i] is not None and io.BIO.names[int(cache[i][s_, k_])] == c['후']: ok += 1
                else: bad += 1
        res['다시읽기_후일치'] = ok; res['다시읽기_불일치'] = bad
finally:
    if mode == '쓰기' and not TEST: w.lock(TAG, False)
res['건너뜀_수'] = len(res['건너뜀']); res['건너뜀'] = res['건너뜀'][:200]
out = (HERE/f'{TAG}_시험.json') if TEST else (WS/f'QA/16-0/{TAG}_write.json') if mode == '쓰기' else (HERE/f'{TAG}_보기.json')
out.parent.mkdir(parents=True, exist_ok=True)
json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != '건너뜀'}, ensure_ascii=False))
