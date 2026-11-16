"""05-0B5 재시작 확인: 작업장 42리전 == 백업\05-0B5 (월드 쓰기 전이므로 같아야 함). 다르면 종료코드 3."""
import hashlib, json, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
BK = WS/'백업/05-0B5'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
out = dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전={})
for f in sorted(BK.glob('*.mca')):
    a, b = sha(f), sha(REGION/f.name)
    out['리전'][f.name] = dict(백업=a, 작업장=b, 같음=a == b)
out['수'] = len(out['리전']); out['통과'] = out['수'] == 42 and all(v['같음'] for v in out['리전'].values())
(WS/'QA/05-0B5_재시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print('수', out['수'], '통과', out['통과'], [k for k, v in out['리전'].items() if not v['같음']])
if not out['통과']: raise SystemExit(3)
