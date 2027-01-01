"""지형별 큰 구경거리 예시 9가지: 정본 땅(읽기만)에 얹어 같은 자리에서 본 지금/놓은 뒤. python 큰예시.py <저장> [번호…]"""
import sys,os,math,json; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/../37-1'); sys.path[:0]=[H,'.','../39-0','../28-0']
import numpy as np; from multiprocessing import Pool; from PIL import Image,ImageDraw,ImageFont
_s=open(H+'/장면.py',encoding='utf8').read()
class B:
    def __init__(s,seed): s.b={}; s.r=np.random.default_rng(seed)
    def p(s,x,y,z,n,**a): s.b[int(round(x)),int(round(y)),int(round(z))]=(s.섞(n) if isinstance(n,(list,tuple)) else n,a); return s
    def 섞(s,L): return L[int(s.r.integers(len(L)))]
    def 원(s,x,y,z,R,n,안=0,**a):
        q=int(R+1); [s.p(x+i,y,z+j,n,**a) for i in range(-q,q+1) for j in range(-q,q+1) if 안<=math.hypot(i,j)<=R]; return s
def 기둥바위(b):   # 화끈화끈마운틴: 모난 기둥이 다발로 솟고 꼭대기에서 연기
    C=[(0,0,24)]+[(4.2*math.cos(t),4.2*math.sin(t),21-3*(k%3)) for k,t in enumerate(np.arange(6)*math.pi/3+.3)]+[(8.3*math.cos(t),8.3*math.sin(t),13-(k*5)%9) for k,t in enumerate(np.arange(12)*math.pi/6)]
    for k,(x,z,h) in enumerate(sorted(C,key=lambda q:q[2])):
        m=('basalt','basalt','smooth_basalt','blackstone')[k%4]
        for y in range(-4,int(h)): b.원(x,y,z,2.25,m if y<h-1 else 'polished_basalt',**({'axis':'y'} if m=='basalt' or y>=h-1 else {}))
        if k%3==1:
            q=math.hypot(x,z) or 1
            for y in range(0,int(h*.7)): b.p(x+x/q*2+math.sin(y*.8)*.6,y,z+z/q*2,'magma_block' if y%3 else 'shroomlight')
    b.원(0,24,0,1.2,'blackstone'); b.p(0,24,0,'hay_block',axis='y'); b.p(0,25,0,'campfire',lit=True,signal_fire=True)
def 풍차(b):   # 드르렁들판: 날개 하나가 부러진 낡은 풍차
    S=['cobblestone','cobblestone','mossy_cobblestone','andesite']; W=['white_terracotta','calcite','white_terracotta','diorite']
    for y in range(-4,17):
        R=4.9-.1*max(y,0); [b.p(i,y,j,(S if y<6 or b.r.random()<.12 else W)) for i in range(-6,7) for j in range(-6,7) if R-1.15<math.hypot(i,j)<=R]
    for i,j in((0,5),(0,4)): b.p(i,0,j,'air'); b.p(i,1,j,'air')
    for y,a in((9,0),(9,180),(4,90)): x,z=4*math.sin(math.radians(a+40)),4*math.cos(math.radians(a+40)); b.p(x,y,z,'dark_oak_planks')
    for k in range(6):
        R=5.6-k*1.02
        for i in range(-6,7):
            for j in range(-6,7):
                if R-1.3<math.hypot(i,j)<=R and not(i>1 and j<-1 and k<4): b.p(i,17+k,j,['dark_oak_planks','dark_oak_planks','spruce_planks'])
    b.p(0,23,0,'dark_oak_fence'); [b.p(0,14,z,'stripped_spruce_log',axis='z') for z in(5,6,7)]
    for k,a in enumerate((20,110,200,290)):
        L=12 if k!=2 else 5; dx,dy=math.cos(math.radians(a)),math.sin(math.radians(a))
        for t in np.arange(0,L,.5): b.p(dx*t,14+dy*t,7,'stripped_spruce_log',axis='y')
        if k==2: continue
        for t in np.arange(3,L,.5):
            for w in(1,2): (w==1 or b.r.random()<.86) and b.p(dx*t-dy*w,14+dy*t+dx*w,7,'white_wool' if (int(t)+k)%4 else 'light_gray_wool')
