from 공통검 import *
B=[('북서-서',4631,'z',1616,1872),('북서-가운데',4772,'z',1566,1674),('서-가운데',1891,'x',4661,4729),('가운데-남',5052,'z',2012,2118),('가운데-남동',5275,'z',1926,2094),('북동-가운데',5351,'z',1643,1730),('남-남동',2173,'x',5201,5250)]
def ends(k):
    t,a,ax,e0,e1=B[k]; return [(t+' 시작',(a+3,e0) if ax=='z' else (e0,a+3)),(t+' 끝',(a+3,e1) if ax=='z' else (e1,a+3))]
if __name__=='__main__':
    # 끝마다 60x60 높이 지도(전/후)
    k=int(sys.argv[1]); ims=[]
    for t,(x,z) in ends(k):
        b=(x-32,x+33,z-32,z+33,90,205); V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,[f'다리{k}'])
        for s,W in(('전',A),('후',V)):
            topmap(W,O,f'검토_다리끝_{k}.png',8,10); I=Image.open(PV/f'검토_다리끝_{k}.png').convert('RGB'); g=hmap(W,O); d=ImageDraw.Draw(I); f=ImageFont.truetype('malgun.ttf',11)
            for i in range(0,65,4):
                for j in range(0,65,4): d.text((j*8,i*8),str(int(g[i,j])),font=f,fill=(255,255,255),stroke_width=1,stroke_fill=(0,0,0))
            d.text((60,30),f'{t} {s}',font=ImageFont.truetype('malgun.ttf',22),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); ims.append(I)
    w,h=ims[0].size; J=Image.new('RGB',(w*2+6,h*2+6),'white'); [J.paste(I,((q%2)*(w+6),(q//2)*(h+6))) for q,I in enumerate(ims)]; J.save(PV/f'검토_다리끝_{k}.png')
