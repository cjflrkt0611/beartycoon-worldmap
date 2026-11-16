"""06-7 시작 확인 + 백업 (06-0 공통 규칙 1). 대상 = 동굴 출구 r.8.3·r.10.4, 03-1 설산 오르막 r.9.1·r.9.2.
지금 작업장 해시를, 그 리전을 마지막으로 기록한 파일(QA/*_저장해시.txt 와 QA/리전해시_작업장월드.txt 중 수정 시각이 가장 늦은 것)과 대조.
통과하면 백업/06-7/ 로 복사, QA/06-7_백업.json.
실행: python -I Source/06-7_백업.py"""
import json, shutil, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
QA = WS/'QA'; BK = WS/'백업/06-7'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
CAVE = ['r.8.3', 'r.10.4']
SNOWM = ['r.9.1', 'r.9.2']
REGS = CAVE+SNOWM
assert 'r.9.3' not in REGS
recs = []
f = QA/'리전해시_작업장월드.txt'
recs.append((f.stat().st_mtime, f.name, f))
for f in QA.glob('*_저장해시.txt'):
    if f.name.startswith('06-7'): continue
    recs.append((f.stat().st_mtime, f.name, f))
recs.sort()
LAST = {}; ANY = {}
for mt, nm, f in recs:
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'):
            rn = Path(p_[0]).name
            LAST[rn] = (p_[2], nm, time.strftime('%m-%d %H:%M', time.localtime(mt)))
            ANY.setdefault(rn, []).append((nm, p_[2]))
BK.mkdir(parents=True, exist_ok=True)
out = {}; ok = True
for r in REGS:
    rn = r+'.mca'; src = REGION/rn
    hs = sha(src)
    last = LAST.get(rn)
    passed = last is not None and last[0] == hs
    info = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)),
                최근기록=dict(파일=last[1], 시각=last[2]) if last else None, 최근기록과같음=passed,
                같은기록=[n for n, h in ANY.get(rn, []) if h == hs], 용도='동굴' if r in CAVE else '03-1 설산')
    info['시작확인'] = 'PASS' if passed else 'FAIL'
    ok &= passed
    out[rn] = info
(QA/'06-7_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items(): print(k, v['시작확인'], v['최근기록'], v['같은기록'])
print('PASS', sum(v['시작확인'] == 'PASS' for v in out.values()), '/', len(out))
if not ok: raise SystemExit('시작 확인 실패 — 멈춤')
for r in REGS:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn; info = out[rn]
    if dst.exists():
        hb = sha(dst); info['백업'] = '기존'; info['백업해시'] = hb
        if hb != info['작업장해시']: raise SystemExit(f'{rn}: 기존 백업이 지금 작업장과 다르다 — 확인 필요')
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == info['작업장해시']; info['백업'] = '복사'; info['백업해시'] = hb
(QA/'06-7_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전=out), ensure_ascii=False, indent=1), encoding='utf8')
print('백업 끝', len(out))
