"""37-6 종족 모습: 머리에 쓴 입체 모형(아이템 모델) + 몸통 겉껍질(장비 텍스처) + 피부색. 바닐라 리소스팩만 씀.
상자 좌표 = 플레이어 픽셀, 목이 (0,0,0), 머리 x±4 y0~8 z±4, +z 앞, -x 오른팔 쪽."""
import zlib,json,numpy as np
from PIL import Image
from 이름모습 import N
SK=dict(바위살=['a8674c','b87a5c','8f6c5d','9c7f6d','7f5f54'],잎귀=['f1e3c4','e6dcb4','dccfa0','d3d6a8'],깃머리=['a9bcc2','8da8b6','c9b494','b79d86'],땅딸보=['eeb596','e09d7c','cf8a6c'],지느러미=['7fbac6','6aa7c1','8fc9b9'],꽃송이=['e9e6ac','d5e3a2','f2dcc4'],눈털보=['8ea4b8','9db3c4'],개구리=['8fb464','7aa65c','a6ba62'])
HUM=['f6d3b3','efc29c','e5b48e','d9a27a','c68a60','a8704a','8a5636','6b4129']; REG={'텁터비사막':(3,8),'매마린마을':(3,8),'그믐달마을':(0,3),'잠긴종마을':(0,3),'겨울잠설원':(0,2)}
FUR=['eef2f4','dfe6ea','d3dce2']
BULK={'neugeut','neokneok','jageul','ttubeok','binggeul','meolttung','yeongcha','kkutkkut','mungeun','bageul','deolkeong'}
def seed(k): return zlib.crc32(k.encode())
def sp(k): return N[k][1]
def tone(k,vil):
    r=np.random.default_rng(seed(k)+7); s=sp(k)
    if s=='사람': a,b=REG.get(vil,(0,8)); return HUM[int(r.integers(a,b))]
    return SK[s][int(r.integers(len(SK[s])))]
