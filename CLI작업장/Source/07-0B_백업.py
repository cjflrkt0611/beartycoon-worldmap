"""07-0B 시작 확인 + 백업 (06-0 공통 규칙 1). 큐 0039.
쓸 수 있는 리전 후보:
  마술학원 A+수도교 B + 둘레 마감 24칸: r.3.8
  쌍둥이산 뜬 블록 뒷정리: r.3.7
  바람의 수도원 W1 + 둘레: r.9.3 (다리·쉼터 블록 변경 0일 때만), r.10.3 (둘레 띠가 X5120에 닿을 때만)
기준: QA/리전해시_작업장월드.txt 와 QA/*_저장해시.txt 중 그 리전을 마지막으로 적은 것(수정 시각 순).
엔티티: 작업장에 entities/ 폴더가 없음을 확인해 기록한다(새로 만듦).
실행: python -I Source/07-0B_백업.py"""
import json, shutil, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
QA = WS/'QA'; BK = WS/'백업/07-0B'
OW = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld'
REGION = OW/'region'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
USE = {'r.3.8': '마술학원·수도교', 'r.3.7': '쌍둥이산 뒷정리', 'r.9.3': '바람의 수도원', 'r.10.3': '바람 둘레 띠(닿을 때만)'}
recs = []
f = QA/'리전해시_작업장월드.txt'; recs.append((f.stat().st_mtime, f.name, f))
for f in QA.glob('*_저장해시.txt'):
    if f.name.startswith('07-0B'): continue
    recs.append((f.stat().st_mtime, f.name, f))
recs.sort()
LAST = {}; ANY = {}
for mt, nm, f in recs:
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca') and not p_[0].startswith('entities'):
            rn = Path(p_[0]).name
            LAST[rn] = (p_[2], nm, time.strftime('%m-%d %H:%M', time.localtime(mt)))
            ANY.setdefault(rn, []).append((nm, p_[2]))
BK.mkdir(parents=True, exist_ok=True)
out = {}; ok = True
for r in USE:
    rn = r+'.mca'; src = REGION/rn; hs = sha(src); last = LAST.get(rn)
    passed = last is not None and last[0] == hs
    out[rn] = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)),
                   최근기록=dict(파일=last[1], 시각=last[2]) if last else None, 최근기록과같음=passed,
                   같은기록=[n for n, h in ANY.get(rn, []) if h == hs], 용도=USE[r], 시작확인='PASS' if passed else 'FAIL')
    ok &= passed
ent = OW/'entities'
info_ent = dict(entities폴더있음=ent.exists(), 파일=sorted(p.name for p in ent.glob('*.mca')) if ent.exists() else [])
(QA/'07-0B_시작확인.json').write_text(json.dumps(dict(리전=out, 엔티티=info_ent), ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items(): print(k, v['시작확인'], v['최근기록'])
print('엔티티', info_ent)
print('PASS', sum(v['시작확인'] == 'PASS' for v in out.values()), '/', len(out))
if not ok: raise SystemExit('시작 확인 실패 — 멈춤')
for r in USE:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn; info = out[rn]
    if dst.exists():
        hb = sha(dst); info['백업'] = '기존'; info['백업해시'] = hb
        if hb != info['작업장해시']: raise SystemExit(f'{rn}: 기존 백업이 지금 작업장과 다르다')
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == info['작업장해시']; info['백업'] = '복사'; info['백업해시'] = hb
(QA/'07-0B_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전=out, 엔티티=info_ent), ensure_ascii=False, indent=1), encoding='utf8')
print('백업 끝', len(out))
