"""09-1 전체 재검토 검사기: 스냅숏 폴더(<key>.pkl)마다 모든 검사를 돌려 JSON 으로.

python -I check09.py <스냅숏 폴더> <결과.json> [key...]
검사: 문(entrycheck.door_issues, 바깥 닿음은 사다리 포함 passcheck.walk_reach), 유리판(외톨이·반쪽·갈래·막힘·상태),
사다리(passcheck.ladder_issues), 문 앞 다락문(trapdoor_issues), 대칭(symcheck), 원형 창(roundcheck),
반 칸 틈(leakcheck.half_gaps), 어두운 층(light_rule 을 사본에 돌려 더해질 수), 뜬 블록, 굴뚝 수, 창 없는 방(windowplan 기준).
"""
import json, os, pickle, sys, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
from schemlib import Build  # noqa: E402
import entrycheck, passcheck, symcheck, roundcheck, leakcheck, rules  # noqa: E402
import windowplan as W  # noqa: E402


def no_window_rooms(B):
    b = Build('c', 1); b.b = B
    ctx = W.Ctx(b)
    rooms = [c for c in W._rooms(b, ctx) if len(c) >= 4]
    ctx.room = {c for comp in rooms for c in comp}
    opens = {p for p, v in B.items() if v and (W._nm(v) == 'iron_bars' or W.is_glass(v))}
    bad = []
    for comp in rooms:
        if len(comp) < 9:
            continue
        y = comp[0][1]
        S_ = set(comp)
        if max(W._clear_h(B, x, y, z) for (x, _, z) in comp) < 3:
            continue
        P = O = 0
        ext = False
        for (x, _, z) in comp:
            for dx, dz in W.D4:
                if (x + dx, y, z + dz) in S_:
                    continue
                P += 1
                q = (x + dx, y + 1, z + dz); v = B.get(q)
                if q in ctx.out or (q not in ctx.closed and (v is None or W.passable(v)) and q not in ctx.room) or \
                        (v is not None and not W.is_full(v) and not W.is_glass(v) and '_door' not in v):
                    O += 1
                if W._clear_h(B, x, y, z) >= 3 and (W.is_full(v) or W.is_glass(v)) and \
                        any(ctx.is_ext((x + dx * t, y + 1, z + dz * t)) for t in (2, 3)):
                    ext = True
        if not P or O / P >= 0.25 or not ext:
            continue
        has = any((x + dx * t, y + r, z + dz * t) in opens for (x, _, z) in comp for dx, dz in W.D4 for t in (1, 2, 3) for r in range(0, 5))
        if not has:
            bad.append((comp[len(comp) // 2], len(comp)))
    return bad


BIG = 40000


def check(B, key=''):
    if len(B) > BIG:                                                    # 피라미드·성터·시가지 배치: 문·유리판·사다리만(나머지는 건물 단위 설계도에서)
        reach = passcheck.walk_reach(B)
        di = entrycheck.door_issues(B, reach)
        kinds = {}
        for _, k, _d in entrycheck.window_issues(B):
            kinds[k] = kinds.get(k, 0) + 1
        return {'큰배치': True, '문문제': len(di), '문문제예': [(a, t) for a, t, *_ in di[:3]], '유리판': kinds,
                '사다리': len(passcheck.ladder_issues(B)), '창칸': sum(1 for s in B.values() if s and 'glass' in s), '블록': len(B)}
    reach = passcheck.walk_reach(B)
    di = [d for d in entrycheck.door_issues(B, reach)]
    wi = entrycheck.window_issues(B)
    kinds = {}
    for _, k, _d in wi:
        kinds[k] = kinds.get(k, 0) + 1
    li = passcheck.ladder_issues(B)
    ti = passcheck.trapdoor_issues(B) if hasattr(passcheck, 'trapdoor_issues') else []
    b = Build('c', 1); b.b = B
    sy = symcheck.report(b)
    rc = roundcheck.report(B)
    hg = leakcheck.half_gaps(B)
    b2 = Build('c', 1); b2.b = dict(B)
    dark = rules.light_rule(b2, key)
    fl = b.floating()
    ch = len(rules.chimney_tops(b))
    nw = no_window_rooms(B)
    return {'문문제': len(di), '문문제예': [(a, t) for a, t, *_ in di[:3]], '유리판': kinds, '사다리': len(li),
            '사다리예': [x[:2] for x in li[:3]], '다락문': len(ti), '비대칭면': sum(sy.values()), '원형탑': rc['탑'],
            '원형문제': rc['문제'], '원형': rc['탑별'], '반칸틈': len(hg), '어두운층': dark, '뜬블록': len(fl), '굴뚝': ch,
            '창없는방': len(nw), '창없는방예': nw[:3],
            '창칸': sum(1 for s in B.values() if s and 'glass' in s), '블록': len(B)}


if __name__ == '__main__':
    src, outp = sys.argv[1], sys.argv[2]
    only = set(sys.argv[3:])
    shard = None
    if only and next(iter(only)).startswith('shard='):
        shard = tuple(map(int, next(iter(only))[6:].split('/'))); only = set()
    res = json.load(open(outp, encoding='utf-8')) if os.path.exists(outp) and only else {}
    for f in sorted(os.listdir(src)):
        if not f.endswith('.pkl'):
            continue
        k = f[:-4]
        if only and k not in only:
            continue
        if shard and (sorted(os.listdir(src)).index(f) % shard[1]) != shard[0]:
            continue
        d = pickle.load(open(os.path.join(src, f), 'rb'))
        B = d['b'] if isinstance(d, dict) and 'b' in d else d
        try:
            r = check(B, k)
        except Exception as e:
            r = {'오류': repr(e)}
        if isinstance(d, dict):
            r['묶음'] = d.get('g'); r['제목'] = d.get('title'); r['규칙'] = d.get('rules')
        res[k] = r
        print(k, {a: v for a, v in r.items() if a not in ('원형', '규칙', '제목')}, flush=True)
    json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)
