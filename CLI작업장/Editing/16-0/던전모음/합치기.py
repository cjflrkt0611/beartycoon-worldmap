"""일곱 던전 되풀이 데이터팩 bt_dungeon 을 하나로 합침. python -I -X utf8 합치기.py → 던전모음/bt_dungeon
바탕 던전옮김/bt_dungeon(1·2·6호, 만들기2.py) + 1호 제단(제단_함수.json) + 3호(던전3/d3) + 4·5·7호(던전4/d4, 던전5/d5, 던전7호/d7 있으면)."""
import json, shutil, re; from pathlib import Path
HERE = Path(__file__).resolve().parent; E = HERE.parent; P = HERE/'bt_dungeon'; F = P/'data/bt_dungeon/function'
shutil.copytree(E/'던전옮김/bt_dungeon', P, dirs_exist_ok=True)
def rd(n): return (F/f'{n}.mcfunction').read_text(encoding='utf8')
def wr(n, t): (F/f'{n}.mcfunction').write_text(t.rstrip('\n')+'\n', encoding='utf8')
def add(n, L): wr(n, rd(n).rstrip('\n')+'\n'+'\n'.join(L))
# 1호 제단: 되돌림 범위를 남쪽 제단·보물방(z2555)까지
J = json.load(open(HERE/'제단_함수.json', encoding='utf8')); B0, B1 = 'x=3650,y=21,z=2469,dx=72,dy=36,dz=63', 'x=3650,y=21,z=2469,dx=72,dy=36,dz=87'
for n in ('d1/check', 'd1/reset'):
    t = rd(n); assert B0 in t; t = t.replace(B0, B1); t = re.sub(r'((?: if loaded \d+ 0 \d+){25})', lambda m: m[1]+''.join(f' if loaded {x} 0 2544' for x in range(3648, 3713, 16)), t); wr(n, t)
add('d1/check', ['function bt_dungeon:d1/altar']); add('d1/reset', J['reset']); add('load', J['load'])
for n in ('altar', 'altar_open', 'altar_dark', 'crown'): wr('d1/'+n, '\n'.join(J[n]))
names = {}
def merge(no, base):
    d = E/base/f'd{no}'
    if not (d/'더할줄.json').exists(): print(no, '아직 없음'); return
    shutil.copytree(d/'function', F, dirs_exist_ok=True); a = json.load(open(d/'더할줄.json', encoding='utf8'))
    for k in ('load', 'off', 'loop'): add(k, a.get(k, []))
    names[no] = len(list((F/f'd{no}').glob('*.mcfunction')))
OLD3 = False  # 12/14 새 3호를 정본에 쓴 뒤 옛 3호 장치는 뺌
if OLD3:
    merge(3, '던전3')
    t = rd('d3/shard').replace('일곱 조각을 영묘 밑 제단에', '일곱 조각을 지하 왕묘의 제단에'); wr('d3/shard', t)
    lod = re.search(r'((?: if loaded \d+ 0 \d+)+)', rd('d3/check'))[1]
    wr('d3/first', '# 3호 첫 채우기(한 번만)\nscoreboard players set #d3_new bt_dg 1\nscoreboard players set #d3_built bt_dg 1\nfunction bt_dungeon:d3/reset')
    add('load', ['scoreboard players add #d3_new bt_dg 0']); add('loop', [f'execute if score #d3_new bt_dg matches 0{lod} run function bt_dungeon:d3/first'])
DONE = {7}  # 정본에 칸을 쓴 호만
for no, b in ((4, "던전4"), (5, "던전5"), (7, "던전7호")):
    if no in DONE: merge(no, b)
REMOVE = {1, 2, 4, 6}  # 새 던전 칸을 정본에 쓴 옛 호(옛 장치를 뺌). 3·5호는 위에서 이미 안 넣음
for n in REMOVE:
    shutil.rmtree(F/f'd{n}', ignore_errors=True); (F/f'now{n}.mcfunction').unlink(missing_ok=True)
    for k in ('load', 'loop', 'off'):
        L = [l for l in rd(k).split('\n') if not re.search(rf'd{n}/|#d{n}_|bt_shard{n}\b|bt_final', l)]; wr(k, '\n'.join(L))
m = json.load(open(P/'pack.mcmeta', encoding='utf8')); m['pack']['description'] = 'BearTycoon 던전 일곱 곳: 비면 5분 뒤 처음 상태, 조각은 한 사람에 한 번, 일곱 조각은 지하 왕묘 제단'; (P/'pack.mcmeta').write_text(json.dumps(m, ensure_ascii=False), encoding='utf8')
al = '\n'.join(f.read_text(encoding='utf8') for f in F.rglob('*.mcfunction')); assert '영묘 밑 제단' not in al, '옛 제단 글'
ref = set(re.findall(r'function bt_dungeon:([\w/]+)', al)); have = {str(f.relative_to(F))[:-11].replace('\\', '/') for f in F.rglob('*.mcfunction')}; print('합침', names, '함수', len(have), '없는 함수', ref-have)
