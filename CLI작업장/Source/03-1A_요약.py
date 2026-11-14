"""설계수치.json 핵심 요약 출력. python -I Source/03-1A_요약.py"""
import json
from pathlib import Path
d = json.loads((Path(__file__).resolve().parents[1]/'Editing'/'03-1A_설계수치.json').read_text(encoding='utf8'))
for k in ['검수', '경사분포', '평면판지표(창33 잔차<0.8·경사>1:6 비율 %)', '함정골(폭8미만·깊이6초과)', '빠지면못나오는칸(오르기1, 내리기 무제한)',
          '단차_핵심', '단차_확장', '봉우리', '안부', '고원어깨']:
    print(k, json.dumps(d[k], ensure_ascii=False))
for r in d['동선요약']:
    print(r['이름'], r['길이'], r['단차분포'], '최대', r['최대단차'], '사다리제외', r['최대단차_사다리구간제외'], r['사다리계단구간_B단계'],
          [(g['구간'], g['길이']) for g in r['구간']])
print('리전', list(d['리전_전체'].keys()))
