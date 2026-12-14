"""새 개념 던전 데이터팩 하나로: 바탕 + 정본에 칸을 쓴 호의 d<N>. python -I -X utf8 합치기.py 1 2 3 … → 던전새/bt_dungeon"""
import sys, json, shutil, re; from pathlib import Path
HERE = Path(__file__).resolve().parent; P = HERE/'bt_dungeon'; F = P/'data/bt_dungeon/function'
if P.exists(): shutil.rmtree(P)
shutil.copytree(HERE/'바탕/bt_dungeon', P)
def add(n, L):
    f = F/f'{n}.mcfunction'; f.write_text(f.read_text(encoding='utf8').rstrip('\n')+'\n'+'\n'.join(L)+'\n', encoding='utf8')
done = []
for no in map(int, sys.argv[1:]):
    d = HERE/str(no)/f'd{no}'; a = json.load(open(d/'더할줄.json', encoding='utf8'))
    shutil.copytree(d/'function', F, dirs_exist_ok=True)
    for k in ('load', 'off', 'loop'): add(k, [f'# {no}호']+a.get(k, []))
    done.append(no)
# 12/14 새 개념 첫 넣기 때 한 번만: 옛 조각 점수를 지워 모두가 새 증표를 받을 수 있게
add('load', ['# 새 증표로 바꾼 뒤 한 번만 옛 조각 점수 지움(#token_v2)'] + [f'execute unless score #token_v2 bt_dg matches 1 run scoreboard players reset * bt_shard{n}' for n in range(1, 8)] + ['scoreboard players set #token_v2 bt_dg 1'])
al = '\n'.join(f.read_text(encoding='utf8') for f in F.rglob('*.mcfunction'))
ref = set(re.findall(r'function bt_dungeon:([\w/]+)', al)); have = {str(f.relative_to(F))[:-11].replace('\\', '/') for f in F.rglob('*.mcfunction')}
bad = [w for w in ('조각을 지하 왕묘', '영묘 밑 제단') if w in al]
print('합침', done, '함수', len(have), '없는 함수', sorted(ref-have), '옛 글', bad)
