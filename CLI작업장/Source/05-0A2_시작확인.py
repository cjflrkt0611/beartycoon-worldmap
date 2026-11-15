"""05-0A2 시작 확인: 작업장 9리전 해시 = QA/리전해시_작업장월드.txt 인지 확인, 같으면 지금 9리전을 백업/05-0A결과/에 복사.
백업/05-0시험/ 해시도 QA/05-0A_백업.json 과 대조. 출력 QA/05-0A2_시작확인.json. 실행: python -I Source/05-0A2_시작확인.py [copy]"""
import sys, json, hashlib, shutil
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RS = ['r.1.4', 'r.2.4', 'r.3.4', 'r.3.5', 'r.7.2', 'r.7.3', 'r.8.3', 'r.9.5', 'r.10.5']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2] if len(p_) > 2 else None
BJ = json.loads((QA/'05-0A_백업.json').read_text(encoding='utf8'))
out = dict(리전={}, 백업={})
ok = True
for r in RS + ['r.8.2', 'r.9.3']:
    f = r+'.mca'; h = sha(REGION/f)
    out['리전'][f] = dict(지금=h, 목록=REF.get(f), 같음=h == REF.get(f))
    if r in RS and h != REF.get(f): ok = False
for f, v in BJ['리전'].items():
    hb = sha(WS/'백업/05-0시험'/f); out['백업'][f] = hb == v['백업해시']
    if hb != v['백업해시']: ok = False
out['통과'] = ok
if ok and 'copy' in sys.argv:
    d = WS/'백업/05-0A결과'; d.mkdir(parents=True, exist_ok=True)
    for r in RS:
        shutil.copy2(REGION/(r+'.mca'), d/(r+'.mca'))
        assert sha(d/(r+'.mca')) == out['리전'][r+'.mca']['지금']
    out['복사'] = str(d)
(QA/'05-0A2_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: v['같음'] for k, v in out['리전'].items()}), '백업', all(out['백업'].values()), '통과', ok, out.get('복사'))
