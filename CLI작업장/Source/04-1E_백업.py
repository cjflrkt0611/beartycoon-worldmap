"""04-1E 시작 확인 + 백업 (06-0 공통 규칙 1).
대상 6리전(04-1B 변경리전 7개 중 r.9.3 제외)의 지금 작업장 해시를 QA/리전해시_작업장월드.txt 또는 최근 저장해시와 대조 → 통과하면 백업/04-1E/ 로 복사, QA/04-1E_백업.json.
- 이미 백업이 있으면 덮어쓰지 않고, 기록 해시와 같은지만 확인.
실행: python -I Source/04-1E_백업.py"""
import sys, json, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import REGION, sha
QA = WS/'QA'
BK = WS/'백업/04-1E'
REGS = ['r.8.3', 'r.8.4', 'r.9.2', 'r.9.4', 'r.10.3', 'r.10.4']
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
# 이 연속 작업 앞 단계 저장해시(있으면)
SAVED = {}
for f in sorted(QA.glob('*_저장해시.txt'), key=lambda p: p.stat().st_mtime):
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'): SAVED[Path(p_[0]).name] = (p_[2], f.name)
BK.mkdir(parents=True, exist_ok=True)
out = {}; ok = True
for r in REGS:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn
    hs = sha(src)
    info = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)),
                기준목록과같음=(hs == REF.get(rn)), 저장해시와같음=(SAVED[rn][0] == hs, SAVED[rn][1]) if rn in SAVED else None)
    passed = info['기준목록과같음'] or (rn in SAVED and SAVED[rn][0] == hs)
    info['시작확인'] = 'PASS' if passed else 'FAIL'
    if not passed: ok = False
    out[rn] = info
if not ok:
    (QA/'04-1E_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    raise SystemExit('시작 확인 실패 — 멈춤')
for r in REGS:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn; info = out[rn]
    if dst.exists():
        hb = sha(dst); info['백업'] = '기존'; info['백업해시'] = hb; info['백업=작업장'] = hb == info['작업장해시']
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == info['작업장해시']; info['백업'] = '복사'; info['백업해시'] = hb; info['백업=작업장'] = True
(QA/'04-1E_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전=out), ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items(): print(k, v)
