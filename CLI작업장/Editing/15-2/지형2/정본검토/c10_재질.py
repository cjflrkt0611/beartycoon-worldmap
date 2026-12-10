"""15-2 엘프 고리 정본 검토 10 (읽기만): 바뀐 곳 지면 맨 위 재질(음영 없이) 전/후 확대 + 재질 비율."""
import sys, json, collections
from pathlib import Path
import numpy as np
from PIL import Image
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
H = Path(__file__).parent; BK = WS/'백업/15-2/엘프고리_전/region'
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
COL = {'grass_block': (96, 150, 62), 'dirt': (125, 92, 62), 'coarse_dirt': (150, 110, 80), 'stone': (128, 128, 128), 'andesite': (160, 160, 165), 'tuff': (90, 95, 85), 'podzol': (110, 80, 40)}
out = {}
for nm, (x0, z0, x1, z1) in {'안부318': (1100, 2600, 1220, 2700), '봉우리235': (720, 2560, 860, 2700)}.items():
    ims = []
    for tag, base in (('전', BK), ('후', None)):
        V, (X0, Z0) = L.read_box(x0, z0, x1, z1, base=base); nm_ = io.REG.names
        nat = np.array([n in NAT or n.endswith('_ore') for n in nm_])[V]; t = 383-np.argmax(nat[::-1], 0)
        top = np.take_along_axis(V, t[None], 0)[0][z0-Z0:z1-Z0, x0-X0:x1-X0]
        img = np.array([[COL.get(nm_[q], (220, 60, 200)) for q in row] for row in top], np.uint8)
        ims.append(Image.fromarray(img).resize((img.shape[1]*4, img.shape[0]*4), Image.NEAREST))
        out[nm+'_'+tag] = collections.Counter(nm_[q] for q in top.ravel()).most_common(6)
    o = Image.new('RGB', (ims[0].width*2+10, ims[0].height), (255, 255, 255)); o.paste(ims[0], (0, 0)); o.paste(ims[1], (ims[0].width+10, 0)); o.save(H/f'확대_재질_{nm}.png')
print(json.dumps(out, ensure_ascii=False))
