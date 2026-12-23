"""촛불 사당 세 방의 정답 그림. 들어서서 본 방향 그대로(아래가 들어온 쪽, 위가 푸른 문)"""
import json; from PIL import Image,ImageDraw,ImageFont; from 사당방 import 판; F=lambda s,b=1:ImageFont.truetype(('malgun.ttf','malgunbd.ttf')[b],s)
D=판(); S=44; W=sum(b['W']*S for b in D)+4*50; H=12*S+230; I=Image.new('RGB',(W,H),'#10262c'); d=ImageDraw.Draw(I); d.text((50,22),'이어지는 촛불 — 정답',font=F(34),fill='#8fe9ff'); d.text((50,70),'들어서서 바라본 모습입니다. 아래쪽이 들어온 쪽, 위쪽이 푸른 문입니다.',font=F(20,0),fill='white'); x0=50
for i,b in enumerate(D):
    w,h=b['W'],b['H']; y0=150+(12-h)*S; d.text((x0,y0-38),f'{i+1}번 방 · 초 {b["초"]}개',font=F(22),fill='#ffd36b'); bad={tuple(c) for c in b['막힘']}; T={tuple(c):k for k,t in enumerate(b['나무']) for c in t['목표']}; Q={tuple(t['샘']):k for k,t in enumerate(b['나무'])}; P={tuple(c):k for k,s in enumerate(b['풀이']) for c in s}; C=('#ff9a3c','#5cc8ff')
    for c in range(w):
        for r in range(h):
            X,Y=x0+c*S,y0+(h-1-r)*S; q=(c,r); d.rectangle((X,Y,X+S-2,Y+S-2),fill='#2b3c40' if q in bad else ('#8b9696','#7b8686')[(c+r)%2])
            if q in bad: d.line((X+12,Y+12,X+S-14,Y+S-14),fill='#4d6066',width=3); d.line((X+S-14,Y+12,X+12,Y+S-14),fill='#4d6066',width=3)
            if q in T or q in Q: k=T.get(q,Q.get(q)); d.rectangle((X,Y,X+S-2,Y+S-2),fill=('#b4530c','#1f6fa8')[k]); d.text((X+S/2-1,Y+S/2-2),'불씨' if q in Q else '촛대',font=F(15),fill='white',anchor='mm')
            if q in P: d.ellipse((X+9,Y+9,X+S-11,Y+S-11),fill=C[P[q]],outline='#222',width=2)
    x0+=w*S+50
d.text((50,H-52),'둥근 점 = 초를 놓을 칸(주황은 붉은 불, 하늘은 푸른 불)     X = 물이나 돌이라 못 놓는 칸',font=F(20,0),fill='white'); I.save('../../Preview/24-1/사당2_정답.png'); print([len(sum(b['풀이'],[])) for b in D])
