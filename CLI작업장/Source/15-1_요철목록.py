"""15-1 E4 1칸 구멍·돌출, E5 잔디 위 반점 → 고칠 칸 목록(읽기만).
python -I -X utf8 15-1_요철목록.py <태그> <출력.json> [E4,E5]
- 구멍: 지면 y 위를 목표 높이 t 까지 메움(맨 위 = 그 칸 지표 블록, 사이 = 흙(잔디류면)·같은 재질). 메운 칸의 풀은 덮이고, 그 위 키 큰 풀 윗동은 걷음. 눈 덮개는 새 지면 위로.
- 돌출: t+1..y 를 비우고 t 칸을 그 칸 지표 블록으로. 위의 풀·꽃·눈은 걷거나 새 지면 위로.
- 반점: 지표 칸을 잔디로(위가 공기·풀일 때만)."""
import os, sys, json, collections, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import scan151, b31_io as io, b94_lib as L
WS = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
tag, outp = sys.argv[1], sys.argv[2]; which = sys.argv[3].split(',') if len(sys.argv) > 3 else ['E4', 'E5']
items = []
if 'E4' in which: items += [('E4', e) for e in json.load(open(WS/f'QA/15-1/전체_{tag}_E4.json', encoding='utf8'))]
if 'E5' in which:
    for e in json.load(open(WS/f'QA/15-1/전체_{tag}_E5.json', encoding='utf8')):
        for (x, z, y) in e['칸']: items.append(('E5', dict(x=x, z=z, y=y)))
by = collections.defaultdict(list)
for k, e in items: by[(e['x'] >> 6, e['z'] >> 6)].append((k, e))
cells = {}; cnt = collections.Counter(); skip = collections.Counter()
SOILY = ('grass_block', 'podzol', 'mycelium', 'dirt_path')
for (bx, bz), es in sorted(by.items()):
    x0 = bx*64-16; z0 = bz*64-16; w = 96
    V, B, have = scan151.load(str(L.AR), x0, z0, w)
    T = scan151.tables(); keys = io.REG.keys; nm = io.REG.names; air = T['air'][V]
    def put(x, y, z, new, why):
        k = (x, y, z); cur = keys[V[y+64, z-z0, x-x0]]
        if cur.split('[')[0] == new.split('[')[0] and '[' not in new: return
        if cur == new: return
        cells[k] = dict(x=x, y=y, z=z, 전=cur, 후=new, 왜=why)
    for kind, e in es:
        x, z = e['x'], e['z']; lx, lz = x-x0, z-z0; col = V[:, lz, lx]
        g = T['ground'][col] & ~T['art'][col]
        if not g.any(): skip['지면 없음'] += 1; continue
        hy = int(383-np.argmax(g[::-1])); y = hy-64
        if y != e['y']: skip['높이 바뀜'] += 1; continue
        topk = keys[col[hy]]; topn = nm[col[hy]]
        above = [nm[col[hy+i]] for i in (1, 2, 3)]
        snowcap = above[0] == 'snow'
        if kind == 'E5':
            if not (T['air'][col[hy+1]] or T['plant'][col[hy+1]]) or snowcap: skip['반점 위 막힘'] += 1; continue
            put(x, y, z, 'minecraft:grass_block[snowy=false]', 'E5 반점→잔디'); cnt['E5칸'] += 1
            # 둘레 잔디의 풀 덮개 비율·종류를 떠서 같은 비율로 심는다(QUALITY 맨 잔디 띠 방지, LESSONS C46)
            if T['air'][col[hy+1]]:
                pl = []; tot = 0
                for dz in range(-3, 4):
                    for dx in range(-3, 4):
                        cc = V[:, min(w-1, max(0, lz+dz)), min(w-1, max(0, lx+dx))]; gg = T['ground'][cc] & ~T['art'][cc]
                        if not gg.any(): continue
                        h2 = int(383-np.argmax(gg[::-1]))
                        if nm[cc[h2]] != 'grass_block': continue
                        tot += 1
                        if T['plant'][cc[h2+1]] and nm[cc[h2+1]] not in ('snow',) and 'half=upper' not in keys[cc[h2+2]] and 'half=lower' not in keys[cc[h2+1]]: pl.append(keys[cc[h2+1]])
                if tot and pl and ((x*7349+z*1931) % 1000)/1000 < len(pl)/tot:
                    put(x, y+1, z, collections.Counter(pl).most_common(1)[0][0], 'E5 풀 덮개')
            continue
        t = e['목표']
        if kind == 'E4' and e['종류'] == '구멍':
            if not (y+1 <= t <= y+2): skip['목표 범위 밖'] += 1; continue
            mid = 'minecraft:dirt' if topn in SOILY else topk
            for yy in range(y+1, t+1):
                if not (T['air'][col[yy+64]] or T['plant'][col[yy+64]] or T['snow'][col[yy+64]]): break
                put(x, yy, z, topk if yy == t else mid, 'E4 구멍 메움')
            if topn in SOILY: put(x, y, z, 'minecraft:dirt', 'E4 구멍 메움(묻힌 잔디→흙)')
            for yy in range(t+1, t+3):
                n_ = nm[col[yy+64]]
                if T['plant'][col[yy+64]] and n_ != 'snow' and keys[col[yy+64]].find('half=upper') >= 0: put(x, yy, z, 'minecraft:air', 'E4 키 큰 풀 윗동')
            if snowcap and T['air'][col[t+1+64]]: put(x, t+1, z, keys[col[hy+1]], 'E4 눈 덮개 옮김')
            cnt['E4 구멍'] += 1
        elif kind == 'E4':
            if not (y-2 <= t <= y-1): skip['목표 범위 밖'] += 1; continue
            for yy in range(t+1, y+1): put(x, yy, z, 'minecraft:air', 'E4 돌출 깎음')
            for yy in range(y+1, y+4):
                if T['plant'][col[yy+64]] or T['snow'][col[yy+64]]: put(x, yy, z, 'minecraft:air', 'E4 돌출 위 풀')
            put(x, t, z, topk, 'E4 돌출 깎음(새 지표)')
            if snowcap: put(x, t+1, z, keys[col[hy+1]], 'E4 눈 덮개 옮김')
            cnt['E4 돌출'] += 1
json.dump({'칸': list(cells.values())}, open(outp, 'w', encoding='utf8'), ensure_ascii=False)
print(dict(cnt), '건너뜀', dict(skip), '칸', len(cells), collections.Counter(c['왜'] for c in cells.values()))
