"""05-0B1 시작 확인: 작업장 B1 후보 21리전 해시 = QA/리전해시_작업장월드.txt 인지 확인(다르면 멈춤), 같으면 백업/05-0B1/ 에 복사 + QA/05-0B1_백업.json.
r.9.3 은 읽지 않는다. 실행: python -I Source/05-0B1_시작확인.py [copy]"""
import sys, json, hashlib, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RS = [f'r.0.{z}' for z in range(4, 8)] + [f'r.1.{z}' for z in range(4, 9)] + [f'r.2.{z}' for z in range(4, 10)] + [f'r.3.{z}' for z in range(4, 10)]
assert 'r.9.3' not in RS and len(RS) == 21
BK = WS/'백업/05-0B1'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2] if len(p_) > 2 else None
out = dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 허용리전=RS, 리전={})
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
    (QA/'05-0B1_백업.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
(QA/'05-0B1_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: v['같음'] for k, v in out['리전'].items()}), '통과', ok, out.get('복사'))
if not ok: sys.exit(3)
