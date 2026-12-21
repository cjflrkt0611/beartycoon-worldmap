"""22-2 검토 2: (8) 백업 대 지금 세계 칸 비교, 블록 엔티티, 둘레 글자 지도, 절벽 거리."""
import sys, json, math, collections, struct, os
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io, scan151
QA = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\22-2')
BK = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\15-1\22-2_소품_전\region')
OUT = Path(__file__).parent
nm = lambda s: s.split('[')[0].split(':')[-1]
lst = json.load(open(QA/'소품전체.json', encoding='utf8'))
listed = {(e['x'], e['y'], e['z']) for e in lst}
mode = sys.argv[1]

if mode == 'diff':
    found = set(); bediff = []; nchunk = 0; extra_nbt = collections.Counter()
    BEN = ('chest', 'barrel', 'campfire')
    for f in sorted(BK.glob('*.mca')):
        a = f.read_bytes(); b = (L.AR/f.name).read_bytes()
        rx, rz = map(int, f.name.split('.')[1:3])
        for i in range(1024):
            pa, pb = io.payload(a, i), io.payload(b, i)
            if pa == pb: continue
            nchunk += 1
            if pa is None or pb is None: extra_nbt['청크없음'] += 1; continue
            ra, rb = io.parse(pa)[1], io.parse(pb)[1]
            va, vb = io.chunk_volume(ra), io.chunk_volume(rb)
            cx, cz = rx * 32 + i % 32, rz * 32 + i // 32
            for (y, z, x) in np.argwhere(va != vb):
                found.add((cx * 16 + int(x), int(y) - 64, cz * 16 + int(z)))
            for k in set(ra) | set(rb):
                if k in ('sections', 'Heightmaps', 'block_entities', 'LastUpdate', 'InhabitedTime', 'isLightOn', 'block_ticks', 'fluid_ticks', 'PostProcessing', 'Status'): continue
                if ra.get(k) != rb.get(k): extra_nbt[k] += 1
            # 블록 엔티티: 바뀐 칸 중 상자·통·모닥불 자리에 있는지
            bes = {}
            for c in (rb.get('block_entities', (9, (10, [])))[1][1] or []):
                bes[(io.gint(c, 'x'), io.gint(c, 'y'), io.gint(c, 'z'))] = c['id'][1]
            for (y, z, x) in np.argwhere(va != vb):
                n = io.REG.names[vb[y, z, x]]
                if n in BEN:
                    p = (cx * 16 + int(x), int(y) - 64, cz * 16 + int(z))
                    bediff.append((p, n, bes.get(p)))
            if ra.get('block_ticks') != rb.get('block_ticks') or ra.get('fluid_ticks') != rb.get('fluid_ticks'): extra_nbt['틱'] += 1
    out = dict(바뀐청크=nchunk, 바뀐칸=len(found), 목록=len(listed), 목록밖=sorted(found - listed)[:50], 목록밖수=len(found - listed),
               목록인데안바뀜=sorted(listed - found)[:50], 목록인데안바뀜수=len(listed - found), 기타NBT=dict(extra_nbt),
               블록엔티티=[(list(p), n, b) for p, n, b in bediff])
    json.dump(out, open(OUT/'검토2_diff.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print({k: (v if not isinstance(v, list) else len(v)) for k, v in out.items()})

if mode == 'map':
    # 인자: x z r y  → 위에서 본 맨 위 블록 글자 지도(소품 칸 * 표시)
    cx, cz, r = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    V, (ox, oz) = L.read_box(cx - r, cz - r, cx + r, cz + r); T = scan151.tables(); K = io.REG.keys
    sol = ~(T['air'] | T['plant'] | T['leaf'])
    ab = {}
    for z in range(cz - r, cz + r + 1):
        row = []
        for x in range(cx - r, cx + r + 1):
            col = V[:, z - oz, x - ox]; s = sol[col]
            t = 383 - int(np.argmax(s[::-1])); n = io.REG.names[col[t]]
            if n not in ab: ab[n] = chr(ord('a') + len(ab)) if len(ab) < 26 else chr(ord('A') + len(ab) - 26)
            ch = ab[n]
            if any((x, y, z) in listed for y in range(t - 70, t + 2)): ch = ch.upper() if ch.islower() else ch
            row.append(f'{ch}{t-64:>4}' if '--y' in sys.argv else ch)
        print(f'{z:5} ' + ''.join(row))
    print('      ' + ''.join(str((cx - r + i) % 10) for i in range(2 * r + 1)))
    print({v: k for k, v in ab.items()})

if mode == 'cliff':
    out = []
    for v in ['로비', '사막', '바람천막', '바람유목', '스팀', '설원']:
        sm = json.load(open(QA/f'{v}_요약.json', encoding='utf8'))
        for p in sm['놓음']:
            V, (ox, oz) = L.read_box(p['x'] - 12, p['z'] - 12, p['x'] + 12, p['z'] + 12); T = scan151.tables()
            sol = ~(T['air'] | T['plant'] | T['leaf'] | T['fluid'])
            best = 99; at = None; fl = 0
            for z in range(p['z'] - 10, p['z'] + 11):
                for x in range(p['x'] - 10, p['x'] + 11):
                    col = V[:, z - oz, x - ox]; s = sol[col]; t = 383 - int(np.argmax(s[::-1])) - 64
                    if T['fluid'][col[t + 65]]: fl += 1
                    if t <= p['y'] - 1 - 4:
                        d = math.hypot(x - p['x'], z - p['z'])
                        if d < best: best, at = d, (x, t, z)
            # 마을 건물(인공 블록) 가장 가까운 거리
            out.append((v, p['소품'], p['x'], p['y'], p['z'], '4칸이상낮은곳까지', round(best, 1), at, '물열', fl))
            print(out[-1])
    json.dump(out, open(OUT/'검토2_cliff.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
