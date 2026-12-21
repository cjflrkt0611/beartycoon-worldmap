"""15-1 정본 칸 고치기 공용 도구. 고칠 칸 목록(json)을 정본에 쓴다.
python -I -X utf8 15-1_고침.py <목록.json> <항목이름> [plan|write]
목록: [{"x":..,"y":..,"z":..,"전":"블록 상태 문자열 또는 이름(속성 무시) 또는 *","후":"minecraft:stone 또는 stone[axis=y]"}, ...]
순서(write): 게임 꺼짐 확인 → handoff/교신/세계잠금.md 에 한 줄 → 바뀔 리전을 CLI작업장/백업/15-1/<항목>_전/region 에 복사(이미 있으면 그대로)
→ 리전마다 전 블록 대조(다르면 그 칸 건너뜀·기록) → 쓰기(바뀐 청크만, 빛·높이지도는 게임이 다시 계산) → 다시 읽어 후 블록 일치 셈 → 잠금 줄 지움.
결과: CLI작업장/QA/15-1/<항목>_<plan|write>.json"""
import os, sys, json, shutil, subprocess, time, pathlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import b31_io as io
import b94_lib as L
ROOT = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
LOCK = ROOT/'handoff/교신/세계잠금.md'

def game_on():
    return b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower()

def parse_state(s):
    s = s.strip()
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); props = dict(kv.split('=') for kv in pr.split(',') if kv)
    else:
        nm, props = s, {}
    return io.REG.get(nm, **props)

def short(i): return io.REG.keys[i].split(':', 1)[-1]

def match(cur, want):
    if want in ('*', None): return True
    k = io.REG.keys[cur]; w = want if ':' in want.split('[')[0] else 'minecraft:'+want
    if '[' in w: return k == w
    return k.split('[')[0] == w

def lock(tag, on):
    txt = LOCK.read_text(encoding='utf8'); line = f'| BearTycoon_W07_건축배치 | Max 15-1 밤샘 | {time.strftime("%m-%d %H:%M")} | {tag} |'
    if on:
        LOCK.write_text(txt.rstrip('\n')+'\n'+line+'\n', encoding='utf8')
    else:
        LOCK.write_text('\n'.join(l for l in txt.splitlines() if f'| {tag} |' not in l or 'Max 15-1' not in l)+'\n', encoding='utf8')

BEID = {'chest': 'chest', 'trapped_chest': 'trapped_chest', 'barrel': 'barrel', 'furnace': 'furnace', 'smoker': 'smoker', 'blast_furnace': 'blast_furnace',
        'campfire': 'campfire', 'soul_campfire': 'campfire', 'bell': 'bell', 'lectern': 'lectern', 'bee_nest': 'beehive', 'beehive': 'beehive',
        'brewing_stand': 'brewing_stand', 'decorated_pot': 'decorated_pot', 'chiseled_bookshelf': 'chiseled_bookshelf', 'skeleton_skull': 'skull'}


def be_new(x):
    """후 블록이 블록 엔티티를 가지면 빈 블록 엔티티(게임이 나머지를 채움). 침대·현수막·표지판은 이름 끝으로."""
    import struct
    nm = x['후'].split('[')[0].split(':')[-1]
    bid = BEID.get(nm)          # 26.2: 침대는 블록 엔티티 이름 'bed'가 없음(서버 시험 오류) → 만들지 않음
    if not bid: return None
    I4 = lambda n: (3, struct.pack('>i', int(n)))
    e = {'id': (8, 'minecraft:' + bid), 'x': I4(x['x']), 'y': I4(x['y']), 'z': I4(x['z']), 'keepPacked': (1, b'\x00')}
    if bid in ('chest', 'barrel', 'trapped_chest'): e['Items'] = (9, (10, []))
    return e


