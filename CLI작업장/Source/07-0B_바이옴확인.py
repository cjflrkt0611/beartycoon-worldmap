"""07-0B 바이옴·높이 눈 확인(읽기만): 높이 바뀐 열과 옮긴 칸 꼭대기의 바이옴, 그 높이 기온(바닐라 근사: 기온 - (Y-80)*0.05/40, 눈 < 0.15).
바이옴은 이번에 칠하지 않았다(둘레가 이미 늪 swamp / 고원 meadow). 출력 QA/07-0B_바이옴.json"""
import sys, json
from pathlib import Path
from collections import Counter
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import BIO, payload, parse, chunk_biomes
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
TEMP = {'minecraft:swamp': 0.8, 'minecraft:meadow': 0.5, 'minecraft:forest': 0.7, 'minecraft:stony_peaks': 1.0}
_cache = {}
def bio(x, y, z):
    k = (x//16, z//16)
    if k not in _cache:
        raw = (REGION/f'r.{x//512}.{z//512}.mca').read_bytes()
        _cache[k] = chunk_biomes(parse(payload(raw, 32*((z//16) % 32)+(x//16) % 32))[1])
    return BIO.names[_cache[k][(y+64)//16, ((y % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]]
H = np.load(WS/'Editing/07-0B_검수_높이.npz')
out = {}
for tag, G0, G1, x0, z0 in (('학원', H['G0A'], H['G1A'], 1600, 4160), ('바람', H['G0W'], H['G1W'], 4820, 1600)):
    zz, xx = np.nonzero(G0 != G1)
    out[f'{tag}_높이바뀐열_바이옴'] = dict(Counter(bio(int(x+x0), int(G1[z, x]), int(z+z0)) for z, x in zip(zz[::5], xx[::5])))
for tag, f, dy in (('학원', '07-0B_칸_학원.npz', 0), ('바람', '07-0B_칸_바람.npz', 4)):
    D = np.load(WS/'Editing'/f, allow_pickle=True)
    i = int(np.argmax(D['my'])); x, y, z = int(D['mx'][i]), int(D['my'][i])+dy, int(D['mz'][i])
    b = bio(x, y, z); t = TEMP.get(b, None)
    tt = None if t is None else round(t-(y-80)*0.05/40, 3)
    out[f'{tag}_꼭대기'] = dict(좌표=[x, y, z], 바이옴=b, 기온근사=tt, 눈=(tt is not None and tt < 0.15), 여유_눈까지블록=None if t is None else int((tt-0.15)/(0.05/40)))
(WS/'QA/07-0B_바이옴.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(out)
