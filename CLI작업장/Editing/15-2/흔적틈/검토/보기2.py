"""k2 결과 자세히(읽기만): python -I -X utf8 보기2.py <판>"""
import json, sys
from pathlib import Path
H = Path(__file__).parent; d = json.load(open(H / f'k2_{sys.argv[1]}.json', encoding='utf8'))
print('상태문자열 문제(다중 부분 false 값 빼고):', [p for p in d['상태문자열_문제'] if not p[1].endswith('=false 값 없음')])
for c in d['틈']:
    x0, y0, z0 = c['상자']
    c2 = {k: v for k, v in c.items() if k not in ('식물받침_문제',)}
    print(json.dumps(c2, ensure_ascii=False))
    print('  식물받침문제(세계좌표):', [[p[0], p[1], p[4] + x0, p[2] + y0, p[3] + z0] for p in c.get('식물받침_문제', [])])
    for l in c.get('랜턴', []): y, z, x = l['yzx']; print('  랜턴', x + x0, y + y0, z + z0, l['밑'], l['위'])
for t in d['흔적']:
    extra = {k: v for k, v in t.items() if k not in ('번호', '종류', 'x', 'z', '칸', '땅위칸', '높이', '바닥넓이')}
    print(t['번호'], t['종류'], t['x'], t['z'], '칸', t['칸'], '땅위', t['땅위칸'], '높이', t['높이'], '바닥', t['바닥넓이'], json.dumps(extra, ensure_ascii=False) if extra else '')
print('같은모양', d['같은모양_쌍(겹침60%↑)'])
for n in d['가까운_설치·소재·랜드마크(거리)']: print('  가까움', n)
