"""06-4 시작 확인 + 백업 (06-0 공통 규칙 1). 대상 = 화산 창 r.0–3 × r.0–4(용암 천·남쪽 비탈 높이 눈) + 뜬 블록 정리 리전.
지금 작업장 해시를 ① QA/리전해시_작업장월드.txt(11/16 14:01, 검토 세션 갱신) ② 앞 단계 QA/*_저장해시.txt 와 대조. 통과하면 백업/06-4/ 로 복사, QA/06-4_백업.json.
실행: python -I Source/06-4_백업.py"""
import sys, json, shutil, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
QA = WS/'QA'; BK = WS/'백업/06-4'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
VOLC = [f'r.{x}.{z}' for x in range(4) for z in range(5)]
FLOAT = ['r.8.3', 'r.4.7', 'r.3.6', 'r.2.5', 'r.3.7', 'r.5.5', 'r.7.6', 'r.7.2', 'r.10.1', 'r.10.2', 'r.11.4']
REGS = VOLC+[r for r in FLOAT if r not in VOLC]
assert 'r.9.3' not in REGS
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
SAVED = {}
for f in sorted(QA.glob('*_저장해시.txt'), key=lambda p: p.stat().st_mtime):
    if f.name.startswith('06-4'): continue
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'): SAVED[Path(p_[0]).name] = (p_[2], f.name)
BK.mkdir(parents=True, exist_ok=True)
out = {}; ok = True
for r in REGS:
    rn = r+'.mca'; src = REGION/rn
    hs = sha(src)
    info = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)), 기준목록과같음=(hs == REF.get(rn)),
                저장해시와같음=(SAVED[rn][0] == hs, SAVED[rn][1]) if rn in SAVED else None, 용도='화산' if r in VOLC else '뜬블록')
    passed = info['기준목록과같음'] or (rn in SAVED and SAVED[rn][0] == hs)
    info['시작확인'] = 'PASS' if passed else 'FAIL'
    ok &= passed
    out[rn] = info
(QA/'06-4_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items():
    if v['시작확인'] != 'PASS': print(k, v)
print('PASS', sum(v['시작확인'] == 'PASS' for v in out.values()), '/', len(out), '기준목록과같음', sum(v['기준목록과같음'] for v in out.values()))
if not ok: raise SystemExit('시작 확인 실패 — 멈춤')
for r in REGS:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn; info = out[rn]
    if dst.exists():
        hb = sha(dst); info['백업'] = '기존'; info['백업해시'] = hb
        if hb != info['작업장해시']: raise SystemExit(f'{rn}: 기존 백업이 지금 작업장과 다르다 — 확인 필요')
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == info['작업장해시']; info['백업'] = '복사'; info['백업해시'] = hb
(QA/'06-4_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전=out), ensure_ascii=False, indent=1), encoding='utf8')
print('백업 끝', len(out))
