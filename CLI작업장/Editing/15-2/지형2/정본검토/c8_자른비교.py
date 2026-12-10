"""15-2 엘프 고리 정본 검토 8 (읽기만): 위 그림 전/후를 같은 자리로 잘라 나란히."""
from pathlib import Path
from PIL import Image
H = Path(__file__).parent; BX0, BZ0 = 380, 2260
a, b = Image.open(H/'위_전.png'), Image.open(H/'위_후.png')
for nm, (x0, z0, x1, z1) in {'북서봉우리': (620, 2440, 900, 2720), '북동안부_폭포': (1080, 2560, 1400, 2900), '남안부110': (760, 3000, 1040, 3260), '전체': (380, 2260, 1560, 3400)}.items():
    box = (x0-BX0, z0-BZ0, x1-BX0, z1-BZ0); s = 2 if nm != '전체' else 0.5
    ca, cb = a.crop(box), b.crop(box); w, h = int(ca.width*s), int(ca.height*s)
    out = Image.new('RGB', (w*2+10, h), (255, 255, 255)); out.paste(ca.resize((w, h), Image.NEAREST), (0, 0)); out.paste(cb.resize((w, h), Image.NEAREST), (w+10, 0))
    out.save(H/f'비교_위_{nm}.png')
for nm in ('봉우리235', '안부318_폭포쪽', '안부110', '고리안_북동테', '남서조감'):
    a_, b_ = Image.open(H/f'눈_{nm}_전.png'), Image.open(H/f'눈_{nm}_후.png')
    out = Image.new('RGB', (a_.width, a_.height*2+8), (255, 255, 255)); out.paste(a_, (0, 0)); out.paste(b_, (0, a_.height+8)); out.save(H/f'비교_눈_{nm}.png')
