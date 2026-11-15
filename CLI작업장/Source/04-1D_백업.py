"""04-1D 백업: r.9.3 을 지금 작업장 월드에서 백업/04-1D/ 로 복사하고 해시를 QA/04-1D_백업.json 에 적는다.
QA/리전해시_작업장월드.txt 의 r.9.3 해시와 다르면 멈춘다. 이미 백업이 있으면 덮어쓰지 않고 해시만 확인.
실행: python -I Source/04-1D_백업.py"""
import sys, json, shutil, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/04-1D'; QA = WS/'QA'
RN = 'r.9.3.mca'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
src = REGION/RN; dst = BK/RN
hs = sha(src)
if hs != REF.get(RN):
    raise SystemExit(f'작업장 {RN} 해시 {hs} ≠ 해시목록 {REF.get(RN)} — 중단')
BK.mkdir(parents=True, exist_ok=True)
if dst.exists():
    hb = sha(dst); how = '기존'
    if hb != hs: raise SystemExit(f'기존 백업 해시 {hb} ≠ 작업장 {hs} — 중단(이미 적용한 뒤라면 백업이 기준)')
else:
    shutil.copy2(src, dst); hb = sha(dst); how = '복사'; assert hb == hs
c_ = json.loads((QA/'04-1C_적용_기록.json').read_text(encoding='utf8'))['리전'][RN]['해시']
info = dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전={RN: dict(작업장해시=hs, 해시목록=REF.get(RN), 해시목록과같음=True, 백업=how, 백업해시=hb,
            C적용후해시와같음=(c_ == hs), 수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)))})
(QA/'04-1D_백업.json').write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding='utf8')
print(info)
