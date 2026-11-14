"""03-2A 탐색2(읽기만): docx 안 참고 이미지 꺼내기(작은 사본) + 본문 텍스트 + owner npz 구조."""
from pathlib import Path
import numpy as np, zipfile, re, sys, io
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
z = ROOT/'여백 공간 채우기/여백공간_지역연결_설정자료.docx'
with zipfile.ZipFile(z) as zf:
    xml = zf.read('word/document.xml').decode('utf8')
    rels = zf.read('word/_rels/document.xml.rels').decode('utf8')
    print(re.findall(r'Id="(rId\d+)"[^>]*Target="(media/[^"]+)"', rels))
    # 문단 텍스트(이미지 위치 표시)
    for para in re.findall(r'<w:p[ >].*?</w:p>', xml, flags=re.S):
        t = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', para))
        im = re.findall(r'r:embed="(rId\d+)"', para)
        if t.strip() or im: print('P:', t, im)
    for n in zf.namelist():
        if n.startswith('word/media/'):
            im = Image.open(io.BytesIO(zf.read(n))); print(n, im.size)
            im.thumbnail((1600, 1600)); im.convert('RGB').save(OUT/(Path(n).stem+'.jpg'), quality=88)
d = np.load(ROOT/'통합월드_W07/Editing/01_owner_W05.npz')
for k in d.files:
    a = d[k]; print('owner', k, a.dtype, a.shape, np.unique(a)[:40])
