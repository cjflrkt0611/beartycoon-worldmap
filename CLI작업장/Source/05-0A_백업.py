"""05-0A 시험 구역 백업: 시험 구역이 걸친 리전을 지금 작업장 월드에서 백업/05-0시험/ 으로 복사하고 지금 파일 해시를 적는다.
- 기준은 '지금 파일 해시'(04-1B 결과가 들어 있을 수 있음). QA/리전해시_작업장월드.txt 와 같은지는 참고로 적는다.
- 이미 백업이 있으면 덮어쓰지 않고(=이미 한 번 적용한 뒤) 백업 해시만 확인한다.
출력: QA/05-0A_백업.json. 실행: python -I Source/05-0A_백업.py"""
import sys, json, shutil, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/05-0시험'; QA = WS/'QA'
ALLOW = ['r.3.4', 'r.3.5', 'r.1.4', 'r.2.4', 'r.7.2', 'r.8.2', 'r.7.3', 'r.8.3', 'r.9.5', 'r.10.5']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
BK.mkdir(parents=True, exist_ok=True)
out = {}
for r in ALLOW:
    rn = r+'.mca'; src = REGION/rn; dst = BK/rn; hs = sha(src)
    info = dict(작업장해시=hs, 수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(src.stat().st_mtime)), 해시목록과같음=hs == REF.get(rn))
    if dst.exists():
        hb = sha(dst); info.update(백업='기존', 백업해시=hb, 백업과작업장같음=hb == hs)
    else:
        shutil.copy2(src, dst); hb = sha(dst); assert hb == hs; info.update(백업='복사', 백업해시=hb, 백업과작업장같음=True)
    out[rn] = info
(QA/'05-0A_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M:%S'), 허용리전=ALLOW, 리전=out), ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items(): print(k, v['백업'], '해시목록과같음', v['해시목록과같음'], '백업=작업장', v['백업과작업장같음'])
