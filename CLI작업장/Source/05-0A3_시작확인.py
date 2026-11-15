"""05-0A3 시작 확인: 작업장 6리전 해시 = QA/리전해시_작업장월드.txt 인지 확인(다르면 멈춤), 같으면 백업/05-0A3/ 에 복사 + QA/05-0A3_백업.json.
r.9.3 은 0019(다리) 작업이라 읽지 않는다(해시도 재지 않음). 실행: python -I Source/05-0A3_시작확인.py [copy]"""
import sys, json, hashlib, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RS = ['r.0.3', 'r.8.5', 'r.1.4', 'r.2.4', 'r.9.5', 'r.10.5']
assert 'r.9.3' not in RS
BK = WS/'백업/05-0A3'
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
        # 이미 있으면 덮어쓰지 않고 같은지 확인만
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
    (QA/'05-0A3_백업.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
(QA/'05-0A3_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: v['같음'] for k, v in out['리전'].items()}), '통과', ok, out.get('복사'))
if not ok: sys.exit(3)
