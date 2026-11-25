"""09-4c: 설계도 검사 좌표 요약 출력. 실행: python -I -X utf8 summ.py"""
import json
from pathlib import Path
QA = Path(__file__).resolve().parents[1].parent/'QA/09-4c'
d = json.load(open(QA/'설계도검사.json', encoding='utf8'))
for stem, e in d.items():
    hits = {k: v for k, v in e['좌표'].items() if v}
    if not hits and not e['떨어진덩어리']: continue
    print('##', stem)
    for k, v in hits.items(): print(' ', k, len(v), ' '.join(f'({c[0]},{c[1]},{c[2]}{"," + str(c[3]) if len(c) > 3 else ""})' for c in v))
    for g in e['떨어진덩어리']: print('  덩어리', g['칸'], g['상자'], g['종류'])
