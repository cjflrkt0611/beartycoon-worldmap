import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
D = PACK / 'data/bt_place/dialog'; tot = 0; rep = {}
for f in sorted(D.glob('*.json'), key=lambda f: (len(f.stem), f.stem)):
    j = json.loads(f.read_text(encoding='utf8'))
    acts = j.get('actions', []); sel = [a for a in acts if 'bt_p set 1' in json.dumps(a) and re.search(r'bt_p set 1\d{3}\b', json.dumps(a))]
    t = j.get('title'); t = t if isinstance(t, str) else json.dumps(t, ensure_ascii=False)[:80]
    rep[f.stem] = dict(title=t, type=j.get('type'), 버튼=len(acts), 건물버튼=len(sel)); 
    if f.stem.startswith('cat_'): tot += len(sel)
    print(f.stem, rep[f.stem])
print('cat 건물 버튼 합', tot)
nf = sum(1 for _ in (PACK / 'data/bt_place/function').rglob('*.mcfunction')); ns = sum(1 for _ in (PACK / 'data/bt_place/structure').rglob('*.nbt'))
print('함수', nf, '조각', ns, 'sel', len(list((PACK / 'data/bt_place/function/sel').glob('*'))))
cmds = ['datapack list enabled'] + [f'dialog show @a bt_place:{k}' for k in list(rep) + ['nope_x']] + ['function bt_place:nope_x', 'data get storage bt_place:s d.tabs', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', 'scoreboard players get #n bt_pt','gamerule random_tick_speed']
L = run(cmds, 'T0A_DONE', 60)
for l in L: print(l[:700])
json.dump(rep, open(Q / '0_대화창.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
