"""일곱 던전 길찾기형 결과를 정본 bt_dungeon 복사본 하나로 합친다(정본은 읽기만). → 합침/bt_dungeon"""
import os, json, shutil, sys, importlib.util
from pathlib import Path
H = Path(__file__).resolve().parent; G = H.parent
SRC = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_dungeon'))
OUT = H/'bt_dungeon'
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(SRC, OUT); F = OUT/'data/bt_dungeon/function'
for n in '1234567':
    shutil.rmtree(F/f'd{n}'); shutil.copytree(G/n/f'd{n}', F/f'd{n}')
def rd(fn): return (F/f'{fn}.mcfunction').read_text(encoding='utf8').split('\n')
def wr(fn, L): (F/f'{fn}.mcfunction').write_text('\n'.join(L), encoding='utf8')
def dele(fn, line):
    L = rd(fn); assert L.count(line) == 1, (fn, line); L.remove(line); wr(fn, L)
def rep(fn, a, b):
    L = rd(fn); assert L.count(a) == 1, (fn, a); L[L.index(a)] = b; wr(fn, L)
def after(fn, anchor, new):
    L = rd(fn); assert L.count(anchor) == 1, (fn, anchor); i = L.index(anchor)+1; L[i:i] = new; wr(fn, L)
# 1·6: json
for n in '16':
    J = json.load(open(G/n/f'공용줄_{n}.json', encoding='utf8'))
    for fn, acts in J.items():
        for a in acts:
            if a['할일'] == '뺌': dele(fn, a['줄'])
            elif a['할일'] == '바꿈': rep(fn, a['줄'], a['새줄'])
            elif a['할일'] in ('더함', '뒤에더함'): after(fn, a['뒤'] if '뒤' in a else a['기준'], a['새줄'] if isinstance(a['새줄'], list) else [a['새줄']])
            else: sys.exit(('모르는 할일', n, a))
# 2·5
for k in ('br', 'busy', 'bp', 'scale', 'sand', 'pp', 'key'): dele('load', f'scoreboard players add #d2_{k} bt_dg 0')
after('load', 'scoreboard objectives add bt_shard2 dummy', ['# 2호 길찾기형(12/14): 바뀐 뒤 한 번 더 첫 채우기(#d2_ver 3)', 'execute unless score #d2_ver bt_dg matches 3 run scoreboard players set #d2_new bt_dg 0', 'scoreboard players set #d2_ver bt_dg 3'])
dele('off', 'schedule clear bt_dungeon:d2/br_put')
for k in ('s1', 's2', 's3', 's4', 'm', 'e1', 'e2'): dele('load', f'scoreboard players add #d5_{k} bt_dg 0')
rep('load', 'execute unless score #d5_ver bt_dg matches 2 run scoreboard players set #d5_new bt_dg 0', 'execute unless score #d5_ver bt_dg matches 3 run scoreboard players set #d5_new bt_dg 0')
rep('load', 'scoreboard players set #d5_ver bt_dg 2', 'scoreboard players set #d5_ver bt_dg 3')
rep('load', '# 5호(새 개념): 옛 5호 데이터팩에서 바뀌면 첫 채우기를 다시 하게(#d5_ver 2)', '# 5호(길찾기형 12/14): 바뀌면 첫 채우기를 다시 하게(#d5_ver 3)')
# 3·4
sp = importlib.util.spec_from_file_location('g34', G/'공용줄34.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
m.고침(F, '3'); m.고침(F, '4')
# 7: '# 7호' 부터 '# 새 증표로' 앞까지 → load7.txt
L = rd('load'); a = L.index('# 7호'); b = next(i for i, l in enumerate(L) if l.startswith('# 새 증표로 바꾼 뒤'))
L[a:b] = (G/'7/load7.txt').read_text(encoding='utf8').rstrip('\n').split('\n'); wr('load', L)
print('합침 끝', sum(1 for _ in F.rglob('*.mcfunction')), '함수')
