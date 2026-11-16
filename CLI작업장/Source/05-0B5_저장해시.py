"""05-0B5 끝: QA/05-0B5_저장해시.txt(허용 42리전: region/리전, 크기, sha256 — 탭) + 산출물/05-0B5_변경리전.txt(백업과 다른 리전만)."""
import hashlib, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
BJ = json.loads((WS/'QA/05-0B5_백업.json').read_text(encoding='utf8'))
lines, chg = [], []
for f in sorted(BJ['리전']):
    b = (REGION/f).read_bytes(); h = hashlib.sha256(b).hexdigest()
    lines.append(f'region/{f}\t{len(b)}\t{h}')
    if h != BJ['리전'][f]['백업해시']: chg.append(f)
(WS/'QA/05-0B5_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
(WS/'산출물/05-0B5_변경리전.txt').write_text('\n'.join(chg)+'\n', encoding='utf8')
print(len(lines), '바뀐', len(chg), '그대로', sorted(set(BJ['리전']) - set(chg)))
