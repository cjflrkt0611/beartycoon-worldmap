import json, sys
from pathlib import Path
c = json.load(open(Path(__file__).parent / '던전새3_검사.json', encoding='utf8'))
for k, v in c.items():
    s = json.dumps(v, ensure_ascii=False)
    if k == '동선':
        for a, b in v.items(): print('  동선', a, ':', json.dumps(b, ensure_ascii=False)[:600])
        continue
    print(k, ':', s[:700])
