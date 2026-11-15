"""05-0B1b 시작 확인: r.3.7·r.4.7 해시 = QA/리전해시_작업장월드.txt 인지 확인(다르면 멈춤).
B2(0022)가 두 리전을 바꾸지 않았는지: B2 변경리전 목록에 없음 + r.3.7 지금 해시 = B1 적용 기록의 저장해시.
같으면 백업/05-0B1b/ 에 복사 + QA/05-0B1b_백업.json. 실행: python -I Source/05-0B1b_시작확인.py [copy]"""
import sys, json, hashlib, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RS = ['r.3.7', 'r.4.7']
BK = WS/'백업/05-0B1b'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2] if len(p_) > 2 else None
b2 = [l.strip() for l in (WS/'산출물/05-0B2_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()]
b1rec = json.loads((QA/'05-0B1_적용_기록.json').read_text(encoding='utf8'))['리전']
out = dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 허용리전=RS, 리전={}, B2변경리전에있음=[r for r in RS if any(r in x for x in b2)])
ok = not out['B2변경리전에있음']
for r in RS:
    f = r+'.mca'; h = sha(REGION/f)
    d = dict(지금=h, 목록=REF.get(f), 같음=h == REF.get(f), 수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/f).stat().st_mtime)))
    if f in b1rec: d['B1저장해시'] = b1rec[f].get('저장해시'); d['B1저장과같음'] = h == d['B1저장해시']; ok &= d['B1저장과같음']
    out['리전'][f] = d
    if h != REF.get(f): ok = False
out['통과'] = ok
if ok and 'copy' in sys.argv:
    if BK.exists() and any(BK.iterdir()):
        for r in RS: assert sha(BK/(r+'.mca')) == out['리전'][r+'.mca']['지금'], ('기존 백업이 다름', r)
        out['복사'] = '이미 있음(같음 확인)'
    else:
        BK.mkdir(parents=True, exist_ok=True)
        for r in RS: shutil.copy2(REGION/(r+'.mca'), BK/(r+'.mca'))
        out['복사'] = str(BK)
    for r in RS:
        f = r+'.mca'; hb = sha(BK/f); assert hb == out['리전'][f]['지금']; out['리전'][f]['백업해시'] = hb
    (QA/'05-0B1b_백업.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
(QA/'05-0B1b_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out, ensure_ascii=False, indent=1))
if not ok: sys.exit(3)
