"""한 곳을 한 장으로: 지금·꾸민 뒤·다른 눈높이·위에서. python 한장.py <폴더> 번호:이름:제목 …"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44]; from 보기 import *; from PIL import ImageDraw,ImageFont; import subprocess
if __name__=='__main__':
    dst=sys.argv[1]; T=[a.split(':') for a in sys.argv[2:]]; J=[]
    for n,k,t in T: a,b=list(N3[k])[:2]; J+=[(a,'전'),(a,'후'),(b,'후')]
    tmp=f'{H44}/본/_위_{os.getpid()}.png'; subprocess.run([sys.executable,'-W','ignore','-X','utf8',H44+'/위그림.py',tmp]+[t[1] for t in T],check=True); 위=Image.open(tmp).convert('RGB')
    with Pool(4) as p: R=p.map(one,J,chunksize=1)
    F=ImageFont.truetype('malgunbd.ttf',26); G_=ImageFont.truetype('malgunbd.ttf',34)
    for i,(n,k,t) in enumerate(T):
        I=Image.new('RGB',(1806,1186),(250,250,250)); ImageDraw.Draw(I).text((14,8),f'{n}. {t}',font=G_,fill=(30,30,30)); u=위.crop((i*804,120,i*804+800,618)).resize((900,560),0)
        for j,(o,s) in enumerate(zip(R[i*3:i*3+3]+[u],('지금','꾸민 뒤','꾸민 뒤, 다른 쪽에서','위에서 본 모습(위가 북쪽)'))): ImageDraw.Draw(o).text((12,8),s,font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(20,20,20)); I.paste(o,(j%2*906,60+j//2*563))
        I.save(f'{dst}/{int(n):02d}_{k}.jpg',quality=88); print(n,k,flush=True)
    os.remove(tmp)