def 버섯(b):   # 꾸벅나른숲: 숲 지붕 위로 나온 큰 버섯
    def one(x,z,h,R,c,기=1.5):
        for y in range(-4,h): t=y/h; b.원(x+math.sin(t*2.2)*기,y,z+math.cos(t*2)*기*.5,(2.3 if y<3 else 1.6) if R>6 else 1.1,'mushroom_stem')
        x+=math.sin(2.2)*기; z+=math.cos(2)*기*.5; n=int(R*.62)
        for k in range(n+1):
            r=R*math.sqrt(max(0,1-(k/(n+.6))**2)); b.원(x,h+k,z,r,c,안=max(0,r-2.4) if k<n else 0)
        b.원(x,h,z,R-2.2,'mushroom_stem',안=1.5)
        for a in np.arange(7)*2*math.pi/7: b.p(x+(R*.55)*math.cos(a),h-1,z+(R*.55)*math.sin(a),'shroomlight')
        for a,k in((.6,.72),(1.7,.5),(2.9,.76),(4.0,.5),(5.2,.68)):   # 갓 위 흰 점(가장자리 말고 어깨에)
            yy=round(k*n); r=R*math.sqrt(max(0,1-(yy/(n+.6))**2))-.4; [b.p(x+r*math.cos(a+w/max(r,2)),h+yy+v,z+r*math.sin(a+w/max(r,2)),'white_wool') for w in(-1,0,1) for v in((0,) if R<6 else (0,1)) if (round(x+r*math.cos(a+w/max(r,2))),h+yy+v,round(z+r*math.sin(a+w/max(r,2)))) in b.b]
    one(0,0,24,9.4,'purple_terracotta'); one(13,5,13,5.4,'brown_mushroom_block',1); one(-12,6,9,4.4,'purple_terracotta',.6)
def 물길다리(b):   # 바스락노을숲: 끊긴 옛 물길 다리
    M=['stone_bricks','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','cobblestone']
    def leg(x,h): [b.p(x+i,y,j,M) for y in range(-5,h) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2) if max(abs(i),abs(j))<(3 if y<3 else 2) or 0]
    for x in(-16,-4,8): leg(x,17)
    for x in range(-18,16):
        c=min((-16,-4,8),key=lambda q:abs(q-x)); u=min(abs(x-c),6); top=21 if x<10 else 21-(x-10)*3-int(b.r.integers(2)); lo=17-0+0 if u>=5 else 17-int(math.sqrt(max(0,25-(5-u)**2))*0)-max(0,4-u)
        for y in range(lo,top+1): [b.p(x,y,j,M) for j in(-1,0,1)]
        if top==21: [b.p(x,22,j,M) for j in(-1,1) if b.r.random()<.8]
    for x,z,y in((-15,2,15),(-5,-2,12),(9,2,14),(3,2,20)): [b.p(x,y-k,z,'oak_leaves',persistent=True) for k in range(0,int(b.r.integers(4,9)))]
    for x in(-10,2): [b.p(x,16-k,0,'iron_chain',axis='y') for k in range(3)]; b.p(x,13,0,'lantern',hanging=True)
    for x,y,z in((14,0,2),(15,0,1),(17,0,-2),(13,0,-3),(14,1,2)): b.p(x,y,z,M)
def 얼음(b):   # 겨울잠설원: 얼음 가시 다발
    for k,(a,t,h,r) in enumerate(((0,0,25,3),(.5,.42,17,2.3),(1.9,.5,14,2.1),(3.,.35,19,2.4),(4.2,.55,12,2),(5.3,.45,15,2.1))):
        x0,z0=(0,0) if k==0 else (3.4*math.cos(a),3.4*math.sin(a)); dx,dz=math.cos(a)*t,math.sin(a)*t
        for y in range(-4,h): R=r*(1-(max(y,0)/h)**1.6)+.35; b.원(x0+dx*y,y,z0+dz*y,R,['packed_ice','packed_ice','blue_ice'] if y<h*.6 else ['packed_ice','ice','packed_ice'])
    for i in range(-9,10):
        for j in range(-9,10): d=math.hypot(i,j); d<8.5+b.r.random() and [b.p(i,y,j,'snow_block') for y in range(-3,int((8.5-d)*.32)) if (i,y,j) not in b.b]
