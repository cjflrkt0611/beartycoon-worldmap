"""06-3 시작 확인 + 백업 (06-0 공통 규칙 1). 후보 = B4·B5(섬 r.5–7 × r.8–10, r.9.3 제외) + 동쪽 연결 r.7.7.
지금 작업장 해시를 ① QA/리전해시_작업장월드.txt ② 앞 단계 QA/*_저장해시.txt(가장 최근 것) ③ 저장해시 파일이 없는 앞 단계 적용 기록과 대조.
통과하면 백업/06-3/ 로 복사, QA/06-3_백업.json. 이미 백업이 있으면 덮어쓰지 않고 해시만 확인.
실행: python -I Source/06-3_백업.py"""
import sys, json, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import REGION, sha
QA = WS/'QA'; OUTD = WS/'산출물'
BK = WS/'백업/06-3'
REGS = ['r.6.0', 'r.7.0', 'r.7.1', 'r.7.2', 'r.7.7'] + [f'r.8.{z}' for z in range(9)] + [f'r.9.{z}' for z in (0, 1, 2, 4, 5, 6, 7, 8)] + \
       [f'r.{x}.{z}' for x in (10, 11) for z in range(1, 9)]
assert 'r.9.3' not in REGS
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
SAVED = {}
for f in sorted(QA.glob('*_저장해시.txt'), key=lambda p: p.stat().st_mtime):
    if f.name.startswith('06-3'): continue
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'): SAVED[Path(p_[0]).name] = (p_[2], f.name)
REC = {}
for st in ('05-0B1', '05-0B1b', '05-0B2', '05-0B3'):
    f = QA/f'{st}_적용_기록.json'; lf = OUTD/f'{st}_변경리전.txt'
    if not f.exists() or not lf.exists(): continue
    ch = set(lf.read_text(encoding='utf8').split())
    for rn, info in json.loads(f.read_text(encoding='utf8'))['리전'].items():
        if rn in ch and info.get('저장해시'): REC[rn] = (info['저장해시'], st)
BK.mkdir(parents=True, exist_ok=True)
out = {}; ok = True
for r in REGS:
    rn = r+'.mca'; src = REGION/rn
    if not src.exists(): out[rn] = dict(시작확인='없음'); continue
    hs = sha(src)
    info = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)), 기준목록과같음=(hs == REF.get(rn)),
                저장해시와같음=(SAVED[rn][0] == hs, SAVED[rn][1]) if rn in SAVED else None, 적용기록과같음=(REC[rn][0] == hs, REC[rn][1]) if rn in REC else None)
    passed = info['기준목록과같음'] or (rn in SAVED and SAVED[rn][0] == hs) or (rn in REC and REC[rn][0] == hs)
    info['시작확인'] = 'PASS' if passed else 'FAIL'
    if not passed: ok = False
    out[rn] = info
(QA/'06-3_시작확인.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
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
(QA/'06-3_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전={k: v for k, v in out.items() if v.get('시작확인') == 'PASS'}), ensure_ascii=False, indent=1), encoding='utf8')
print('백업 끝', len(out))
