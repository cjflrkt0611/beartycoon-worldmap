"""06-6 눈 조사(읽기만): 검수의 '따뜻한 바이옴 눈 바닥' 열마다 전·후 맨 위 블록, 그 높이 바이옴 → QA/06-6_눈조사.json"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, BIO, payload, parse, chunk_volume, chunk_biomes
QA = WS/'QA'; BK = WS/'백업/06-6'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
pts = json.loads((QA/'06-6_검수.json').read_text(encoding='utf8'))['눈']['자리예']
out = []
for x, z in pts:
    rn = f'r.{x//512}.{z//512}.mca'; i = 32*((z//16) % 32)+(x//16) % 32
    row = dict(자리=[x, z])
    for tag, src in (('전', BK), ('후', REGION)):
        root = parse(payload((src/rn).read_bytes(), i))[1]; v = chunk_volume(root); b = chunk_biomes(root)
        col = v[:, z % 16, x % 16]
        ys = [y for y in range(384) if not REG.names[col[y]].endswith('air')]
        y = max(ys)
        bb = b[y//16, ((y % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]
        row[tag] = [y-64, REG.names[col[y]], REG.names[col[y-1]], BIO.names[bb]]
    out.append(row)
(QA/'06-6_눈조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for r in out: print(r)
