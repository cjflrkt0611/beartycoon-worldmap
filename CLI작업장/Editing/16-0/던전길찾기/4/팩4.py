r"""4호 새 함수 폴더 d4/ 만들기(정본 d4 읽기만 → 이 폴더 d4/). python -I -X utf8 팩4.py
남김: check(안 사람·증표·숨·지름길 다락문 10초), fast(심장 레버만), first, reset(지름길 둘·상자·표지), shard, trap_close, vault_open.
걷음: 개구리불(show·lever·frog_*), 관 판(btn·rot*·pipe*·tile/), 물 높이(w_*·wd/·wf/), 열쇠(key_open)."""
import os, re, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
SRC = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_dungeon\data\bt_dungeon\function\d4'))
OUT = HERE / 'd4'
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
def rd(n): return (SRC / f'{n}.mcfunction').read_text(encoding='utf8')
for n in ('shard', 'trap_close', 'vault_open'): shutil.copy2(SRC / f'{n}.mcfunction', OUT / f'{n}.mcfunction')
# check: 첫 채우기 판(3), 열쇠 지우기 줄은 퍼즐형 때 받은 열쇠가 남았을 때만 뜻 있음(그대로 둠)
c = rd('check')
c = c.replace('execute unless score #d4_new bt_dg matches 2 if loaded', 'execute unless score #d4_new bt_dg matches 3 if loaded')
c = c.replace('# 4호: 청크가 처음 불러와지면 한 번 채움', '# 4호(길찾기형): 청크가 처음 불러와지면 한 번 채움(#d4_new 3 = 길찾기형 판, 2 = 퍼즐형 판)')
c = c.replace('# 수문지기 열쇠는 던전 밖으로 못 가져감', '# 퍼즐형 때 받은 수문지기 열쇠가 남아 있으면 밖에서 지움')
assert 'matches 3 if loaded' in c
(OUT / 'check.mcfunction').write_text(c, encoding='utf8')
# fast: 심장 레버만
f = rd('fast').splitlines()
f = ['# 2틱마다(안에 사람이 있을 때만 이어짐): 기계 심장 레버 → 부두 쪽 물기둥 다락문(나가는 길)'] + [l for l in f if l.startswith('execute if score #d4_in bt_dg matches 1 run schedule') or 'd4/vault_open' in l]
assert len(f) == 3, f
(OUT / 'fast.mcfunction').write_text('\n'.join(f) + '\n', encoding='utf8')
(OUT / 'first.mcfunction').write_text(rd('first').replace('scoreboard players set #d4_new bt_dg 2', 'scoreboard players set #d4_new bt_dg 3').replace('# 4호 첫 채우기', '# 4호 첫 채우기(길찾기형)'), encoding='utf8')
assert '#d4_new bt_dg 3' in (OUT / 'first.mcfunction').read_text(encoding='utf8')
# reset
r = rd('reset').splitlines(); o = []
SIGN = {
    (1809, 23, 4390): ["수위 조종실", "펌프는 멈췄다", "우물 물은 늘", "가운데 높이"],
    (1809, 25, 4386): ["부두 사다리로", "우물에 내려가면", "2층 기계 홀 수문", ""],
    (1821, 23, 4388): ["↓ 뒷문 사다리", "개구리불 방", "", ""],
    (1835, 24, 4380): ["다락 창고", "드나드는 문은", "서쪽", ""],
    (1829, 23, 4373): ["뒷문 → 조종실", "", "", ""],
    (1816, 24, 4400): ["흘림잎은 밟으면", "곧 기울어진다", "서 있지 말고", "바로 건너뛰어라"],
    (1797, 14, 4408): ["마른 계단", "↓ 진흙 굴", "", ""],
    (1810, 14, 4392): ["개구리불 방", "멈춘 펌프의", "등불이 켜져 있다", ""],
    (1817, 14, 4392): ["남쪽 문 → 저장칸", "동쪽 문 →", "조종실 사다리", ""],
    (1813, 14, 4396): ["↑ 개구리불 방", "", "", ""],
    (1834, 14, 4399): ["수문 너머 우물", "사다리로", "부두에 오른다", ""],
    (1847, 16, 4400): ["물통", "", "", ""],
    (1857, 15, 4400): ["배수구", "", "", ""],
    (1847, 14, 4404): ["관 판 방", "옛 배수관이", "얽혀 있다", ""],
    (1857, 14, 4404): ["↓ 남쪽 배수 계단", "", "", ""],
    (1843, 2, 4393): ["우물 바닥 수문", "물이 차 있어", "열리지 않는다", "(막다른 곳)"],
    (1857, 14, 4410): ["↓ 배수 계단", "우물 바닥 수문", "앞까지", ""],
    (1856, 14, 4369): ["발밑 유리 너머가", "저장고 깊은 곳의", "앞방이다", ""],
    (1856, 14, 4372): ["세 관 가운데", "하나만 앞방으로", "나머지는 물길로", "돌아온다"],
    (1856, 2, 4371): ["↓ 기계 심장", "", "", ""],
    (1802, 2, 4356): ["수문지기 방", "옛 수문지기가", "지내던 곳", ""],
    (1810, 2, 4367): ["→ 우물 바닥 수문", "물이 차 있어", "열리지 않는다", "(막다른 곳)"],
}
GONE = {(1809, 23, 4388), (1809, 23, 4392), (1803, 13, 4378), (1806, 13, 4378), (1809, 13, 4378), (1812, 13, 4378), (1815, 13, 4378), (1806, 14, 4392)}
CHEST = {(1805, 1, 4356): '{Items:[{Slot:11b,id:"minecraft:gold_ingot",count:2},{Slot:15b,id:"minecraft:cooked_cod",count:4}]}'}
def js(a): return '[' + ','.join('"' + s + '"' for s in a) + ']'
i = 0; seen = set(); gone = set(); sec = None
KEEP_SEC = ('# 지름길', '# 상자', '# 표지')
while i < len(r):
    l = r[i]
    if l.startswith('# '):
        sec = l
        if i > 0 and not l.startswith(KEEP_SEC): i += 1; continue
        if l.startswith('# 지름길'): l = '# 지름길(한쪽에서 레버로 여는 문): 홀 → 부두 다락문·심장 물기둥 다락문 닫고 레버 내림'
        o.append(l); i += 1; continue
    if i > 0 and sec is not None and not sec.startswith(KEEP_SEC) and not l.startswith(('execute unless block 1842 1 4392', 'kill ', 'scoreboard players set #d4_dirty', 'scoreboard players set #d4_idle', 'scoreboard players set #d4_fresh', 'scoreboard players add #d4_count', 'tellraw')):
        i += 1; continue
    if 'scoreboard players set #d4_key' in l: i += 1; continue
    m = re.match(r'setblock (\d+) (\d+) (\d+) minecraft:(mangrove_wall_sign|chest|air)', l)
    if m:
        p = tuple(map(int, m.groups()[:3]))
        if p in GONE: gone.add(p); i += 1; continue
        if p in SIGN and 'sign' in l: l = re.sub(r'messages:\[[^\]]*\]', 'messages:' + js(SIGN[p]), l); seen.add(p)
        if p in CHEST and 'chest' in l: l = re.sub(r'\{Items:.*\}$', CHEST[p], l); seen.add(p)
    o.append(l); i += 1
assert seen == set(SIGN) | set(CHEST), (set(SIGN) | set(CHEST)) - seen
assert gone == GONE, GONE - gone
o[0] = '# 4호 되돌림(= 첫 채우기). 길찾기형: 물 높이 보통 고정·길은 늘 열림. 되돌림은 지름길 레버 문 둘·상자·표지·떨어진 물건만'
s = '\n'.join(o) + '\n'
body = s.split('\n', 2)[2]
for bad in ('#d4_lvl', 'minecraft:water', 'pipe', 'frog', 'big_dripleaf', 'stone_button', 'bt_d4key', '1853 1 4372', '1842 1 4392'):
    assert bad not in body, bad
(OUT / 'reset.mcfunction').write_text(s, encoding='utf8')
print(sorted(p.name for p in OUT.iterdir()))