def apply(fixes, tag, mode, log=print):
    air = None
    by = collections.defaultdict(list)
    for f in fixes: by[(f['x'] >> 9, f['z'] >> 9)].append(f)
    res = dict(항목=tag, 모드=mode, 칸=len(fixes), 리전=sorted(f'r.{a}.{b}.mca' for a, b in by), 다름=[], 씀=0, 같음이미=0, 청크=0)
    if mode == 'write':
        if game_on(): sys.exit('게임이 켜져 있어 쓰지 않음')
        bk = WS/f'백업/15-1/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
        for a, b in by:
            fn = f'r.{a}.{b}.mca'
            if not (bk/fn).exists(): shutil.copy2(L.AR/fn, bk/fn)
        n_bk = len(list(bk.glob('*.mca')))
        if n_bk < len(by): sys.exit(f'백업 개수 부족 {n_bk}<{len(by)}')
        res['백업'] = str(bk)
        lock(tag, True)
    try:
        for (a, b), fl in sorted(by.items()):
            f = L.AR/f'r.{a}.{b}.mca'; raw = f.read_bytes(); patches = {}
            ch = collections.defaultdict(list)
            for x in fl: ch[((x['z'] & 511) >> 4)*32+((x['x'] & 511) >> 4)].append(x)
            for i, cl in ch.items():
                pl = io.payload(raw, i)
                if pl is None:
                    res['다름'] += [dict(x, 이유='청크 없음') for x in cl]; continue
                name, root = io.parse(pl); v = io.chunk_volume(root); new = v.copy(); d_ = np.zeros(v.shape, bool)
                for x in cl:
                    yy, zz, xx = x['y']+64, x['z'] & 15, x['x'] & 15; cur = v[yy, zz, xx]; tgt = parse_state(x['후'])
                    if cur == tgt: res['같음이미'] += 1; continue
                    if not match(cur, x.get('전', '*')):
                        res['다름'].append(dict(x, 지금=io.REG.keys[cur])); continue
                    new[yy, zz, xx] = tgt; d_[yy, zz, xx] = True
                if not d_.any(): continue
                res['씀'] += int(d_.sum()); res['청크'] += 1
                if mode != 'write': continue
                for t in ('fluid_ticks', 'block_ticks'):
                    if t in root:
                        et, arr = root[t][1]; root[t] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
                if 'block_entities' in root:
                    et, arr = root['block_entities'][1]; root['block_entities'] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
                nbe = [be_new(x) for x in cl if d_[x['y']+64, x['z'] & 15, x['x'] & 15] and be_new(x)]     # 22-0: 새로 놓는 상자·통·침대 등은 빈 블록 엔티티를 함께
                if nbe:
                    et, arr = root['block_entities'][1] if 'block_entities' in root else (10, [])
                    root['block_entities'] = (9, (10, list(arr) + nbe)); res['블록엔티티_새로'] = res.get('블록엔티티_새로', 0) + len(nbe)
                io.store_volume(root, new, v)
                air = L.lut(lambda i_, n: n in ('air', 'cave_air', 'void_air'))
                na = ~air[new]; t_ = 384-np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
                hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
                for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
                for s in root['sections'][1][1]:
                    for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
                root['isLightOn'] = (1, b'\x00')
                patches[i] = io.serialize(name, root)
            if patches and mode == 'write':
                io.write_region(f, raw, patches); log('씀', f.name, '청크', len(patches))
        if mode == 'write':      # 다시 읽어 확인
            ok = bad = 0
            for (a, b), fl in sorted(by.items()):
                raw = (L.AR/f'r.{a}.{b}.mca').read_bytes(); cache = {}
                for x in fl:
                    i = ((x['z'] & 511) >> 4)*32+((x['x'] & 511) >> 4)
                    if i not in cache:
                        pl = io.payload(raw, i); cache[i] = io.chunk_volume(io.parse(pl)[1]) if pl else None
                    v = cache[i]
                    if v is None: continue
                    if v[x['y']+64, x['z'] & 15, x['x'] & 15] == parse_state(x['후']): ok += 1
                    else: bad += 1
            res['다시읽기_후일치'] = ok; res['다시읽기_불일치'] = bad
    finally:
        if mode == 'write': lock(tag, False)
    res['다름_수'] = len(res['다름']); res['다름'] = res['다름'][:200]
    out = WS/f'QA/15-1/{tag}_{mode}.json'; out.parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    log(json.dumps({k: v for k, v in res.items() if k != '다름'}, ensure_ascii=False))
    return res

if __name__ == '__main__':
    fixes = json.load(open(sys.argv[1], encoding='utf8')); tag = sys.argv[2]; mode = sys.argv[3] if len(sys.argv) > 3 else 'plan'
    if isinstance(fixes, dict): fixes = fixes['칸']
    apply(fixes, tag, mode)
