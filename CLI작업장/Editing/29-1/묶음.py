from PIL import Image; from pathlib import Path; P=Path('../../Preview/29-1'); R=[]
for n in('골목','골짜기','비탈'): R.append([Image.open(P/f'_v_{n}_{a}.png').resize((800,500),Image.LANCZOS) for a in('지금_0','길_0','길_1')])
W=Image.new('RGB',(2416,1516),'white'); [W.paste(m,(i*808,j*508)) for j,r in enumerate(R) for i,m in enumerate(r)]; W.save(P/'고원길_셋.png')
