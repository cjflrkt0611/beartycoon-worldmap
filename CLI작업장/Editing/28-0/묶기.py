"""묶기.py <곳> <번호,…> <출력> : 위 지금 / 아래 안"""
import sys; from PIL import Image; from pathlib import Path; P=Path(__file__).resolve().parents[2]/'Preview/28-0'; sc,no,o=sys.argv[1:4]; no=no.split(','); hs=sys.argv[4].split(',') if len(sys.argv)>4 else ['지금','안']
I=[[Image.open(P/f'_v_{sc}_{h}_{k}.png').resize((800,500),Image.LANCZOS) for h in hs] for k in no]; W=Image.new('RGB',(808*len(hs)-8,508*len(no)-8),'white')
for j,r in enumerate(I):
    for i,m in enumerate(r): W.paste(m,(i*808,j*508))
W.save(P/o); print(W.size)
