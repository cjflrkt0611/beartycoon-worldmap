import sys; from PIL import Image
from pathlib import Path; H=Path(__file__).resolve().parent
L=[int(i) for i in sys.argv[2].split(',')]; I=[Image.open(H/f'그림_{i:02d}.png') for i in L]; w,h=I[0].size; W=Image.new('RGB',(w*2,h*((len(I)+1)//2)))
for i,m in enumerate(I): W.paste(m,(i%2*w,i//2*h))
W.save(H/f'모음_{sys.argv[1]}.png')
