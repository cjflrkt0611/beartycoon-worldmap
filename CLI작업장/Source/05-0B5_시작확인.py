"""05-0B5 시작 확인(06-0 공통 규칙 1): B5 30리전 + 앞 묶음 남긴띠 12리전 해시를 기준과 대조. 다르면 멈춤.
기준: 가장 최근 파일부터 — QA/리전해시_작업장월드.txt(11-16 10:36, 검토 세션이 B4 뒤 갱신) > 05-0B4_저장해시 > 06-3 > 06-2 > 06-1 > 03-3E > 04-1E.
같으면 백업/05-0B5/ 에 복사 + QA/05-0B5_백업.json. 실행: python -I Source/05-0B5_시작확인.py [copy]"""
import sys, json, hashlib, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RSB5 = [f'r.8.{z}' for z in range(5, 9)] + [f'r.9.{z}' for z in range(5, 9)] + [f'r.10.{z}' for z in range(5, 9)] + [f'r.11.{z}' for z in range(5, 9)] \
       + [f'r.5.{z}' for z in range(8, 11)] + [f'r.6.{z}' for z in range(8, 11)] + [f'r.7.{z}' for z in range(7, 11)] + ['r.3.10'] + [f'r.4.{z}' for z in range(8, 11)]
RSM = ['r.3.7', 'r.3.8', 'r.3.9', 'r.4.7', 'r.6.6', 'r.6.7', 'r.7.5', 'r.7.6', 'r.8.4', 'r.9.4', 'r.10.4', 'r.11.4']
RS = RSB5 + RSM
assert len(RSB5) == 30 and len(RS) == 42
BK = WS/'백업/05-0B5'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def readh(fn):
    d = {}
    for l in (QA/fn).read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if p_[0].startswith('region/') and len(p_) > 2: d[p_[0][7:]] = p_[2]
    return d
REFS = [(fn, readh(fn)) for fn in ('리전해시_작업장월드.txt', '05-0B4_저장해시.txt', '06-3_저장해시.txt', '06-2_저장해시.txt', '06-1_저장해시.txt', '03-3E_저장해시.txt', '04-1E_저장해시.txt')]
out = dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 허용리전=RS, B5리전=RSB5, 남긴띠리전=RSM, 기준='가장 최근 파일(리전해시_작업장월드 11-16 10:36) 우선', 리전={})
ok = True
for r in RS:
    f = r+'.mca'; h = sha(REGION/f)
    ref, src = next(((d[f], fn) for fn, d in REFS if f in d), (None, '없음'))
    also = [fn for fn, d in REFS if d.get(f) == h]
    out['리전'][f] = dict(지금=h, 기준=ref, 기준파일=src, 같음=h == ref, 같은파일=also)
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
    (QA/'05-0B5_백업.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
(QA/'05-0B5_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: (v['같음'], v['기준파일']) for k, v in out['리전'].items()}, ensure_ascii=False), '통과', ok, out.get('복사'))
if not ok: sys.exit(3)
