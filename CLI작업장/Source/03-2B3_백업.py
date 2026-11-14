"""03-2B3 백업: 허용 36리전을 지금 작업장 월드(B1·B2 결과)에서 백업/03-2B3/ 로 복사한다.
- 복사 전 작업장 리전 해시 = QA/리전해시_작업장월드.txt 인지 확인(다르면 중단). 이미 있는 백업은 덮어쓰지 않고 해시만 확인.
- 백업/03-2/·백업/03-2B2/ 는 읽지도 쓰지도 않는다(B1·B2 결과를 지우지 않기 위해).
실행: python -I Source/03-2B3_백업.py"""
import sys, json, shutil, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b23_접경 import ALLOW
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
BK = WS/'백업/03-2B3'; QA = WS/'QA'
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
# 먼저 144리전 전부가 목록과 같은지(B2 뒤 아무도 안 썼는지)
bad = [p_.name for p_ in sorted(REGION.glob('*.mca')) if hashlib.sha256(p_.read_bytes()).hexdigest() != REF.get(p_.name)]
if bad: raise SystemExit(f'작업장 리전 해시가 목록과 다르다 {bad} — 중단')
BK.mkdir(parents=True, exist_ok=True)
out = {}
for r in ALLOW:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn
    hs = hashlib.sha256(src.read_bytes()).hexdigest()
    if hs != REF[rn]: raise SystemExit(f'{rn}: 작업장 해시가 목록과 다르다 — 중단')
    if dst.exists():
        hb = hashlib.sha256(dst.read_bytes()).hexdigest()
        if hb != hs: raise SystemExit(f'{rn}: 기존 백업이 작업장과 다르다 — 중단')
        out[rn] = ('기존', hs)
    else:
        shutil.copy2(src, dst)
        hb = hashlib.sha256(dst.read_bytes()).hexdigest()
        assert hb == hs
        out[rn] = ('복사', hs)
(QA/'03-2B3_백업.json').write_text(json.dumps(dict(작업장144리전_목록과같음=True, 백업=out), ensure_ascii=False, indent=1), encoding='utf8')
print(len(out), sum(1 for v in out.values() if v[0] == '복사'), '복사')
