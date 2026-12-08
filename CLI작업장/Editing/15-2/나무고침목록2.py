"""검토2가 찾은 뜬 나무 칸 걷기·줄기 밑 빈칸 채우기 목록을 공용 쓰기 도구 꼴로 바꾼다."""
import json
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
for area in ('엘프', '황혼'):
    d = json.load(open(WS/f'Editing/15-2/검토2/3판/고칠칸_나무_{area}.json', encoding='utf8'))
    out = {}
    for x, y, z, s in d['뜬칸_걷기']: out[(x, y, z)] = {'x': x, 'y': y, 'z': z, '전': s, '후': 'minecraft:air', '왜': '뜬 나무 칸 걷기'}
    for x, y, z, s, b in d['밑빈칸_줄기칸과밑']:
        if (x, y-1, z) in out: continue
        out[(x, y-1, z)] = {'x': x, 'y': y-1, 'z': z, '전': b, '후': s, '왜': '줄기 밑 빈칸 채우기'}
    json.dump({'칸': list(out.values())}, open(WS/f'Editing/15-2/고침_나무검토2_{area}.json', 'w', encoding='utf8'), ensure_ascii=False)
    print(area, len(out))
