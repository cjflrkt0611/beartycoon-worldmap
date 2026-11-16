"""06-6 시작 확인 + 백업 (06-0 공통 규칙 1). 대상 = 툰드라·03-1 설산 r.6–11 × r.0–2, 바람 r.8–11 × r.2–5(r.9.3 포함: 다리·쉼터 블록 변경 0 조건),
로비 r.4–7 × r.4–7 (r.6.4·r.7.4는 로비 북쪽 산록·바람 서쪽 저지 접경).
지금 작업장 해시를, 그 리전을 마지막으로 기록한 파일(QA/*_저장해시.txt 와 QA/리전해시_작업장월드.txt 중 수정 시각이 가장 늦은 것)과 대조.
가장 최근 기록과 같으면 통과. 통과하면 백업/06-6/ 로 복사, QA/06-6_백업.json.
실행: python -I Source/06-6_백업.py"""
import json, shutil, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
QA = WS/'QA'; BK = WS/'백업/06-6'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
TUN = [f'r.{x}.{z}' for x in range(6, 12) for z in (0, 1, 2)]
WIND = [f'r.{x}.{z}' for x in range(8, 12) for z in (2, 3, 4, 5)]
LOB = [f'r.{x}.{z}' for x in range(4, 8) for z in (4, 5, 6, 7)]
REGS = list(dict.fromkeys(TUN+WIND+LOB))
recs = []
f = QA/'리전해시_작업장월드.txt'
recs.append((f.stat().st_mtime, f.name, f))
for f in QA.glob('*_저장해시.txt'):
    if f.name.startswith('06-6'): continue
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
    if not src.exists(): out[rn] = dict(시작확인='없음'); continue
    hs = sha(src)
    last = LAST.get(rn)
    passed = last is not None and last[0] == hs
    use = '+'.join(n for n, L_ in (('툰드라', TUN), ('바람', WIND), ('로비', LOB)) if r in L_)
    info = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)),
                최근기록=dict(파일=last[1], 시각=last[2]) if last else None, 최근기록과같음=passed,
                같은기록=[n for n, h in ANY.get(rn, []) if h == hs], 용도=use)
    info['시작확인'] = 'PASS' if passed else 'FAIL'
    ok &= passed
    out[rn] = info
(QA/'06-6_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items():
    if v['시작확인'] != 'PASS': print(k, v)
print('PASS', sum(v['시작확인'] == 'PASS' for v in out.values()), '/', len(out))
if not ok: raise SystemExit('시작 확인 실패 — 멈춤')
for r in REGS:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn; info = out[rn]
    if info['시작확인'] != 'PASS': continue
    if dst.exists():
        hb = sha(dst); info['백업'] = '기존'; info['백업해시'] = hb
        if hb != info['작업장해시']: raise SystemExit(f'{rn}: 기존 백업이 지금 작업장과 다르다 — 확인 필요')
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == info['작업장해시']; info['백업'] = '복사'; info['백업해시'] = hb
(QA/'06-6_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전={k: v for k, v in out.items() if v.get('시작확인') == 'PASS'}), ensure_ascii=False, indent=1), encoding='utf8')
print('백업 끝', len(out))
