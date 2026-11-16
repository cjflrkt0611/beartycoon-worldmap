"""07-0A 읽기만: 세이브 두 개와 작업장 월드의 level.dat·청크 DataVersion 비교."""
import sys, gzip, json, struct
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import b31_io as io

WS = Path(__file__).resolve().parents[1]
SAVES = {'마술학원': WS/'입력/건축세이브_20261117/마술학원', '바람의 수도원': WS/'입력/건축세이브_20261117/바람의 수도원',
         '작업장': WS/'월드/BearTycoon_W07_6000'}

def val(t, v):
    if t in (1, 2, 3, 4, 5, 6): return io.I(v, t)
    if t == 8: return v
    if t == 10: return {k: val(*x) for k, x in v.items()}
    if t == 9: return [val(v[0], x) for x in v[1]][:20]
    return f'<{t}:{len(v)}>'

out = {}
for nm, p in SAVES.items():
    _, root = io.parse(gzip.decompress((p/'level.dat').read_bytes()))
    d = val(*root['Data']) if 'Data' in root else val(10, root)
    keep = {k: d[k] for k in ('DataVersion', 'Version', 'LevelName', 'WorldGenSettings', 'generatorName', 'SpawnX', 'SpawnY', 'SpawnZ', 'spawn', 'enabled_features', 'DataPacks') if k in d}
    # 청크 DataVersion 표본
    reg = p/'dimensions/minecraft/overworld/region'
    dvs = {}
    for f in sorted(reg.glob('*.mca'))[:40]:
        raw = f.read_bytes()
        for i in range(0, 1024, 37):
            b = io.payload(raw, i)
            if b is None: continue
            _, c = io.parse(b)
            dv = io.gint(c, 'DataVersion'); st = c.get('Status', (8, '?'))[1]
            dvs[f'{dv}/{st}'] = dvs.get(f'{dv}/{st}', 0)+1
    keep['청크표본'] = dvs; keep['level_keys'] = sorted(d.keys())
    out[nm] = keep
s = json.dumps(out, ensure_ascii=False, indent=1, default=str)
(WS/'QA/07-0A_버전.json').write_text(s, encoding='utf8'); print(s[:6000])
