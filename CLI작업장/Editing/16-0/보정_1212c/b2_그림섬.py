import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
ims = []
ONLY = len(sys.argv) > 1
for t, x, y, z, a, p in (('붉은 바위 언덕', 5703, 82, 2958, 143, 0), ('마른 못', 4233, 94, 2199, -54, 5), ('고원 남쪽 트인 들', 4571, 73, 2457, -90, 0), ('사막 동쪽 숲', 5690, 84, 2700, 180, 5), ('메운 밑동(쌍둥이 동쪽)', 1941, 74, 3530, 0, 12), ('메운 밑동(엘프 남쪽)', 1061, 67, 4063, 180, 12))[:0 if ONLY else None]:
    V, o = box(L.AR, x-200, z-200, min(5999, x+200), z+200)
    h = y
    while N[V[h+65, z-o[1], x-o[0]]] not in ('air', 'cave_air'): h += 1
    ims.append(label(eye(V, o, (x+.5, h+1.62, z+.5), a, p, far=190), f'{t}  x{x} y{h} z{z}'))
if not ONLY: grid(ims, 2).save(PRE/'쓴뒤1212c_눈높이.png')
# 섬 나무 밑동
for k in ('아칼라', '멜레멜레', '포니'):
    f = [E16/f'섬나무/나무_{k}.json']; print(k, [q.name for q in f][:5])
    for q in f[:1]:
        j = json.load(open(q, encoding='utf8')); j = j.get('나무', j) if isinstance(j, dict) else j
        if not (isinstance(j, list) and j and 'x' in j[0]): print('형식', str(j)[:200]); continue
        n = m = 0; ex = []
        for t in j:
            x, z = t['x'], t['z']; V, o = box(L.AR, x-4, z-4, x+4, z+4); V = V[:, z-4-o[1]:z+5-o[1], x-4-o[0]:x+5-o[0]]
            s = lut(lambda a: a in ('air','cave_air','water','vine') or a in PLANT or a.endswith(('_leaves','_log','_wood','_fence','carpet','_tulip'))); h = 383-int(np.argmax(~s[V[:, 4, 4]][::-1])); W = lut(lambda a: a.endswith(('_log','_wood')))[V]; solid = (kinds(V) == 1) & ~lut(lambda a: a.endswith('_leaves'))[V]; c = int((W[h+1] & ~solid[h]).sum())
            if c: n += 1; m += c; ex.append((c, x, h-63, z))
        print(k, '나무', len(j), '뜬 밑동 나무', n, '칸', m, sorted(ex, reverse=True)[:3])
