"""04-1B 백업: 대상 7리전을 지금 작업장 월드(B1·B2·B3 적용 상태)에서 백업/04-1/ 로 복사하고, 지금 파일 해시를 QA/04-1B_백업.json 에 적는다.
- 이미 백업이 있으면 덮어쓰지 않고, 작업장과 같은지만 확인(다르면 = 이미 적용된 뒤이므로 백업을 그대로 둔다).
- 참고로 QA/리전해시_작업장월드.txt(이전 목록)·백업/03-2B3 와 같은지도 적는다(판단에는 쓰지 않음).
실행: python -I Source/04-1B_백업.py"""
import sys, json, shutil, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import REGION, BK41, ALLOW41, sha
QA = WS/'QA'
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
BK41.mkdir(parents=True, exist_ok=True)
out = {}
for r in ALLOW41:
    rn = r+'.mca'; src = REGION/rn; dst = BK41/rn
    hs = sha(src)
    b3 = WS/'백업/03-2B3'/rn
    info = dict(작업장해시=hs, 작업장수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)),
                이전목록과같음=(hs == REF.get(rn)), 백업03_2B3과같음=(sha(b3) == hs) if b3.exists() else None)
    if dst.exists():
        hb = sha(dst); info['백업'] = '기존'; info['백업해시'] = hb; info['백업=작업장'] = hb == hs
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == hs; info['백업'] = '복사'; info['백업해시'] = hb; info['백업=작업장'] = True
    out[rn] = info
(QA/'04-1B_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 리전=out), ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items(): print(k, v)