def 바위문(b):   # 텁터비사막: 바람이 뚫은 바위 문
    T=['red_sandstone','orange_terracotta','terracotta','red_sandstone','brown_terracotta','orange_terracotta','yellow_terracotta']
    for x in range(-20,21):
        for y in range(-5,25):
            for z in range(-6,7):
                n=.9*math.sin(x*.5+y*.3)+.8*math.sin(y*.55+z*.7); out=(x/18)**2+((y)/(22+n))**2+(z/(4.8+n*.5-.07*max(y,0)))**2; inn=((x-2)/9.6)**2+((y)/(14.5))**2
                if (y<0 and abs(x)<17 and abs(x-2)>8 and abs(z)<4) or (y>=0 and out<1 and inn>1): b.p(x,y,z,T[int((y+math.sin(x*.2)*1.2+20)//2.2)%7])
    [b.p(x,0,z,'red_sandstone') for x,z in((13,7),(14,7),(-12,-7),(6,8),(-16,6))]
def 깃대(b):   # 둥실구름고원: 바람을 보여 주는 긴 천
    for k,(x,z,h,c) in enumerate(((0,0,25,('light_blue_wool','white_wool')),(-7,4,19,('yellow_wool','white_wool')),(7,5,17,('white_wool','light_blue_wool')),(-4,-7,15,('orange_wool','white_wool')),(8,-6,21,('cyan_wool','white_wool')))):
        for y in range(-4,h): b.p(x,y,z,'stripped_spruce_log',axis='y')
        b.p(x,h,z,'lightning_rod'); [b.p(x+i,y,z+j,'cobblestone') for y in range(-3,1) for i in(-1,0,1) for j in(-1,0,1) if (i,j)!=(0,0)]
        L=int(h*.62)
        for t in range(1,L):
            w=4.2*(1-t/L*.6); dy=-t*.22+1.1*math.sin(t*.5+k); [b.p(x+t,h-2+round(dy)-v,z+round(.8*math.sin(t*.4+k)),c[(t//4)%2]) for v in range(0,max(2,round(w)))]
def 등탑(b):   # 그믐달 늪지대: 진흙에 기운 등탑
    M=['mud_bricks','mud_bricks','packed_mud','mossy_cobblestone']; off=lambda y:max(y,0)*.26
    for y in range(-5,18):
        for i in range(-3,4):
            for j in range(-3,4):
                m=max(abs(i),abs(j)); 
                if m==3 and abs(i)==abs(j): b.p(i+off(y),y,j,'dark_oak_log',axis='y')
                elif m==3 and not(y in(9,10) and min(abs(i),abs(j))==0): b.p(i+off(y),y,j,M)
    for i in range(-4,5):
        for j in range(-4,5): b.p(i+off(18),18,j,'dark_oak_planks'); max(abs(i),abs(j))==4 and b.p(i+off(18),19,j,'dark_oak_fence')
    for i in(-3,3):
        for j in(-3,3): [b.p(i+off(18),y,j,'dark_oak_log',axis='y') for y in range(19,23)]
    b.원(off(18),19,0,1.2,'sea_lantern'); b.원(off(18),20,0,1.2,'sea_lantern'); b.p(off(18),21,0,'sea_lantern')
    for k in range(5): R=5-k; [b.p(i+off(18),23+k,j,['dark_oak_planks','spruce_planks']) for i in range(-R,R+1) for j in range(-R,R+1) if max(abs(i),abs(j)) in(R,R-1)]
    for t in range(0,16): b.p(off(14)+4+t*.55,13-t,0,'dark_oak_log',axis='y'); b.p(off(14)+4+t*.55,13-t,1,'dark_oak_log',axis='y')
def 큰꽃(b):   # 살랑꽃 화원: 고개 숙인 큰 꽃
    def f(x,z,h,R,c,a):
        for y in range(-4,h): t=max(y,0)/h; b.원(x+math.cos(a)*5*t*t,y,z+math.sin(a)*5*t*t,1.2 if R>5 else .6,['green_terracotta','lime_terracotta','green_terracotta'])
        X,Z=x+math.cos(a)*5,z+math.sin(a)*5
        for s_ in(.35,.6): u=a+2.2*(1 if s_<.5 else -1); [b.p(x+math.cos(a)*5*s_**2+math.cos(u)*t_,h*s_+t_*.45-(t_/5)**3,z+math.sin(a)*5*s_**2+math.sin(u)*t_+w*.8,'lime_terracotta') for t_ in np.arange(0,7,.5) for w in((-1,0,1) if 1.5<t_<5.5 else (0,))]
        for i in np.arange(-R,R+.1,.5):
            for j in np.arange(-R,R+.1,.5):
                d=math.hypot(i,j); q=math.atan2(j,i); r=R*(.66+.34*abs(math.cos(q*3)))
                if d<=r:
                    T=.95; u=i; n_=(d/R)**2*2.6   # u 위쪽, j 옆, n_ 앞으로 오목
                    fx=u*-math.sin(T)*0+n_*math.sin(T)-u*math.cos(T)*1.; fy=n_*math.cos(T)+u*math.sin(T); c_='yellow_wool' if d<R*.25 else c[0] if d<R*.74 else c[1]
                    for e in((0,) if d>=R*.25 else (0,1)): b.p(X+(fx+e*math.sin(T))*math.cos(a)-j*math.sin(a),h+fy+e*math.cos(T),Z+(fx+e*math.sin(T))*math.sin(a)+j*math.cos(a),c_)
    f(0,0,21,9.5,('pink_wool','magenta_wool'),.6); f(-9,5,11,4.4,('white_wool','pink_wool'),2.6); f(6,-9,8,3.8,('yellow_wool','orange_wool'),5)
L=[(1,'연기 나는 기둥바위','화끈화끈마운틴',492,612,기둥바위),(2,'날개 부러진 풍차','드르렁들판',2508,3012,풍차),(3,'숲 위로 솟은 버섯','꾸벅나른숲',804,2820,버섯),(4,'끊긴 물길 다리','바스락노을숲',2580,972,물길다리),(5,'얼음 가시','겨울잠설원',4380,1188,얼음),(6,'바람이 뚫은 바위 문','텁터비사막',4596,2772,바위문),(7,'바람 깃대','둥실구름고원',5580,1740,깃대),(8,'기운 등탑','그믐달 늪지대',1020,4092,등탑),(9,'고개 숙인 큰 꽃','살랑꽃 화원',3636,5196,큰꽃)]
앞={2:20,4:20,6:15,7:10,8:40,9:56}
def one(k):
    from 공용 import rdw,io,TT; G={'__name__':'x','__file__':H+'/장면.py','sys':sys,'os':os}; exec(_s[:_s.index('def nmof(v)')],G); GD=G['GD']; from 놓기 import bid
    n,nm,땅,x,z,f=L[k]; Q=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); g=Q['ground']; y=int(np.median(g[z-3:z+4,x-3:x+4]))+1; G['지금'][0]=G['색'].get(str(Q['biomes'][Q['biome'][z,x]])); r=100; O=(x-r,y-45,z-r); V=rdw(x-r,x+r,z-r,z+r,y-45,y+50).copy(); b=B(n); f(b); A=V.copy()
    for (i,j,l),(q,a) in b.b.items():
        I=(j+45,l+r,i+r); hard=not(TT['air'][V[I]] or TT['plant'][V[I]] or TT['tree'][V[I]] or TT['fluid'][V[I]])
        if j<0 and hard: continue
        A[I]=bid(q,a)
    hm=np.maximum(Q['top'],g); best=None
    for D_ in(58,66,50,42):
        for t in range(0,360,10):
            for w in(0,3):
                ex,ez=x+D_*math.sin(math.radians(t)),z+D_*math.cos(math.radians(t)); ey=float(g[int(ez),int(ex)])+2.62+w; s=np.linspace(0.03,.8,60); bl=0
                for ty in(2,8,18): q=(hm[(ez+(z-ez)*s).astype(int),(ex+(x-ex)*s).astype(int)]>ey+(y+ty-ey)*s).mean(); bl+=q+.35*(q>0)
                sc=bl+(w>0)*.15+abs(D_-58)*.004+abs(ey-y-3)*.01+(.9*(1-math.cos(math.radians((t-앞[n]) if n not in(4,6) else 2*(t-앞[n])))) if n in 앞 else (.0 if math.cos(math.radians(t-40))>0 else .12))
                if best is None or sc<best[0]: best=(sc,(ex,ey,ez),t)
    e=best[1]; im=[GD.pic(GD.Sc(W,O),e,(x,y+11,z),58,size=(560,380),ss=2) for W in(V,A)]; return k,im,(round(best[0],2),best[2],len(b.b),[int(v) for v in(x,y,z)])
if __name__=='__main__':
    ks=[int(a)-1 for a in sys.argv[2:]] or list(range(9)); os.makedirs(H+'/본',exist_ok=True)
    with Pool(3) as p:
        for k,im,q in p.imap_unordered(one,ks,chunksize=1): [i.save(H+f'/본/_큰{k+1}_{j}.png') for j,i in enumerate(im)]; print(k+1,L[k][1],q)
    w,h=560,380; I=Image.new('RGB',(3*(w+14)+14,3*(h*2+62)+14),(247,246,240)); d=ImageDraw.Draw(I); F=lambda n,s:ImageFont.truetype(n,s)
    for k in range(9):
        X,Y=14+(k%3)*(w+14),14+(k//3)*(h*2+62); d.text((X,Y),f'{L[k][0]}. {L[k][1]}',font=F('malgunbd.ttf',25),fill=(40,38,34)); d.text((X+w,Y+8),L[k][2],font=F('malgun.ttf',18),fill=(100,94,84),anchor='ra')
        for j in(0,1):
            if os.path.exists(H+f'/본/_큰{k+1}_{j}.png'): I.paste(Image.open(H+f'/본/_큰{k+1}_{j}.png'),(X,Y+40+j*(h+4))); d.text((X+8,Y+46+j*(h+4)),('지금','놓은 뒤')[j],font=F('malgunbd.ttf',18),fill=(255,255,255),stroke_width=3,stroke_fill=(20,20,20))
    I.save(sys.argv[1],quality=89)
