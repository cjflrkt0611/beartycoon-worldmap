"""전역 시안 자리 번호 지도, 그림 제목·위 그림 다시 쓰기. python 전역지도.py 지도|마감 [번호…]"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); from PIL import Image,ImageDraw,ImageFont; Image.MAX_IMAGE_PIXELS=None; D=H44+'/../../../output/47-0_전역꾸밈'
T='''1 들밀밭 3622 2452 들밀밭과 허수아비|2 바람언덕 3772 3648 바람맞이 언덕|3 비버못 3926 3170 통나무 둑 못|4 주막터 4076 2312 굴뚝만 남은 주막|5 눈녹은못 4336 1572 눈 녹은 못|6 고사리숲 5650 1782 고사리 숲의 통나무 굴|7 얼음못 4348 862 얼음낚시 못|8 눈솔숲 4052 1398 눈 덮인 솔숲 장작터|9 꽃바위 3292 3396 꽃과 바위 언덕|10 호박밭 3312 776 가을 호박밭|11 반딧불못 1588 4970 반딧불 못|12 안개숲 1962 2628 빛바랜 숲의 돌문|13 온천단 688 318 층층 온천못|14 꺼진굴 588 1346 내려앉은 용암굴|15 등대터 1084 212 무너진 등대|16 나룻배못 1138 3896 가라앉은 나룻배|17 버섯둔덕 2076 4982 큰 버섯 둔덕|18 마른못 4440 3504 말라 가는 못|19 묻힌기둥 5404 3800 모래에 묻힌 기둥길|20 바람돌 4440 2606 바람이 깎은 돌기둥|21 골짜기샘 5632 4036 골짜기의 숨은 샘|22 개미탑들 4206 3112 흙탑 초원|23 물마시는곳 5784 3082 초원 웅덩이|24 이끼문 884 3484 이끼 낀 아치|25 돌탑골 2108 3794 나그네 돌탑|26 옛목장 2376 4088 돌담 목장|27 개울목 2954 2181 단풍 든 물굽이|28 금빛나무 3564 2042 언덕의 금빛 큰 나무|29 나무꾼 2586 2180 그루터기 빈터'''
T=[(int(a[0]),a[1],int(a[2]),int(a[3]),' '.join(a[4:])) for a in (r.split(' ') for r in T.split('|'))]; 옛=[(3503,2528),(3472,3702),(2732,2638),(2330,3460),(1556,1424),(714,1600),(604,975)]
f=lambda n:ImageFont.truetype('malgunbd.ttf',n)
if sys.argv[1]=='지도':
    I=Image.open(H44+'/../../../output/월드맵_전체지도/전체지도_20270101.png').convert('RGB').resize((2400,2400),Image.LANCZOS); d=ImageDraw.Draw(I)
    for x,z in 옛: x,z=x*.4,z*.4; d.ellipse((x-9,z-9,x+9,z+9),fill=(120,120,120),outline=(255,255,255),width=2)
    for n,k,x,z,t in T: x,z=x*.4,z*.4; c=(222,110,30) if n>26 else (200,40,50); d.ellipse((x-20,z-20,x+20,z+20),fill=c,outline=(255,255,255),width=3); d.text((x,z),str(n),font=f(24),fill=(255,255,255),anchor='mm')
    d.rectangle((10,2270,800,2390),fill=(250,250,250)); d.text((22,2276),'빨강 1~26 새 시안   주황 27~29 바스락노을숲 시안',font=f(26),fill=(30,30,30)); d.text((22,2312),'회색 이미 정본에 넣은 일곱 곳   (위가 북쪽)',font=f(26),fill=(30,30,30)); d.text((22,2348),'2027-01-01 지금 정본을 읽어 그린 지도',font=f(26),fill=(30,30,30)); I.save(D+'/00_전체지도.jpg',quality=88)
else:
    import subprocess; ns=[int(a) for a in sys.argv[2:]]; Q=[t for t in T if t[0] in ns]; tmp=f'{H44}/본/_위_{os.getpid()}.png'; subprocess.run([sys.executable,'-W','ignore','-X','utf8',H44+'/위그림.py',tmp]+[q[1] for q in Q],check=True); W=Image.open(tmp).convert('RGB')
    for i,(n,k,x,z,t) in enumerate(Q):
        p=f'{D}/{n:02d}_{k}.jpg'; I=Image.open(p); d=ImageDraw.Draw(I); d.rectangle((0,0,1806,59),fill=(250,250,250)); d.text((14,6),f'{n}. {t}   ({x}, {z})',font=f(34),fill=(30,30,30)); u=W.crop((i*804,120,i*804+800,618)).resize((900,560),0); ImageDraw.Draw(u).text((12,8),'위에서 본 모습(위가 북쪽)',font=f(26),fill=(255,255,255),stroke_width=3,stroke_fill=(20,20,20)); I.paste(u,(906,623)); I.save(p,quality=88)
    os.remove(tmp)
