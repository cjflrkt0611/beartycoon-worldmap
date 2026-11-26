r"""11-2 도감 그림: 설계도가 바뀐 건물만 다시 그림(`Source/08-0_도감그림.py` 앞부분을 빌려 씀). 도감.json은 해당 줄만 고침.
python -I -X utf8 dogam_some.py
"""
import json
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
src = (WS / 'Source/08-0_도감그림.py').read_text(encoding='utf-8')
head = src[:src.index("MAN = json.load")]
g = {'__file__': str(WS / 'Source/08-0_도감그림.py'), '__name__': 'dg'}
exec(compile(head, '08-0_도감그림_head', 'exec'), g)
OUTD = WS / 'Editing/08-0_설치팩'; DG = OUTD / '도감'
rep = json.load(open(WS / 'QA/11-2/설치팩_정본비교.json', encoding='utf-8'))
want = set(rep['다른구조물_건물'])
MAN = json.load(open(OUTD / '목록.json', encoding='utf-8'))
dj = json.load(open(OUTD / '도감.json', encoding='utf-8'))
pos = {d['stem']: i for i, d in enumerate(dj)}
done = []
for m in MAN:
    if m['stem'] not in want:
        continue
    B = g['ns']['load_schem'](g['SCH'] / f"{m['stem']}.schem")
    im = g['render'](B['V'], B['keys'])
    im.save(DG / f"{m['n']}.png", optimize=True)
    row = dict(n=m['n'], g=m['g'], label=m['label'], W=m['W'], L=m['L'], H=m['H'], stem=m['stem'])
    if m['stem'] in pos:
        dj[pos[m['stem']]] = row
    done.append((m['n'], m['stem'], m['label']))
    print(m['n'], m['stem'], m['label'], im.size, flush=True)
json.dump(dj, open(OUTD / '도감.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(done, open(WS / 'QA/11-2/도감_다시그림.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('다시 그림', len(done), '/', len(want), '빠짐', sorted(want - {d[1] for d in done}))
