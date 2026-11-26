r"""11-5 시작 확인 + 백업: 대상 리전 해시 = QA/리전해시_작업장월드.txt 인지 보고 백업/11-5/ 로 복사(이미 있으면 덮지 않음). python -I -X utf8 -B 11-5_백업.py"""
import hashlib, json, shutil
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
RG = WS / '월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
REGS = ['r.9.2.mca', 'r.9.3.mca', 'r.9.4.mca', 'r.10.2.mca', 'r.10.3.mca', 'r.10.4.mca', 'r.8.3.mca']
ref = {}
for l in (WS / 'QA/리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p = l.split('\t')
    if len(p) >= 3: ref[p[0]] = p[2]
BK = WS / '백업/11-5'; BK.mkdir(parents=True, exist_ok=True)
out = {}
for r in REGS:
    h = hashlib.sha256((RG / r).read_bytes()).hexdigest()
    same = ref.get('region/' + r) == h
    if not (BK / r).exists(): shutil.copy2(RG / r, BK / r)
    hb = hashlib.sha256((BK / r).read_bytes()).hexdigest()
    out[r] = dict(지금해시=h, 기준과같음=same, 백업해시=hb, 백업같음=(hb == h))
print(json.dumps(out, ensure_ascii=False, indent=1))
(WS / 'QA/11-5').mkdir(parents=True, exist_ok=True)
(WS / 'QA/11-5/백업.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
