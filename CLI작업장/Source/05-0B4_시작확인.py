"""05-0B4 시작 확인(06-0 공통 규칙 1): B4 22리전 + B3 남긴띠 5리전(r.6.1–6.3, r.7.3, r.7.4) 해시를
가장 최근 기준(QA/06-3_저장해시.txt 에 있으면 그것, 없으면 QA/리전해시_작업장월드.txt)과 대조. 다르면 멈춤.
같으면 백업/05-0B4/ 에 복사 + QA/05-0B4_백업.json. 실행: python -I Source/05-0B4_시작확인.py [copy]"""
import sys, json, hashlib, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RSB4 = ['r.6.0'] + [f'r.7.{z}' for z in range(0, 3)] + [f'r.8.{z}' for z in range(0, 5)] + [f'r.9.{z}' for z in range(0, 5)] \
       + [f'r.10.{z}' for z in range(1, 5)] + [f'r.11.{z}' for z in range(1, 5)]
RSM = ['r.6.1', 'r.6.2', 'r.6.3', 'r.7.3', 'r.7.4']
RS = RSB4 + RSM
assert len(RSB4) == 22 and len(RS) == 27
BK = WS/'백업/05-0B4'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def readh(fn):
    d = {}
    for l in (QA/fn).read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if p_[0].startswith('region/') and len(p_) > 2: d[p_[0][7:]] = p_[2]
    return d
BASE = readh('리전해시_작업장월드.txt'); H63 = readh('06-3_저장해시.txt')
out = dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 허용리전=RS, B4리전=RSB4, B3남긴띠리전=RSM, 기준='06-3_저장해시(있으면) > 리전해시_작업장월드', 리전={})
ok = True
for r in RS:
    f = r+'.mca'; h = sha(REGION/f)
    ref, src = (H63[f], '06-3_저장해시') if f in H63 else (BASE.get(f), '리전해시_작업장월드')
    out['리전'][f] = dict(지금=h, 기준=ref, 기준파일=src, 같음=h == ref)
    if h != ref: ok = False
out['통과'] = ok
if ok and 'copy' in sys.argv:
    if BK.exists() and any(BK.iterdir()):
        for r in RS:
            assert sha(BK/(r+'.mca')) == out['리전'][r+'.mca']['지금'], ('기존 백업이 다름', r)
        out['복사'] = '이미 있음(같음 확인)'
    else:
        BK.mkdir(parents=True, exist_ok=True)
        for r in RS: shutil.copy2(REGION/(r+'.mca'), BK/(r+'.mca'))
        out['복사'] = str(BK)
    for r in RS:
        f = r+'.mca'; hb = sha(BK/f); assert hb == out['리전'][f]['지금']; out['리전'][f]['백업해시'] = hb
    (QA/'05-0B4_백업.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
(QA/'05-0B4_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: (v['같음'], v['기준파일']) for k, v in out['리전'].items()}, ensure_ascii=False), '통과', ok, out.get('복사'))
if not ok: sys.exit(3)
