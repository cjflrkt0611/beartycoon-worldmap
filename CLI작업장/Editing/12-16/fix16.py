"""12-16 사다리 잇기: 사다리가 바닥 구멍 밑에서 끝나 위층에 못 올라서는 설계도에서, 구멍 칸에 사다리만 이어 넣는다(다른 칸 변경 없음).
망루 1·2 는 2×2 구멍의 사다리 아닌 절반을 바닥 판자로 메워 떨어질 구멍을 사다리 칸만 남긴다.
python -I -X utf8 fix16.py plan            : 무엇을 고칠지만 보여 줌(쓰지 않음)
python -I -X utf8 fix16.py write key...    : 직전 판을 CLI작업장/백업/12-16/설계도_직전/ 에 복사한 뒤 게임 설계도 폴더의 해당 .schem 을 새로 씀"""
import sys, os, json, shutil
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import reach16 as RC
from reach16 import *  # noqa (lib7: Schem, SCH, diff ...)
from schemlib import FULL
BK = os.path.join(os.path.dirname(os.path.dirname(H)), '백업', '12-16', '설계도_직전')
MODE = sys.argv[1]
BACK = {'south': (0, -1), 'north': (0, 1), 'east': (-1, 0), 'west': (1, 0)}   # 사다리가 붙은 받침 쪽


def plan(key, src=None):
    S = Schem(src or os.path.join(SCH, key + '.schem'))
    B = S.blocks()
    r0 = RC.analyse(B)
    g = B.get
    adds, fills, skip = [], [], []

    def stand(x, y, z):
        if not (RC.passable(g((x, y, z))) and RC.passable(g((x, y + 1, z)))):
            return False
        b = g((x, y - 1, z))
        return b is not None and not RC.passable(b)
    for l in r0['사다리']:
        if l['길이'] < 3 or l['꼭대기에서 나갈 자리']:
            continue
        x, _, z = l['자리']; top = l['꼭대기']
        st_ = g((x, top, z)); f = st_.split('facing=')[1].split(',')[0].split(']')[0]
        bx, bz = BACK[f]
        done = None
        for k in (1, 2, 3):
            ys = list(range(top + 1, top + k + 1))
            if any(g((x, y, z)) is not None for y in ys):
                skip.append((key, [x, top, z], f'사다리 위 {k}칸째가 막힘({g((x, ys[-1], z))})')); break
            if any(g((x + bx, y, z + bz)) is None or E.nm(g((x + bx, y, z + bz))) not in FULL for y in ys):
                skip.append((key, [x, top, z], f'이을 칸 뒤에 받침 없음({g((x + bx, ys[-1], z + bz))})')); break
            t = ys[-1]
            ex = [(x + dx, t + 1, z + dz) for dx, dz in E.D4.values() if stand(x + dx, t + 1, z + dz)] if (g((x, t + 1, z)) is None and g((x, t + 2, z)) is None) else []
            ex += [(x + dx, t, z + dz) for dx, dz in E.D4.values() if stand(x + dx, t, z + dz)]
            if ex:
                done = (ys, ex); break
        else:
            skip.append((key, [x, top, z], '3칸을 이어도 설 자리가 없음'))
        if done:
            for y in done[0]:
                adds.append(((x, y, z), st_))
    if key.startswith('bt_watchtower_') and adds:                              # 2×2 구멍의 나머지 절반 메움
        for (x, y, z), _ in adds:
            q = (x, y, z + 1)
            if g(q) is None:
                side = g((x - 1, y, z + 1)) if g((x - 1, y, z + 1)) and E.nm(g((x - 1, y, z + 1))) in FULL else g((x + 1, y, z + 1))
                if side and E.nm(side) in FULL and g((x - 1, y, z + 1)) is not None or g((x + 1, y, z + 1)) is not None:
                    side = side or g((x + 2, y, z + 1)) or g((x - 2, y, z + 1))
                    fills.append((q, side))
    for p, v in adds + fills:
        S.set(*p, v)
    B2 = S.blocks()
    r1 = RC.analyse(B2)
    return S, B, B2, r0, r1, adds, fills, skip


if MODE == 'plan':
    import glob
    keys = sorted(json.load(open(os.path.join(H, '통행.json'), encoding='utf-8')))
    for k in keys:
        S, B, B2, r0, r1, adds, fills, skip = plan(k)
        if not adds and not skip:
            continue
        print(k, '| 사다리 +', [list(p) for p, _ in adds], '| 메움', [(list(p), v) for p, v in fills], '| 건너뜀', [(a, b) for _, a, b in skip],
              '| 닿는 최고', r0['닿는 가장 높은 설 자리'], '→', r1['닿는 가장 높은 설 자리'], '| 못 닿는 바닥', r0['못 닿는 바닥'][:5], '→', r1['못 닿는 바닥'][:5])
else:
    os.makedirs(BK, exist_ok=True)
    log = {}
    for k in sys.argv[2:]:
        cur = os.path.join(SCH, k + '.schem'); bk = os.path.join(BK, k + '.schem')
        if not os.path.exists(bk):
            shutil.copy2(cur, bk)
        S, B, B2, r0, r1, adds, fills, skip = plan(k, bk)                      # 늘 보관한 직전 판에서 다시 만든다
        S.save(cur)
        Bn = Schem(cur).blocks()
        d = diff(B, Bn)
        log[k] = {'직전 판': bk, '바뀐 칸': len(d), '자리': [[list(p), a, c] for p, a, c in d], '닿는 최고 전→후': [r0['닿는 가장 높은 설 자리'], r1['닿는 가장 높은 설 자리']],
                  '못 닿는 바닥 전→후': [r0['못 닿는 바닥'], r1['못 닿는 바닥']], '바닥(높이,칸,닿는 칸) 후': r1['바닥(높이, 칸, 닿는 칸) 위에서부터'], '건너뜀': skip,
                  '이름·기준점 같음': Schem(cur).name == Schem(bk).name and Schem(cur).off == Schem(bk).off, '왕복': schemlib.read_schem(cur) == Bn}
        print(k, {a: v for a, v in log[k].items() if a != '자리'})
    old = json.load(open(os.path.join(H, '고침.json'), encoding='utf-8')) if os.path.exists(os.path.join(H, '고침.json')) else {}
    old.update(log)
    json.dump(old, open(os.path.join(H, '고침.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
