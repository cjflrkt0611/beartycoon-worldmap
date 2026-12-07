"""길 깔기 전 비교용 리전 폴더 만들기: 백업 27개 + 나머지는 지금 정본 복사(읽기용 임시)."""
import shutil, sys
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
out = WS/'Editing/15-0/길/_전base'; out.mkdir(exist_ok=True)
for f in L.AR.glob('r.*.mca'):
    b = WS/'백업/15-0/길_전/region'/f.name
    shutil.copy2(b if b.exists() else f, out/f.name)
print(out)
