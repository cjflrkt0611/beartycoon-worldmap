"""정본 bt_tour16 의 tp 자리가 설 수 있는지 재고, x·z 가 백업과 달라진 점은 옛 x·z(y-32)도 같이 잰다. 읽기만."""
import re, sys, json, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gk
TP = re.compile(r'^\s*(?:execute in (\S+) run )?tp @s (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)')
P = 'datapacks/bt_tour16/data/bt_tour16/function'
rows = []
for f in sorted((gk.S/P).rglob('*.mcfunction')):
    rel = f.relative_to(gk.S/P); fb = gk.B/P/rel
    La = f.read_text('utf8').splitlines(); Lb = fb.read_text('utf8').splitlines() if fb.exists() else []
    for i, l in enumerate(La):
        m = TP.match(l)
        if not m: continue
        dim = (m.group(1) or 'minecraft:overworld').replace(':', '/')
        x, y, z = float(m.group(2)), float(m.group(3)), float(m.group(4))
        ok, b, ft, h = gk.stand(gk.S, x, y, z, dim)
        r = {'파일': str(rel), 'tp': [x, y, z], '판정': ok, '밑·발·머리': [b, ft, h]}
        mb = TP.match(Lb[i]) if i < len(Lb) else None
        if mb:
            xo, yo, zo = float(mb.group(2)), float(mb.group(3)), float(mb.group(4))
            r['옛tp'] = [xo, yo, zo]
            if (xo, zo) != (x, z):
                ok2, b2, f2, h2 = gk.stand(gk.S, xo, yo - 32, zo, dim)
                r['옛xz_y-32'] = [ok2, [b2, f2, h2]]
                # 백업 세계에서 옛 자리는 서 있었나
                okb, *_ = gk.stand(gk.B, xo, yo, zo, dim); r['백업에서옛자리'] = okb
                okn, *_ = gk.stand(gk.B, x, y + 32, z, dim); r['백업에서새자리'] = okn
        rows.append(r)
n = len(rows); good = sum(r['판정'] for r in rows)
xz = [r for r in rows if '옛xz_y-32' in r]
print('tp 줄', n, '설 수 있음', good, 'x·z 바뀐 줄', len(xz))
for r in rows:
    if not r['판정']: print(' 못 섬', r['파일'], r['tp'], r['밑·발·머리'])
for r in xz: print(' xz바뀜', r['파일'], '옛', r['옛tp'], '새', r['tp'], '새판정', r['판정'], '옛xz판정', r['옛xz_y-32'][0], '백업옛', r['백업에서옛자리'], '백업새', r['백업에서새자리'])
Path(__file__).with_name('투어자리.json').write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding='utf8')
