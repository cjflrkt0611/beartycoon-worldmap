"""06-5 시작 확인 + 백업 (06-0 공통 규칙 1). 대상 = ① 유성의 폭포 동굴 r.8.3·r.10.4 ② 쌍둥이산 r.2–4 × r.6–7 ③ 사막 r.7–11 × r.5–7.
지금 작업장 해시를, 그 리전을 마지막으로 기록한 파일(QA/*_저장해시.txt 와 QA/리전해시_작업장월드.txt 중 수정 시각이 가장 늦은 것)과 대조.
가장 최근 기록과 같으면 통과. 통과하면 백업/06-5/ 로 복사, QA/06-5_백업.json.
실행: python -I Source/06-5_백업.py"""
import json, shutil, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
QA = WS/'QA'; BK = WS/'백업/06-5'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
CAVE = ['r.8.3', 'r.10.4']
TWIN = [f'r.{x}.{z}' for x in (2, 3, 4) for z in (6, 7)]
DES = [f'r.{x}.{z}' for x in range(7, 12) for z in (5, 6, 7)]
REGS = CAVE+TWIN+DES
assert 'r.9.3' not in REGS
recs = []
f = QA/'리전해시_작업장월드.txt'
recs.append((f.stat().st_mtime, f.name, f))
for f in QA.glob('*_저장해시.txt'):
    if f.name.startswith('06-5'): continue
    recs.append((f.stat().st_mtime, f.name, f))
recs.sort()
LAST = {}      # 리전 → (해시, 파일, 시각) — 가장 늦은 기록이 덮어씀
ANY = {}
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
    if not src.exists(): out[rn] = dict(시작확인='없음'); continue
    hs = sha(src)
    last = LAST.get(rn)
    passed = last is not None and last[0] == hs
    info = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)),
                최근기록=dict(파일=last[1], 시각=last[2]) if last else None, 최근기록과같음=passed,
                같은기록=[n for n, h in ANY.get(rn, []) if h == hs], 용도='동굴' if r in CAVE else ('쌍둥이산' if r in TWIN else '사막'))
    info['시작확인'] = 'PASS' if passed else 'FAIL'
    ok &= passed
    out[rn] = info
(QA/'06-5_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items():
    if v['시작확인'] != 'PASS': print(k, v)
print('PASS', sum(v['시작확인'] == 'PASS' for v in out.values()), '/', len(out))
if not ok: raise SystemExit('시작 확인 실패 — 멈춤')
for r in REGS:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn; info = out[rn]
    if dst.exists():
        hb = sha(dst); info['백업'] = '기존'; info['백업해시'] = hb
        if hb != info['작업장해시']: raise SystemExit(f'{rn}: 기존 백업이 지금 작업장과 다르다 — 확인 필요')
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == info['작업장해시']; info['백업'] = '복사'; info['백업해시'] = hb
(QA/'06-5_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전=out), ensure_ascii=False, indent=1), encoding='utf8')
print('백업 끝', len(out))
