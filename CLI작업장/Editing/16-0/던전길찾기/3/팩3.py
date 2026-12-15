r"""3호 새 함수 폴더 d3/ 만들기(정본 d3 읽기만 → 이 폴더 d3/). python -I -X utf8 팩3.py"""
import os, re, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
SRC = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_dungeon\data\bt_dungeon\function\d3'))
OUT = HERE / 'd3'
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
def rd(n): return (SRC / f'{n}.mcfunction').read_text(encoding='utf8')
# check
c = rd('check')
c = c.replace('# #d3_new: 옛 3호(돌무덤 밑) 팩이 정본 점수판에 1 을 남겨 두었으므로 새 굴은 2 = 첫 채우기 끝',
              '# #d3_new: 3 = 길찾기형 첫 채우기 끝(2 = 퍼즐형 판). 길찾기형으로 바꾼 뒤 한 번 다시 채워 표지·상자를 새 글로')
c = c.replace('execute unless score #d3_new bt_dg matches 2.. if loaded', 'execute unless score #d3_new bt_dg matches 3.. if loaded')
c = c.replace('execute unless score #d3_new bt_dg matches 2.. run return 0', 'execute unless score #d3_new bt_dg matches 3.. run return 0')
c = c.replace('# 굴을 나간 사람: 굴의 장화·활·화살만 사라짐', '# 굴을 나간 사람: 퍼즐형 때 받은 굴 물건(장화·활·화살)이 남아 있으면 지움')
L = c.splitlines(); keep = []; skip = False
for l in L:
    if l.startswith('# 여러 사람이 있어도 막히지 않게') or 'container.* minecraft:leather_boots' in l or 'container.* minecraft:bow' in l or 'container.* minecraft:arrow' in l: continue
    if l.startswith('# 짐 썰매 방에 얼음 벽이 닫힌 채') or 'd3/open_loot' in l: continue
    if l.startswith('# 안에 사람이 있으면 4틱마다') or 'd3/fast' in l: continue
    keep.append(l)
c = '\n'.join(keep) + '\n'
assert 'fast' not in c and 'open_loot' not in c and 'matches 2..' not in c
(OUT / 'check.mcfunction').write_text(c, encoding='utf8')
# first
f = rd('first').replace('scoreboard players set #d3_new bt_dg 2', 'scoreboard players set #d3_new bt_dg 3').replace('3호 얼음 굴 첫 채우기', '3호 얼음 굴 첫 채우기(길찾기형)')
assert '#d3_new bt_dg 3' in f; (OUT / 'first.mcfunction').write_text(f, encoding='utf8')
# leave, shard 그대로
shutil.copy2(SRC / 'leave.mcfunction', OUT / 'leave.mcfunction'); shutil.copy2(SRC / 'shard.mcfunction', OUT / 'shard.mcfunction')
# reset
r = rd('reset').splitlines(); o = []; drop = False
SIGN = {
    (3794, 38, 716): ["폭포 전망대", "사다리 ↓ 폭포 둘레", "동: 짐 썰매 방", "뒤 철문: 안에서만"],
    (3812, 38, 716): ["무너진 얼음 벽", "→ 얼어붙은 짐 썰매", "", ""],
    (3818, 25, 748): ["썰매꾼 방", "옛 썰매꾼들이", "쉬어 가던 곳", ""],
    (3812, 25, 744): ["얼음 구멍", "아래 얼어붙은", "호수로 떨어진다", "(다치지 않음)"],
    (3829, 25, 719): ["과녁 굴", "옛 썰매꾼들의", "활터", ""],
    (3827, 25, 719): ["붉은 과녁 셋", "쏘는 이 없이", "얼어 있다", ""],
    (3824, 25, 719): ["과녁 굴", "남서: 폭포 둘레", "", ""],
    (3830, 25, 716): ["사다리 ↑", "얼어붙은 짐 썰매", "", ""],
    (3786, 11, 717): ["눈 다리", "건너면 굴의", "가장 깊은 곳", ""],
    (3778, 11, 713): ["다리 밑 굴", "내려가도", "이 디딤으로", "돌아온다"],
    (3794, 11, 742): ["얼어붙은 호수", "북서: 눈 다리", "남서: 호수 밑 굴", "(바구니 사다리)"],
}
CHEST = {
    (3818, 25, 746): '{Items:[{Slot:11b,id:"minecraft:gold_nugget",count:12},{Slot:15b,id:"minecraft:bread",count:3}]}',
    (3830, 25, 718): '{Items:[{Slot:11b,id:"minecraft:iron_ingot",count:4},{Slot:15b,id:"minecraft:cooked_salmon",count:4}]}',
}
def js(a): return '[' + ','.join('"' + s + '"' for s in a) + ']'
seen_sign = set(); seen_chest = set(); i = 0
while i < len(r):
    l = r[i]
    if l.startswith('# 과녁·표시 얼음, 얼음 벽, 마개, 얇은 얼음'):
        i += 1
        while not r[i].startswith('setblock 3783 38 749 minecraft:campfire'): i += 1
        o.append('# 모닥불'); continue
    m = re.match(r'setblock (\d+) (\d+) (\d+) minecraft:(spruce_sign|chest)', l)
    if m:
        p = tuple(map(int, m.groups()[:3]))
        if p in SIGN:
            l = re.sub(r'messages:\[[^\]]*\]', 'messages:' + js(SIGN[p]), l); seen_sign.add(p)
        if p in CHEST:
            l = re.sub(r'\{Items:.*\}$', CHEST[p], l); seen_chest.add(p)
    if re.match(r'scoreboard players set #d3_(t1|t2|t3|loot|ice) ', l): i += 1; continue
    o.append(l); i += 1
assert seen_sign == set(SIGN), set(SIGN) - seen_sign
assert seen_chest == set(CHEST)
o[0] = '# 3호 되돌림(첫 채우기도 이것). 길찾기형: 길은 늘 열려 있고, 되돌림은 지름길 레버 문·상자·표지만. 자리 표식이 없으면 아무것도 안 함'
s = '\n'.join(o) + '\n'
for bad in ('packed_ice', 'blue_ice', 'minecraft:target', '3810 24 745', 'leather_boots', 'minecraft:bow', 'bt_d3:1b'):
    assert bad not in s.split('\n', 2)[2], bad
(OUT / 'reset.mcfunction').write_text(s, encoding='utf8')
print(sorted(p.name for p in OUT.iterdir()))
