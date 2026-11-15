"""06-2 시작 확인 + 백업 (06-0 공통 규칙 1). 후보 = 섬 리전 r.5–7 × r.8–10 (네 섬 + 중앙 해역).
지금 작업장 해시를 ① QA/리전해시_작업장월드.txt ② 앞 단계 QA/*_저장해시.txt 와 대조. 통과하면 백업/06-2/ 로 복사, QA/06-2_백업.json.
실행: python -I Source/06-2_백업.py"""
import sys, json, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import REGION, sha
QA = WS/'QA'
BK = WS/'백업/06-2'
REGS = [f'r.{x}.{z}' for x in range(5, 8) for z in range(8, 11)]
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
SAVED = {}
for f in sorted(QA.glob('*_저장해시.txt'), key=lambda p: p.stat().st_mtime):
    if f.name.startswith('06-2'): continue
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'): SAVED[Path(p_[0]).name] = (p_[2], f.name)
BK.mkdir(parents=True, exist_ok=True)
out = {}; ok = True
for r in REGS:
    rn = r+'.mca'; src = REGION/rn
    hs = sha(src)
    info = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)), 기준목록과같음=(hs == REF.get(rn)),
                저장해시와같음=(SAVED[rn][0] == hs, SAVED[rn][1]) if rn in SAVED else None)
    passed = info['기준목록과같음'] or (rn in SAVED and SAVED[rn][0] == hs)
    info['시작확인'] = 'PASS' if passed else 'FAIL'
    ok &= passed; out[rn] = info
(QA/'06-2_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print('PASS', sum(v['시작확인'] == 'PASS' for v in out.values()), '/', len(out))
if not ok: raise SystemExit('시작 확인 실패 — 멈춤')
for r in REGS:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn; info = out[rn]
    if dst.exists():
        hb = sha(dst); info['백업'] = '기존'; info['백업해시'] = hb
        if hb != info['작업장해시']: raise SystemExit(f'{rn}: 기존 백업이 지금 작업장과 다르다 — 확인 필요')
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == info['작업장해시']; info['백업'] = '복사'; info['백업해시'] = hb
(QA/'06-2_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전=out), ensure_ascii=False, indent=1), encoding='utf8')
print('백업 끝', len(out))
