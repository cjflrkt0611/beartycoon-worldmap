r"""11-2 새 설치팩 ↔ 정본 세계 설치팩(읽기만) 파일 대조. nbt는 압축 풀어 비교(gzip 시각 무시).
python -I -X utf8 cmp_old.py
"""
import gzip, json, os, re
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
NEW = WS / 'Editing/08-0_설치팩/bt_place'
OLD = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_place'))
LOG = WS / 'Editing/11-2/설치팩_생성.log'
name = {}
for line in open(LOG, encoding='utf-8'):
    m = re.search(r'\] (b\d{3}) (\S+) ', line)
    if m:
        name[m.group(1)] = m.group(2)


def files(root):
    return {str(p.relative_to(root)).replace('\\', '/'): p for p in root.rglob('*') if p.is_file()}


n, o = files(NEW), files(OLD)
def body(p):
    b = p.read_bytes()
    return gzip.decompress(b) if p.suffix == '.nbt' else b


diff = sorted(k for k in set(n) & set(o) if body(n[k]) != body(o[k]))
rep = dict(새=len(n), 정본=len(o), 새에만=sorted(set(n) - set(o))[:50], 정본에만=sorted(set(o) - set(n))[:50], 다른파일수=len(diff))
st = sorted({name.get(re.search(r'/(b\d{3})_t', k).group(1), '?') for k in diff if '/structure/' in k and re.search(r'/(b\d{3})_t', k)})
rep['다른구조물_건물'] = st
rep['다른함수'] = [k for k in diff if k.endswith('.mcfunction')][:80]
rep['다른함수수'] = len([k for k in diff if k.endswith('.mcfunction')])
rep['다른그밖'] = [k for k in diff if not k.endswith(('.mcfunction', '.nbt'))]
out = WS / 'QA/11-2/설치팩_정본비교.json'
json.dump(rep, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in rep.items() if k != '다른함수'}, ensure_ascii=False, indent=1))
print('다른 함수 앞 30', rep['다른함수'][:30])
