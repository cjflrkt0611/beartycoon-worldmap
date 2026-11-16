"""06-6 적용 마지막 단계: 묶음 실행(06-6_적용.py grp=i/n write)이 남긴 넘침(묶음 밖 청크 변경: 나무 옮김·잎 정리·고원 선반·물 막기)을
그 리전에 붙인다. 붙이는 조건: 지금 칸 = 백업 값(그 리전 묶음이 안 건드림)이면 새 값, 지금 칸이 공기·풀이고 새 값이 공기가 아니면 새 값(옮긴 나무 놓기), 나머지는 건너뜀(충돌로 셈).
이어서 06-6_적용MOD(묶음 합), 06-6_적용_기록.json(묶음 합), 산출물/06-6_변경리전.txt, QA/06-6_저장해시.txt.
실행: python -I Source/06-6_넘침.py N(묶음 수)"""
import sys, json, time, hashlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, gint
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-6'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
YB0, YB1 = 0, 320
N = int(sys.argv[1])
BJ = json.loads((QA/'06-6_백업.json').read_text(encoding='utf8'))['리전']
allsp = {}
for gi in range(N):
    f = ED/f'06-6_넘침_g{gi}.npz'
    Z = np.load(f)
    keys = list(Z['keys'])
    gid = np.array([REG.get(k.split('[')[0], **(dict(p.split('=') for p in k[k.index('[')+1:-1].split(',')) if '[' in k else {})) for k in keys], np.int32)
    for cx, cz, ix, o, n in zip(Z['cx'], Z['cz'], Z['idx'], Z['old'], Z['new']):
        allsp.setdefault((int(cx), int(cz)), []).append((int(ix), int(gid[o]), int(gid[n]), gi))
byreg = {}
for (cx, cz), lst in allsp.items(): byreg.setdefault(f'r.{cx//32}.{cz//32}.mca', {})[(cx, cz)] = lst
ST = dict(넘침칸=sum(len(v) for v in allsp.values()), 붙임=0, 같음=0, 충돌건너뜀=0, 리전={})
names = REG.names
for rn, chs in sorted(byreg.items()):
    if rn not in BJ: raise SystemExit(f'백업 밖 리전 {rn}')
    raw = (REGION/rn).read_bytes(); patches = {}; nb = 0
    for (cx, cz), lst in chs.items():
        i = 32*(cz % 32)+cx % 32
        pl = payload(raw, i)
        if pl is None: continue
        name, root = parse(pl)
        v = chunk_volume(root); nv = v.copy(); band = nv[YB0+64:YB1+64].reshape(-1)
        for ix, o, n, gi in lst:
            cur = int(band[ix]); cn = names[cur]
            if cur == n: ST['같음'] += 1
            elif cur == o or ((cn.endswith('air') or cn in ('short_grass', 'tall_grass', 'fern', 'snow')) and not names[n].endswith('air')):
                band[ix] = n; ST['붙임'] += 1
            else: ST['충돌건너뜀'] += 1
        nv[YB0+64:YB1+64] = band.reshape(YB1-YB0, 16, 16)
        delta = nv != v
        if not delta.any(): continue
        for tag in ('fluid_ticks', 'block_ticks', 'block_entities'):
            if tag in root:
                et, arr = root[tag][1]
                root[tag] = (9, (et, [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]))
        store_volume(root, nv, v)
        nonair = ~np.array([a.endswith('air') for a in names])[nv]
        t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, pack_heightmap(t_))
        for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
        patches[i] = serialize(name, root); nb += int(delta.sum())
    if patches: write_region(REGION/rn, raw, patches)
    ST['리전'][rn] = dict(청크=len(patches), 칸=nb)
    print(rn, ST['리전'][rn], flush=True)
MOD = None; REC = {}
for gi in range(N):
    m = np.load(ED/f'06-6_적용MOD_g{gi}.npy'); MOD = m if MOD is None else (MOD | m)
    REC[f'g{gi}'] = json.loads((QA/f'06-6_적용_기록_g{gi}.json').read_text(encoding='utf8'))
np.save(ED/'06-6_적용MOD.npy', MOD)
chg = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
(OUTD/'06-6_변경리전.txt').write_text(''.join(r+'\n' for r in chg), encoding='utf8')
lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
(QA/'06-6_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
mt = {rn: time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime)) for rn in chg}
def summ(key):
    out = {}
    for r in REC.values():
        for k, v in r.get(key, {}).items():
            if isinstance(v, (int, float)): out[k] = out.get(k, 0)+v
    return out
tot = dict(넘침=ST, 변경리전=chg, 저장시각=mt, 열=summ('열'), 윗면만=summ('윗면만'), 고원면=summ('고원면'), 눈=summ('눈'), 물=summ('물'),
           나무=dict(옮김=sum(len(r['나무']['옮김']) for r in REC.values()), **{k: sum(r['나무'][k] for r in REC.values()) for k in ('옮긴칸', '옮김_못놓은칸', '밑동연장', '뜬잎정리', '대상밑동열')}),
           처마건너뜀=sum(r['처마건너뜀'] for r in REC.values()), 묶음=REC)
(QA/'06-6_적용_기록.json').write_text(json.dumps(tot, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print('끝', {k: v for k, v in ST.items() if k != '리전'}, '바뀐 리전', len(chg))
