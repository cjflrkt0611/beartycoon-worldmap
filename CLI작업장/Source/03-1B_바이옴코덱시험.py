"""8차: 바이옴 코덱 왕복 시험 + 핵심층·산계·툰드라 현재 바이옴 조사. 월드는 읽기만 한다(백업 원본 우선).
 1) 원래 팔레트 순서로 다시 묶으면 data 바이트가 원본과 똑같은가(비트 규약 확인)
 2) 풀기 → 묶기(새 순서) → 풀기 = 같은 값인가
 3) 일부 칸을 바꿔 store_biomes → serialize → parse → chunk_biomes 가 바꾼 값과 같은가, 나머지 섹션 바이트는 그대로인가
출력: QA/03-1B_바이옴코덱시험.json
실행: python -I Source/03-1B_바이옴코덱시험.py"""
import sys, json, copy
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/03-1'
own = np.load(WS/'참고/01_owner_W05.npz')['mask']
R = dict(섹션=0, 원순서바이트같음=0, 원순서바이트다름=0, 왕복값같음=0, 왕복값다름=0, 단일팔레트섹션=0, 비트별={}, 쓰기시험=[])
AREA = {}
rng = np.random.default_rng(1)
for rname in ('r.9.1.mca', 'r.10.1.mca', 'r.9.2.mca', 'r.10.2.mca', 'r.8.1.mca', 'r.9.0.mca', 'r.8.0.mca', 'r.10.3.mca'):
    p = BK/rname if (BK/rname).exists() else REGION/rname
    raw = p.read_bytes()
    for i in range(0, 1024, 7):
        b = payload(raw, i)
        if b is None: continue
        _, root = parse(b)
        cx, cz = gint(root, 'xPos'), gint(root, 'zPos')
        for s in root['sections'][1][1]:
            if 'biomes' not in s: continue
            bc = s['biomes'][1]; R['섹션'] += 1
            vals = unpack_biomes(bc)
            pal = [BIO.get(x) for x in bc['palette'][1][1]]
            if len(pal) == 1: R['단일팔레트섹션'] += 1
            bits = max(1, int(np.ceil(np.log2(len(pal))))) if len(pal) > 1 else 0
            R['비트별'][str(bits)] = R['비트별'].get(str(bits), 0)+1
            again = pack_biomes(vals, pal)
            same = (len(pal) == 1 and 'data' not in again) or ('data' in bc and again.get('data', (0, b''))[1] == bc['data'][1])
            R['원순서바이트같음' if same else '원순서바이트다름'] += 1
            rt = unpack_biomes(pack_biomes(vals))
            R['왕복값같음' if (rt == vals).all() else '왕복값다름'] += 1
        # 지면 근처 바이옴 집계(구역별)
        v = chunk_volume(root); bio = chunk_biomes(root)
        names = REG.names
        solid = np.array([not (n.endswith('air') or n in ('water', 'snow', 'short_grass', 'fern') or 'leaves' in n or n.endswith('_log')) for n in names])[v]
        g = np.where(solid.any(0), 383-np.argmax(solid[::-1], 0), 0)
        for lz in range(0, 16, 4):
            for lx in range(0, 16, 4):
                y = int(g[lz, lx]); n = y//16; k = ((y % 16)//4)*16+(lz//4)*4+lx//4
                X, Z = cx*16+lx, cz*16+lz
                area = '툰드라(owner4)' if own[Z, X] == 4 else ('바람(owner5)' if own[Z, X] == 5 else ('핵심층(owner0)' if own[Z, X] == 0 else f'owner{own[Z, X]}'))
                nm = BIO.names[bio[n, k]] if bio[n, k] >= 0 else '없음'
                AREA.setdefault(area, {}); AREA[area][nm] = AREA[area].get(nm, 0)+1
        # 쓰기 시험(청크 몇 개)
        if len(R['쓰기시험']) < 12 and i % 5 == 0:
            root2 = copy.deepcopy(root); old = chunk_biomes(root2); new = old.copy()
            secs = [n for n in range(24) if old[n, 0] >= 0]
            for n in secs[-6:]:
                m = rng.random(64) < 0.4
                new[n][m] = BIO.get('snowy_taiga' if n % 2 else 'frozen_peaks')
            nch = store_biomes(root2, new, old)
            _, root3 = parse(serialize('', root2))
            back = chunk_biomes(root3)
            # 블록·다른 섹션 그대로?
            same_blocks = (chunk_volume(root3) == v).all()
            untouched = all(serialize('', {'s': (10, s3)}) == serialize('', {'s': (10, s0)}) for n, (s3, s0) in enumerate(zip(root3['sections'][1][1], root['sections'][1][1]))
                            if (struct.unpack('>b', s0['Y'][1])[0]+4) not in secs[-6:])
            R['쓰기시험'].append(dict(청크=[cx, cz], 바꾼섹션=nch, 다시읽은값같음=bool((back == new).all()), 블록같음=bool(same_blocks), 안바꾼섹션바이트같음=bool(untouched)))
R['지면바이옴_구역별'] = {a: dict(sorted(d.items(), key=lambda t: -t[1])) for a, d in AREA.items()}
R['판정'] = 'PASS' if R['원순서바이트다름'] == 0 and R['왕복값다름'] == 0 and all(t['다시읽은값같음'] and t['블록같음'] and t['안바꾼섹션바이트같음'] for t in R['쓰기시험']) else 'FAIL'
(WS/'QA/03-1B_바이옴코덱시험.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(R, ensure_ascii=False)[:3000])
