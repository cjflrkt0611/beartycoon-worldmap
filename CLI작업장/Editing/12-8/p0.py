"""0단계: 읽기 오류·메뉴 223·시험 설치 3채(봉화 등대 망루 b222, 약초 치료사 집 b181, 흑요석 공예 가게 b196) → 대조 → 되돌리기"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
import cmpw
step = sys.argv[1]; T = [('b222', 2975, 5105), ('b181', 3010, 5105), ('b196', 3012, 5136)]
if step == 'menu':
    D = PACK / 'data/bt_place/dialog'; tot = 0; rep = {}
    for f in sorted(D.glob('*.json'), key=lambda f: (len(f.stem), f.stem)):
        j = json.loads(f.read_text(encoding='utf8')); acts = j.get('actions', []); sel = [a for a in acts if re.search(r'bt_p set 1\d{3}\b', json.dumps(a))]
        t = j.get('title'); rep[f.stem] = dict(title=t if isinstance(t, str) else json.dumps(t, ensure_ascii=False)[:60], 건물버튼=len(sel), 봉화=sum('봉화' in json.dumps(a, ensure_ascii=False) for a in sel))
        if f.stem.startswith('cat_'): tot += len(sel)
        print(f.stem, rep[f.stem])
    print('건물 버튼 합', tot, '함수', sum(1 for _ in (PACK / 'data/bt_place/function').rglob('*.mcfunction')), '조각', sum(1 for _ in (PACK / 'data/bt_place/structure').rglob('*.nbt')))
    L = run(['datapack list enabled'] + [f'dialog show @a bt_place:{k}' for k in list(rep) + ['nope_x']] + ['execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', 'scoreboard players get #n bt_pt', 'gamerule random_tick_speed', 'gamerule random_tick_speed 0', 'forceload query'], 'P0_DONE', 60)
    from collections import Counter
    for k, v in Counter(re.sub(r'^\[[\d:]+\] \[[^\]]+\]: ', '', l)[:150] for l in L if 'blended' not in l).items(): print(v, k)
    json.dump(rep, open(Q / '0_대화창.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if step == 'inst':
    for n, x, z in T: brief(inst2(n, 0, x, None, z, None, 3, 'T' + n), ('Marker has', 'label', '#c has', 'ITEMS', 'SAVED'))
if step == 'check':
    log = logof(); W = World(WD); out = {}
    for e in log[-3:]:
        res, P, K, A = cmpw.cmp(W, e['n'], e['r'], e['gm'], e['x'], e['y'], e['z'], e.get('gd', 0)); noprop = np.array(['[' not in k for k in K]); res['상태만다름_속성있는것'] = int(((A != K) & (base(A) == base(K)) & ~noprop).sum())
        out[e['n']] = dict(기록={k: e[k] for k in ('n', 'label', 'x', 'y', 'z', 'r', 'v', 'slot', 'gd')}, 대조=res); print(e['n'], e['label'], (e['x'], e['y'], e['z']), 'v', e.get('v'), 'slot', e.get('slot'), {k: v for k, v in res.items() if k != '조각'})
    json.dump(out, open(Q / '0_시험설치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
if step == 'undo':
    for i in range(3): brief(undo2(2990, 5115, f'U{i}'), ('contents: "', '#c has', 'ITEMS', 'SAVED'))
if step == 'diff':
    a = World(BK).box(2850, 40, 4980, 3130, 200, 5260); b = World(WD).box(2850, 40, 4980, 3130, 200, 5260); d = a != b
    print('시험 자리 둘레 280×280 상자, 기준 사본과 다른 칸', int(d.sum())); yy, zz, xx = np.nonzero(d)
    for i in range(min(10, len(yy))): print(xx[i] + 2850, yy[i] + 40, zz[i] + 4980, io.REG.keys[a[yy[i], zz[i], xx[i]]], '→', io.REG.keys[b[yy[i], zz[i], xx[i]]])
