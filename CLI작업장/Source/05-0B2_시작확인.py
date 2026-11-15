"""05-0B2 시작 확인: B2 16리전(r.0–3.0–3) + 남긴띠 이어 칠할 B1 4리전(r.0–3.4) 해시 = QA/리전해시_작업장월드.txt 인지 확인(다르면 멈춤),
같으면 백업/05-0B2/ 에 복사 + QA/05-0B2_백업.json. r.9.3 은 읽지 않는다. 실행: python -I Source/05-0B2_시작확인.py [copy]"""
import sys, json, hashlib, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RS2 = [f'r.{x}.{z}' for x in range(4) for z in range(4)]
RSB1 = [f'r.{x}.4' for x in range(4)]
RS = RS2 + RSB1
assert 'r.9.3' not in RS and len(RS) == 20
BK = WS/'백업/05-0B2'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2] if len(p_) > 2 else None
out = dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 허용리전=RS, B2리전=RS2, B1남긴띠리전=RSB1, 리전={})
ok = True
for r in RS:
    f = r+'.mca'; h = sha(REGION/f)
    out['리전'][f] = dict(지금=h, 목록=REF.get(f), 같음=h == REF.get(f))
    if h != REF.get(f): ok = False
out['통과'] = ok
if ok and 'copy' in sys.argv:
    if BK.exists() and any(BK.iterdir()):
        for r in RS:
            assert sha(BK/(r+'.mca')) == out['리전'][r+'.mca']['지금'], ('기존 백업이 다름', r)
        out['복사'] = '이미 있음(같음 확인)'
    else:
        BK.mkdir(parents=True, exist_ok=True)
        for r in RS:
            shutil.copy2(REGION/(r+'.mca'), BK/(r+'.mca'))
        out['복사'] = str(BK)
    for r in RS:
        f = r+'.mca'; hb = sha(BK/f); assert hb == out['리전'][f]['지금']
        out['리전'][f]['백업해시'] = hb
    (QA/'05-0B2_백업.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
(QA/'05-0B2_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: v['같음'] for k, v in out['리전'].items()}), '통과', ok, out.get('복사'))
if not ok: sys.exit(3)
