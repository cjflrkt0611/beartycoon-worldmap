"""목록에서 땅이 비워지는(후가 공기·물·풀) 칸 바로 위가 원목·잎이면 센다(쓰기 전 확인, 읽기만)."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
C = json.load(open(sys.argv[1], encoding='utf8'))['칸']; keys = {(c['x'], c['y'], c['z']) for c in C}
by = collections.defaultdict(list)
for c in C: by[(c['x'] >> 9, c['z'] >> 9)].append(c)
bad = []; n_open = 0
for (a, b), fl in by.items():
    raw = (L.AR/f'r.{a}.{b}.mca').read_bytes(); cache = {}
    for c in fl:
        h = c['후'].split('[')[0].replace('minecraft:', '')
        if h not in ('air', 'water', 'short_grass', 'tall_grass', 'fern'): continue
        n_open += 1
        if (c['x'], c['y'] + 1, c['z']) in keys: continue
        i = ((c['z'] & 511) >> 4) * 32 + ((c['x'] & 511) >> 4)
        if i not in cache: cache[i] = io.chunk_volume(io.parse(io.payload(raw, i))[1])
        up = io.REG.names[cache[i][c['y'] + 65, c['z'] & 15, c['x'] & 15]]
        if up.endswith(('_log', '_wood', '_leaves')): bad.append((c['x'], c['y'], c['z'], up))
print(json.dumps(dict(비워지는칸=n_open, 위가나무=len(bad), 예=bad[:10]), ensure_ascii=False))
