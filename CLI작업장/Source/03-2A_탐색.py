"""03-2A 탐색(읽기만): 참고 자료 위치·W 마스크 npz 구조 확인."""
from pathlib import Path
import numpy as np, zipfile, sys
ROOT = Path(__file__).resolve().parents[2]
for d in ['여백 공간 채우기', '통합월드_W07/Editing']:
    p = ROOT/d
    print('==', d, p.exists())
    if p.exists():
        for f in sorted(p.iterdir()):
            print('  ', f.name, f.stat().st_size if f.is_file() else 'DIR')
z = ROOT/'여백 공간 채우기/여백공간_지역연결_설정자료.docx'
if z.exists():
    with zipfile.ZipFile(z) as zf:
        for i in zf.infolist(): print('  docx:', i.filename, i.file_size)
m = ROOT/'통합월드_W07/Editing/01_W구역_W05.npz'
if m.exists():
    d = np.load(m, allow_pickle=False)
    for k in d.files:
        a = d[k]; print('npz', k, a.dtype, a.shape, (np.unique(a)[:20] if a.size < 5e7 and a.dtype != np.float32 else ''))
