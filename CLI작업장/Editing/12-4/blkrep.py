"""26.2 블록 등록 목록 뽑기(게임 jar의 데이터 생성기 --reports) → QA\12-4\reports, 그 뒤 설치팩 조각 팔레트의 없는 블록 이름·속성 검사"""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter, defaultdict
R = Q / 'reports'
bj = R / 'reports' / 'blocks.json'
if not bj.exists():
    J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
    R.mkdir(exist_ok=True)
    p = subprocess.run([J, '-cp', (SRV / 'cp.txt').read_text().strip(), 'net.minecraft.data.Main', '--reports', '--output', str(R)], cwd=str(R), capture_output=True, text=True, errors='replace')
    print('데이터 생성기 종료', p.returncode, p.stdout[-300:], p.stderr[-300:])
B = json.load(open(bj, encoding='utf8')); print('등록 블록', len(B))
bad = defaultdict(Counter); badp = defaultdict(Counter); man = {e['n']: e for e in json.load(open(PACK.parent / '목록.json', encoding='utf8'))}
for f in sorted((PACK / 'data/bt_place/structure').glob('*.nbt')):
    pal, pos, st, nb, ne = tile(f.stem); cnt = np.bincount(st, minlength=len(pal)); n = f.stem.split('_')[0]
    for i, (nm, pr) in enumerate(pal):
        if nm not in B: bad[nm][n] += int(cnt[i]); continue
        ok = B[nm].get('properties', {})
        for k, v in pr.items():
            if k not in ok or v not in ok[k]: badp[f'{nm}[{k}={v}]'][n] += int(cnt[i])
out = dict(없는블록={k: {f"{n} {man[n]['stem']}": c for n, c in v.items()} for k, v in bad.items()}, 없는속성={k: {f"{n} {man[n]['stem']}": c for n, c in v.items()} for k, v in badp.items()})
json.dump(out, open(Q / '0_조각_없는블록.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=0)[:3000])
