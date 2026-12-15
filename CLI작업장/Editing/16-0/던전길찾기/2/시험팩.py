"""시험용 데이터팩: 정본 bt_dungeon 복사(읽기만) → d<N>/ 를 이 폴더 것으로 바꾸고 공용 줄(load·off) 고침. python -I -X utf8 시험팩.py 2|5 → <N>/시험팩/bt_dungeon
고치는 공용 줄은 <N>/공용줄_<N>.md 와 같음(RULES)."""
import sys, os, shutil, re; from pathlib import Path
HERE = Path(__file__).resolve().parent; N = int(sys.argv[1]); B = HERE.parent/str(N)
SRC = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_dungeon'))
P = B/'시험팩/bt_dungeon'; F = P/'data/bt_dungeon/function'
if P.exists(): shutil.rmtree(P)
shutil.copytree(SRC, P)
shutil.rmtree(F/f'd{N}'); shutil.copytree(B/f'd{N}', F/f'd{N}')
RULES = {2: dict(load_del=[f'scoreboard players add #d2_{k} bt_dg 0' for k in ('br', 'busy', 'bp', 'scale', 'sand', 'pp', 'key')],
                 load_after=('scoreboard objectives add bt_shard2 dummy', ['# 2호 길찾기형(12/14): 바뀐 뒤 한 번 더 첫 채우기(#d2_ver 3)', 'execute unless score #d2_ver bt_dg matches 3 run scoreboard players set #d2_new bt_dg 0', 'scoreboard players set #d2_ver bt_dg 3']),
                 off_del=['schedule clear bt_dungeon:d2/br_put']),
         5: dict(load_del=[f'scoreboard players add #d5_{k} bt_dg 0' for k in ('s1', 's2', 's3', 's4', 'm', 'e1', 'e2')],
                 load_sub=[('execute unless score #d5_ver bt_dg matches 2 run', 'execute unless score #d5_ver bt_dg matches 3 run'), ('scoreboard players set #d5_ver bt_dg 2', 'scoreboard players set #d5_ver bt_dg 3'),
                           ('# 5호(새 개념): 옛 5호 데이터팩에서 바뀌면 첫 채우기를 다시 하게(#d5_ver 2)', '# 5호(길찾기형 12/14): 바뀌면 첫 채우기를 다시 하게(#d5_ver 3)')],
                 off_del=[])}[N]
def edit(name, dele=(), after=None, sub=()):
    f = F/f'{name}.mcfunction'; L = f.read_text(encoding='utf8').splitlines(); n0 = len(L)
    for d in dele: assert d in L, d; L.remove(d)
    for a, b in sub: i = [k for k, l in enumerate(L) if l.startswith(a)]; assert len(i) == 1, a; L[i[0]] = b + L[i[0]][len(a):]
    if after: i = L.index(after[0]); L[i+1:i+1] = after[1]
    f.write_text('\n'.join(L)+'\n', encoding='utf8'); print(name, n0, '→', len(L))
edit('load', RULES['load_del'], RULES.get('load_after'), RULES.get('load_sub', ()))
edit('off', RULES['off_del'])
al = '\n'.join(f.read_text(encoding='utf8') for f in F.rglob('*.mcfunction'))
ref = set(re.findall(r'function bt_dungeon:([\w/]+)', al)); have = {str(f.relative_to(F))[:-11].replace('\\', '/') for f in F.rglob('*.mcfunction')}
print('없는 함수', sorted(ref-have), '함수 수', len(have))
