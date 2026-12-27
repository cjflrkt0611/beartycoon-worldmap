import sys; from PIL import Image; from pathlib import Path; P=Path('../../Preview/29-2'); out=sys.argv[1]; R=[[Image.open(P/f'_v_{n}_{s}_{k}.png').resize((800,500),Image.LANCZOS) for s in('전','후')] for n,k in (q.split(':') for q in sys.argv[2:])]
W=Image.new('RGB',(1608,508*len(R)-8),'white'); [W.paste(m,(i*808,j*508)) for j,r in enumerate(R) for i,m in enumerate(r)]; W.save(P/out)
