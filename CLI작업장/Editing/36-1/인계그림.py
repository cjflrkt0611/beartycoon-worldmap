"""입구마다 걸어 들어오는 쪽에서 본 그림 한 장(넣은 결과 세계에서). python 인계그림.py 던1 …"""
import sys,os,json; NN=sys.argv[1:]; from 틀 import *
NAME=dict(던1='이끼 동굴',던2='은빛 고목의 사냥터',던3='모래 왕묘',던4='잿불 동굴(꾸밈 없음)',던5='천공 신전',던6='빙하 동굴',던7='가라앉은 진주 신전',던8='금지된 서고',던9='심연 균열',광1='물레방아 광산',광3='고목 뿌리 광산',광4='묻힌 태양 신전',광5='검은 용광로',광6='쌍풍차 절벽',광7='푸른 빙벽',광8='침수된 해문',광9='거대 버섯 수렁',광10='별빛 결정궁')
for n in NN:
    r=json.load(open(f'_인계재기_{n}.json',encoding='utf8')); x,y,z=r['자리']; f=np.array(r['보는쪽'],float); d=dict(던7=9.,던8=8.,던2=20.,던5=22.).get(n,14.); b=(x-60,x+61,z-60,z+61,y-20,y+50); V=CC.C.load_box(Path(os.environ['WT']),*b)[:70,:121,:121]; O=(b[0],b[4],b[2]); sf=(TT['air']|TT['plant'])[V]
    while d>5:
        ex,ez=x+f[0]*d,z+f[1]*d; k=[h for h in range(-6,5) if sf[y+h-O[1],int(round(ez))-O[2],int(round(ex))-O[0]] and sf[y+h+1-O[1],int(round(ez))-O[2],int(round(ex))-O[0]] and not sf[y+h-1-O[1],int(round(ez))-O[2],int(round(ex))-O[0]]]
        if k: h=min(k,key=abs); break
        d-=1
    else: h=0
    sky=bool(sf[y+2-O[1]:,int(round(ez))-O[2],int(round(ex))-O[0]].all()); 찍기(V,O,[(f'{n} {NAME[n]}  {x} {y} {z}',(ex,y+h+1.7,ez),(float(x),y+3.6,float(z)),82)],f'_인계_{n}.jpg',None,1,(720,450),not sky,1); print(n,'눈',round(d),h,'하늘' if sky else '안')