def mix(a,f): return ''.join('%02x'%max(0,min(255,int(int(a[i:i+2],16)*f))) for i in (0,2,4))
def bulk(k): s=N[k][1]; return k in BULK or (s in('바위살','눈털보') and N[k][2]>.9) or (s=='땅딸보' and N[k][2]>.7)
def boxes(k,m,sk,hr):
    """[(lo,hi,색,회전축,각,중심)]"""
    r=np.random.default_rng(seed(k)+3); s=N[k][1]; w=m.get('모습','').split(); fem='여' in w or k in('ssaegeun','pongdang'); hat=any(a.startswith('모자') for a in w) or k in('bittul','teobeok','ppodeuk','cheombeong','pongdang'); kid=N[k][2]<.8 and s not in('땅딸보','꽃송이'); old=hr in('8f8c88','e6e2da','e9e4dc'); B=[]
    def b(x0,y0,z0,x1,y1,z1,c,ax=None,an=0,o=None): B.append(((x0,y0,z0),(x1,y1,z1),c,ax,an,o or ((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)))
    def two(x0,y0,z0,x1,y1,z1,c,ax=None,an=0,o=None):
        b(x0,y0,z0,x1,y1,z1,c,ax,an,o); o2=(-o[0],o[1],o[2]) if o else None; b(-x1,y0,z0,-x0,y1,z1,c,ax,-an if ax in('y','z') else an,o2)
    if s=='바위살':
        d,l=mix(sk,.72),mix(sk,1.16); st=mix(['6d6460','5b5350','7a6a5f'][int(r.integers(3))],1.)
        b(-1.5,2.4,3.9,1.5,4.9,6.1,l); b(-4.2,5.3,3.7,4.2,6.4,5.1,d if not old else 'd9d4cc')
        if not fem: b(-3.4,-.9,2.2,3.4,1.3,4.9,mix(sk,.9))
        if not hat:
            if fem: b(-4.5,6.6,-4.5,4.5,8.9,3.2,st); b(-2.6,8.6,-3.6,2.6,11.4,1.2,mix(st,1.12)); two(4.2,0,-2.6,5.6,6.6,.2,st)
            else:
                b(-3.9,7.7,-4.4,3.9,9.5,2.6,st); b(-3.1,9.2,-3.8,.6,11.3,.4,mix(st,1.14)); b(.4,9.1,-2.6,3.2,10.6,1.6,mix(st,.86)); b(-2.4,2.6,-5.6,2.4,8.4,-3.9,mix(st,.92))
            if r.random()<.5: b(1.2,10.2,-2.,2.4,11.6,-.8,'e8743a')
        else: two(3.9,2.6,-1.2,5.2,5.4,1.2,d)
        if old and not fem: b(-3.2,-4.6,2.6,3.2,.6,5.,'d9d4cc'); b(-1.8,-6.6,2.8,1.8,-4.4,4.6,'c9c3ba')
    if s=='잎귀':
        two(3.9,3.1,-1.3,7.4,5.3,-.1,sk,'z',22.5,(4,4,0)); two(6.9,3.9,-1.1,10.2,5.,-.3,mix(sk,1.08),'z',22.5,(4,4,0)); lf=['6fa24a','8fb552','c98a3a','5c8f56'][int(r.integers(4))]
        if not hat: b(-.5,7.9,-.6,.5,10.2,.4,'6e5a34'); b(.2,9.6,-.9,3.6,10.4,1.1,lf,'z',22.5,(0,9.8,0)); b(-3.2,9.2,-1.1,-.1,10.,.9,mix(lf,.85),'z',-22.5,(0,9.6,0))
        if fem and not hat: b(-3.6,-1.4,-5.4,3.6,6.8,-3.9,hr)
        if old and not fem: b(-1.8,-3.4,3.2,1.8,.8,4.7,hr)
    if s=='깃머리':
        f=['3f7fa6','c2513e','d9a13f','4f9a86','7c5aa0'][int(r.integers(5))]; b(-1.1,2.6,3.9,1.1,4.1,6.3,'e0a83c'); b(-.7,2.,3.9,.7,2.7,5.5,'c48a2a')
        if not hat:
            n=2 if kid else 3
            for i in range(n): b(-.6,7.6+i*.5,-3.6-i*1.2+2.4,.6,11.6+i*1.1-(2 if kid else 0),-1.6-i*1.2+2.4,[f,mix(f,1.25),'efe8d8'][i],'x',-22.5,(0,8,-1.5))
        two(4.1,1.6,-2.6,4.9,5.2,-.2,f); two(4.2,-.6,-2.2,5.,2.2,-1.,'efe8d8')
        if old and not fem: b(-1.4,-2.8,3.4,1.4,.6,4.8,'efe8d8')
    if s=='땅딸보':
        b(-1.7,2.,3.8,1.7,4.8,6.5,mix(sk,1.02) if r.random()<.4 else 'e58a72'); two(3.9,2.4,-1.1,5.5,5.2,.9,sk)
        if not fem and N[k][2]>.7: b(-4.3,-3.2,1.6,4.3,2.1,5.1,hr); b(-3.,-6.,1.9,3.,-3.,4.8,mix(hr,.9)); b(-2.4,1.7,4.6,2.4,2.7,5.6,mix(hr,1.12))
        if fem: two(3.7,-4.6,-.2,5.7,5.6,1.8,hr); two(3.8,-5.6,-.1,5.6,-4.5,1.7,'c2566a')
        b(-4.6,6.,-4.6,4.6,7.1,4.8,'5a4030'); two(.5,5.6,4.4,3.5,8.1,5.6,'b98a3e'); two(1.1,6.1,5.4,2.9,7.6,5.8,'9fd0d8')
    if s=='지느러미':
        f=mix(sk,.74); two(4.,2.,-1.6,8.6,6.6,-.9,f,'y',22.5,(4,4,-1)); two(7.6,4.2,-1.5,10.2,7.6,-1.,mix(sk,1.2),'y',22.5,(4,4,-1))
        if not hat: b(-.6,7.4,-4.4,.6,11.,2.8,f); b(-.5,10.2,-5.2,.5,12.6,-.8,mix(sk,1.2)); b(-1.8,1.,-7.6,1.8,7.4,-3.9,sk); b(-1.1,-2.4,-9.4,1.1,3.,-7.,f)
        else: b(-1.6,-1.6,-7.2,1.6,3.4,-3.9,sk)
    if s=='꽃송이':
        c={'solsol':'e88aa6','handeul':'b08ad0','salposi':'f6f1e2'}[k]; 
        for i in range(8):
            a=i*45; x,y=5.3*np.cos(np.radians(a)),4+5.3*np.sin(np.radians(a)); b(x-2.2,y-2.2,-.6-(i%2)*.5,x+2.2,y+2.2,.6-(i%2)*.5,c if i%2 else mix(c,.88),'z',a%90-45 if a%90 else 0)
        b(-3.2,8.2,-3.,3.2,9.2,3.,'7fa850'); b(-.5,9.,-.5,.5,11.8,.5,'6f9444'); b(-1.3,11.2,-1.3,1.3,13.2,1.3,'f0c64a'); two(1.,-1.4,2.,6.,-.2,4.4,'7fa850')
    if s=='눈털보':
        f=FUR[int(r.integers(3))]; b(-4.7,7.2,-4.7,4.7,9.6,4.5,f); two(3.8,.2,-3.4,6.,8.,3.2,f); b(-4.4,-.9,-5.7,4.4,8.,-3.8,mix(f,.95)); b(-3.,9.2,-2.4,2.,11.,2.,mix(f,.97)); b(-1.2,2.8,3.9,1.2,4.4,5.3,'55687a')
        if not kid: b(-3.8,-4.8,2.2,3.8,1.6,5.,f); b(-2.2,-6.8,2.5,2.2,-4.6,4.6,mix(f,.93))
        h=2.2 if kid else 4.6; two(3.6,7.4,-1.,6.8,9.2,.8,'b7a184'); two(5.6,8.8,-.9,7.2,8.8+h,.7,'8f7a60')
    if s=='개구리':
        two(1.1,7.2,-.6,4.5,10.6,3.,sk); two(1.6,8.,2.8,4.,10.1,3.4,'f4f1d8'); two(2.3,8.4,3.2,3.4,9.8,3.7,'2b2620'); b(-4.7,-.5,-1.,4.7,2.1,4.8,mix(sk,1.14))
        if fem and not hat: b(-2.4,8.,-4.,2.4,10.4,-1.,hr)
    if s=='사람':
        nz=r.random()
        if nz<.45 and not kid: b(-1.,2.2,3.9,1.,4.3 if nz>.2 else 5.,5.2 if nz>.2 else 5.8,mix(sk,.96 if sk>'b' else 1.05))
        if '묶음' in w and not hat and r.random()<.75: b(-2.,6.6,-6.6,2.,10.4,-2.9,hr); b(-1.4,6.2,-5.4,1.4,7.,-3.8,'c2566a')
        if '땋음' in w and r.random()<.8: b(-1.2,-5.4,-5.6,1.2,2.6,-3.9,hr); b(-1.3,-6.6,-5.6,1.3,-5.3,-3.9,'c2566a')
        if '수염' in w and (old or r.random()<.4): L=6 if old else 2.6; b(-3.5,-L*.55,3.,3.5,2.,5.,hr); b(-2.2,-L,3.2,2.2,-L*.5,4.7,mix(hr,.93))
        if not fem and not hat and '대머리' not in w and r.random()<.45: b(-4.,7.6,-3.4,3.2,10.,4.6,hr); b(-1.6,9.4,-2.4,3.6,11.2,2.8,mix(hr,1.1))
        if not fem and hat and r.random()<.3 and '밀짚' in ' '.join(w): b(-7,7.2,-7,7,8.2,7,'d2ae58')
    return B
def skinfix(s,k,sk,hr):
    """기본 스킨 위에 종족 얼굴·살결을 덧그림"""
    r=np.random.default_rng(seed(k)+5); p=sp(k)
    if p=='바위살':
        for part,sd in (('head','front'),('head','right'),('head','left'),('ra','front'),('la','front'),('ra','right'),('la','left')):
            for _ in range(4): x,y=int(r.integers(8)),int(r.integers(1,8 if part=='head' else 12)); (y not in(3,4) or part!='head') and s.px(part,sd,x,y,mix(sk,.7))
        [s.px(a,'front',int(r.integers(1,3)),int(r.integers(8,11)),'e8743a') for a in('ra','la')]; s.px('head','front',2,4,'f2b23c'); s.px('head','front',5,4,'f2b23c')
    if p=='지느러미': [s.px('head','front',x,y,mix(sk,1.25)) for x,y in((0,5),(7,5),(1,6),(6,6))]; s.px('head','front',2,4,'1f3d4a'); s.px('head','front',5,4,'1f3d4a')
    if p=='개구리':
        s.fill('head',sk,0,8,sides=('front','right','left','back')); s.cap('head',sk); s.fill('head',mix(sk,1.2),5,8,sides=('front',)); s.fill('head','5d4038',5,6,sides=('front',),x0=1,x1=7); s.px('head','front',3,3,mix(sk,.75)); s.px('head','front',4,3,mix(sk,.75)); [s.px('head','back',int(r.integers(8)),int(r.integers(8)),mix(sk,.78)) for _ in range(7)]
    if p=='눈털보':
        f=FUR[0]; [(s.fill(a,f,6,11,1,fold=True)) for a in('ra','la')]; s.fill('body',f,0,3,1); [s.fill(l,f,8,11,1,fold=True) for l in('rl','ll')]; s.px('head','front',2,4,'26323d'); s.px('head','front',5,4,'26323d')
    if p=='깃머리': [s.px('head','front',x,y,mix(sk,1.22)) for x,y in((0,5),(7,5),(0,6),(7,6))]
    if p=='꽃송이': s.px('head','front',1,5,'f09a8a'); s.px('head','front',6,5,'f09a8a')
def flat(A):
    """겉층을 안쪽 층에 눌러 붙인 64x32 갑옷 텍스처(몸통·팔)"""
    I=np.zeros((32,64,4)); 
    for (u,v,w,h),(ou,ov) in (((16,16,24,16),(16,32)),((40,16,16,16),(40,32))):
        a=A[v:v+h,u:u+w].copy(); o=A[ov:ov+h,ou:ou+w]; k=o[...,3]>60; a[k]=o[k]; I[v:v+h,u:u+w]=a
    return I
def armor(k,slim): 
    A=np.array(Image.open(f'스킨/{k}.png').convert('RGBA'),float)
    if slim:   # 팔 3칸 → 갑옷 팔 4칸: 앞뒤 면을 한 칸 늘림
        B=A.copy()
        for v in (16,32):
            r=A[v:v+16,40:56]; n=np.zeros((16,16,4)); n[4:,0:4]=r[4:,0:4]; n[4:,4:8]=r[4:,[4,5,5,6]]; n[4:,8:12]=r[4:,7:11]; n[4:,12:16]=r[4:,[11,12,12,13]]; n[:4,4:8]=r[:4,[4,5,5,6]]; n[:4,8:12]=r[:4,[7,8,8,9]]; B[v:v+16,40:56]=n
        A=B
    I=flat(A)
    if sp(k)=='바위살':   # 어깨·등에 돌판
        r=np.random.default_rng(seed(k)+3); r.integers(3); r=np.random.default_rng(seed(k)+9); c=['6d6460','5b5350','7a6a5f'][int(r.integers(3))]
        def pt(x,y,w,h,f=1.): q=np.array([int(mix(c,f)[i:i+2],16) for i in(0,2,4)],float); I[y:y+h,x:x+w,:3]=q*r.choice([.9,.97,1.,1.06],(h,w,1)); I[y:y+h,x:x+w,3]=255
        pt(44,16,4,4,1.1); pt(40,20,16,2,1.); pt(41,22,2,1,.85); pt(46,22,1,1,.85); pt(49,22,2,1,.85); pt(53,22,2,1,.85)     # 팔 위 = 어깨
        pt(33,20,6,3,1.08); pt(32,23,3,3,.92); pt(36,23,4,3,1.); pt(34,26,4,3,1.1); pt(35,29,2,1,.85)                                # 등
    return I
def wing(k):
    """깃머리 날개: 겉날개 텍스처(64x32, 날개 상자 10x20x2 가 (22,0)) + 그림용 한 장"""
    r=np.random.default_rng(seed(k)+3); f=['3f7fa6','c2513e','d9a13f','4f9a86','7c5aa0'][int(r.integers(5))]; q=np.zeros((20,10,4))
    for y in range(20):
        for x in range(10):
            if y>19-(x%3==1)-abs(x-4)*.9 and y>13: continue
            c='efe8d8' if y<5 else mix(f,1.15) if y<11 else mix(f,.8); c=mix(c,.88) if (y%3==2) or (x%3==2 and y>=5) else c; q[y,x]=[int(c[i:i+2],16) for i in(0,2,4)]+[255]
    I=np.zeros((32,64,4)); I[2:22,24:34]=q; I[2:22,36:46]=q[:,::-1]; I[0:2,24:44]=[239,232,216,255]; I[2:18,22:24]=[200,190,170,255]; I[2:18,34:36]=[200,190,170,255]
    return q,I
def cells(k,B): return sorted({b[2] for b in B})
def texture(k,B):
    r=np.random.default_rng(seed(k)); C=cells(k,B); I=np.zeros((32,32,4),np.uint8); assert len(C)<=16,len(C)
    for i,c in enumerate(C):
        y,x=divmod(i,4); q=np.array([int(c[j:j+2],16) for j in(0,2,4)],float); I[y*8:y*8+8,x*8:x*8+8,:3]=np.clip(q*r.choice([.92,.97,1,1.04],(8,8,1)),0,255); I[y*8:y*8+8,x*8:x*8+8,3]=255
    return I
def model(k,B):
    C=cells(k,B); E=[]
    for lo,hi,c,ax,an,o in B:
        i=C.index(c); v,u=divmod(i,4); f=lambda p:(8-p[0],8+p[1]-4,8-p[2]); a,b=f(lo),f(hi); fr=[round(min(p,q),3) for p,q in zip(a,b)]; to=[round(max(p,q),3) for p,q in zip(a,b)]; d=[t-g for g,t in zip(fr,to)]
        fc={}
        for n,(w,h) in dict(north=(d[0],d[1]),south=(d[0],d[1]),east=(d[2],d[1]),west=(d[2],d[1]),up=(d[0],d[2]),down=(d[0],d[2])).items(): fc[n]={'uv':[u*4,v*4,round(u*4+min(4,max(.5,w/2)),3),round(v*4+min(4,max(.5,h/2)),3)],'texture':'#0'}
        e={'from':fr,'to':to,'faces':fc}
        if ax and an: e['rotation']={'origin':[round(t,3) for t in f(o)],'axis':ax,'angle':an if ax=='y' else -an}
        E.append(e)
        assert all(-16<=t<=32 for t in fr+to),(k,fr,to)
    return {'textures':{'0':f'bt_npc:item/npc/{k}','particle':f'bt_npc:item/npc/{k}'},'elements':E,'display':{'head':{'rotation':[0,0,0],'translation':[0,0,0],'scale':[1.6,1.6,1.6]}}}
def top(k,B): return max([hi[1] for _,hi,*_ in B]+[8.])-8
