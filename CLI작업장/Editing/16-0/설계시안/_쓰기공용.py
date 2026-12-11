"""16-0 나무섬흙 쓰기 공용(Source/15-2_고침.py 의 apply 를 16-0 경로로 옮긴 것).
칸 목록: [{"x","y","z","전": 지금 블록 상태 문자열(속성 포함), "후": 바꿀 블록 상태}, ...]
보기: 정본을 읽어 칸마다 지금 = 전 인지 대조만 한다(세계·백업·잠금 손대지 않음). 결과 → 이 폴더 <tag>_보기.json
쓰기: 게임(javaw.exe) 꺼짐 확인 → 세계잠금 다른 줄 없음 확인 → 바뀔 리전 백업 CLI작업장/백업/16-0/<tag>_전/region(있으면 덮지 않음)
      → 잠금 줄 → 리전·청크마다 '지금 블록 = 전' 인 칸만 후로 씀(다르면 건너뛰고 셈) → 다시 읽어 후 일치 셈 → 잠금 줄 지움
      → 기록 CLI작업장/QA/16-0/<tag>_write.json"""
import os, sys, json, shutil, subprocess, time, pathlib, collections
import numpy as np
ROOT = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
import b94_lib as L
LOCK = ROOT/'handoff/교신/세계잠금.md'
HERE = pathlib.Path(__file__).parent

def game_on():
    return b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower()

def parse_state(s):
    s = s.strip()
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); props = dict(kv.split('=') for kv in pr.split(',') if kv)
    else:
        nm, props = s, {}
    return io.REG.get(nm, **props)

def other_lock(tag):
    return [l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and 'BearTycoon_W07_건축배치' in l and f'| {tag} |' not in l]

def lock(tag, on):
    txt = LOCK.read_text(encoding='utf8'); line = f'| BearTycoon_W07_건축배치 | Max 16-0 | {time.strftime("%m-%d %H:%M")} | {tag} |'
    if on: LOCK.write_text(txt.rstrip('\n')+'\n'+line+'\n', encoding='utf8')
    else: LOCK.write_text('\n'.join(l for l in txt.splitlines() if f'| {tag} |' not in l)+'\n', encoding='utf8')

def apply(fixes, tag, mode, log=print):
    assert mode in ('보기', '쓰기')
    by = collections.defaultdict(list)
    for f in fixes: by[(f['x'] >> 9, f['z'] >> 9)].append(f)
    res = dict(항목=tag, 모드=mode, 칸=len(fixes), 리전=sorted(f'r.{a}.{b}.mca' for a, b in by), 건너뜀=[], 씀=0, 같음이미=0, 청크=0)
    if mode == '쓰기':
        if game_on(): sys.exit('게임이 켜져 있어 쓰지 않음')
        ol = other_lock(tag)
        if ol: sys.exit('다른 잠금 줄이 있어 쓰지 않음: '+' / '.join(ol))
        bk = WS/f'백업/16-0/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
        for a, b in by:
            fn = f'r.{a}.{b}.mca'
            if not (bk/fn).exists(): shutil.copy2(L.AR/fn, bk/fn)
        n_bk = len([1 for a, b in by if (bk/f'r.{a}.{b}.mca').exists()])
        if n_bk < len(by): sys.exit(f'백업 개수 부족 {n_bk}<{len(by)}')
        res['백업'] = str(bk)
        lock(tag, True)
    air = L.lut(lambda i_, n: n in ('air', 'cave_air', 'void_air'))
    try:
        for (a, b), fl in sorted(by.items()):
            f = L.AR/f'r.{a}.{b}.mca'; raw = f.read_bytes(); patches = {}
            ch = collections.defaultdict(list)
            for x in fl: ch[((x['z'] & 511) >> 4)*32+((x['x'] & 511) >> 4)].append(x)
            for i, cl in ch.items():
                pl = io.payload(raw, i)
                if pl is None:
                    res['건너뜀'] += [dict(x, 이유='청크 없음') for x in cl]; continue
                name, root = io.parse(pl); v = io.chunk_volume(root); new = v.copy(); d_ = np.zeros(v.shape, bool)
                for x in cl:
                    yy, zz, xx = x['y']+64, x['z'] & 15, x['x'] & 15; cur = v[yy, zz, xx]; tgt = parse_state(x['후'])
                    if cur == tgt: res['같음이미'] += 1; continue
                    if cur != parse_state(x['전']):
                        res['건너뜀'].append(dict(x, 지금=io.REG.keys[cur])); continue
                    new[yy, zz, xx] = tgt; d_[yy, zz, xx] = True
                if not d_.any(): continue
                res['씀'] += int(d_.sum()); res['청크'] += 1
                if mode != '쓰기': continue
                for t in ('fluid_ticks', 'block_ticks'):
                    if t in root:
                        et, arr = root[t][1]; root[t] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
                if 'block_entities' in root:
                    et, arr = root['block_entities'][1]; root['block_entities'] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
                io.store_volume(root, new, v)
                air = L.lut(lambda i_, n: n in ('air', 'cave_air', 'void_air'))      # 새 블록 등록 뒤에 다시 만듦(앞에서 만들면 표가 짧아 IndexError)
                na = ~air[new]; t_ = 384-np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
                hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
                for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
                for s in root['sections'][1][1]:
                    for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
                root['isLightOn'] = (1, b'\x00')
                patches[i] = io.serialize(name, root)
            if patches and mode == '쓰기':
                io.write_region(f, raw, patches); log('씀', f.name, '청크', len(patches))
        if mode == '쓰기':
            ok = bad = 0; skipped = {(s['x'], s['y'], s['z']) for s in res['건너뜀']}
            for (a, b), fl in sorted(by.items()):
                raw = (L.AR/f'r.{a}.{b}.mca').read_bytes(); cache = {}
                for x in fl:
                    if (x['x'], x['y'], x['z']) in skipped: continue
                    i = ((x['z'] & 511) >> 4)*32+((x['x'] & 511) >> 4)
                    if i not in cache:
                        pl = io.payload(raw, i); cache[i] = io.chunk_volume(io.parse(pl)[1]) if pl else None
                    v = cache[i]
                    if v is None: continue
                    if v[x['y']+64, x['z'] & 15, x['x'] & 15] == parse_state(x['후']): ok += 1
                    else: bad += 1
            res['다시읽기_후일치'] = ok; res['다시읽기_불일치'] = bad
    finally:
        if mode == '쓰기': lock(tag, False)
    res['건너뜀_수'] = len(res['건너뜀']); res['건너뜀'] = res['건너뜀'][:200]
    out = (WS/f'QA/16-0/{tag}_write.json') if mode == '쓰기' else (HERE/f'{tag}_보기.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    log(json.dumps({k: v for k, v in res.items() if k != '건너뜀'}, ensure_ascii=False))
    return res
