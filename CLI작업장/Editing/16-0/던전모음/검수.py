"""하위 에이전트 던전 결과 검수: python -I -X utf8 검수.py <칸json> <dN 폴더> x1 x2 z1 z2"""
import sys, json, re, collections; from pathlib import Path
C = json.load(open(sys.argv[1], encoding='utf8'))['칸']; x1, x2, z1, z2 = map(int, sys.argv[3:7]); b = lambda s: s.split('[')[0].replace('minecraft:', '')
print('칸', len(C), '겹침', len(C)-len({(c['x'], c['y'], c['z']) for c in C}), '범위', [(min(c[k] for c in C), max(c[k] for c in C)) for k in 'xyz'])
print('전', collections.Counter(b(c['전']) for c in C).most_common(12)); print('자작', sum('birch' in c['후'] for c in C), '밖', sum(not(x1 <= c['x'] <= x2 and z1 <= c['z'] <= z2) for c in C), '위험', [n for n in {b(c['후']) for c in C} if n in ('lava', 'tnt', 'fire', 'spawner', 'command_block', 'structure_block', 'barrier')])
F = Path(sys.argv[2]); bad = []
for f in F.rglob('*.mcfunction'):
    for l in f.read_text(encoding='utf8').splitlines():
        if l.startswith('#'): continue
        for s in re.findall(r'@e(\[[^\]]*\])?', l):
            if not re.search(r'x=|tag=|distance', s): bad.append((f.name, '범위 없는 @e', l[:140]))
        for m in re.finditer(r'(?:setblock|fill|tp @\S+|summon \S+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)', l):
            x, z = float(m[1]), float(m[3])
            if not (x1-2 <= x <= x2+2 and z1-2 <= z <= z2+2): bad.append((f.name, '밖', l[:140]))
        if re.match(r'(execute .* run )?(gamerule|op|difficulty|time |weather|stop|ban|kick|forceload|gamemode)', l) or re.search(r'run (gamerule|difficulty|forceload|gamemode|time )', l): bad.append((f.name, '큰 명령', l[:140]))
        if re.search(r'@a(?!\[)', l) and not re.search('playsound|tellraw', l): bad.append((f.name, '범위 없는 @a', l[:140]))
print('걸린 줄', len(bad)); [print('  ', *q) for q in bad[:20]]
