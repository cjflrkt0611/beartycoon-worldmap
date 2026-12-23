"""두 방(메모리 = 설치된 structure 파일과 대조)의 대칭·구멍·통행·밝기"""
import sys,json,gzip,struct,pathlib,os,collections; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent)); import 사당방 as B; from collections import deque; import numpy as np
W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_shrine\data\bt_shrine\structure'))
def rd(b):
    p=0
    def g(t):
        nonlocal p
        f={1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}
        if t in f: n=struct.calcsize(f[t]); v=struct.unpack_from('>'+f[t],b,p)[0]; p+=n; return v
        if t==8: n=struct.unpack_from('>H',b,p)[0]; v=b[p+2:p+2+n].decode(); p+=2+n; return v
        if t==9: e,n=struct.unpack_from('>bi',b,p); p+=5; return [g(e) for _ in range(n)]
        if t==10:
            o={}
            while 1:
                e=b[p]; p+=1
                if e==0: return o
                k=g(8); o[k]=g(e)
    p=1; g(8); return g(10)
def room(s,m):
    t=rd(gzip.decompress((W/f's{s}.nbt').read_bytes())); V=np.full(m.V.shape,'',object); sx,sy,sz=t['size']; print('구조물 크기',t['size'],m.V.shape)
    pal=[q['Name'].split(':')[1]+('' if 'Properties' not in q else '|'+','.join(f'{a}={b}' for a,b in sorted(q['Properties'].items()))) for q in t['palette']]
    for b in t['blocks']: x,y,z=b['pos']; V[y,z,x]=pal[b['state']]
    return V
if __name__=='__main__':
  for s,m in((1,B.방1()),(2,B.방2())):
    V=room(s,m); nm=np.vectorize(lambda q:q.split('|')[0])(V); Y0,Z0,X0=m.Y0,m.Z,m.X
    w=lambda q:(int(q[2])-X0,int(q[0])-Y0,int(q[1])-Z0)
    print('== 방',s); a=nm; mm=a!=a[:,:,::-1]; q=[w(e) for e in np.argwhere(mm) if e[2]<X0]; q=[(*e,str(nm[e[1]+Y0,e[2]+Z0,e[0]+X0]),str(nm[e[1]+Y0,e[2]+Z0,-1-e[0]+X0])) for e in q]
    print(' 좌우 다른 칸(light 뺌)',len([e for e in q if 'light' not in e[3:]]),collections.Counter((e[3],e[4]) for e in q).most_common(20)); print('  z 분포',sorted(collections.Counter(e[2] for e in q if 'light' not in (e[3],e[4])).items()))
    PASS={'air','light','','water'}; free=np.isin(nm,list(PASS)); 
    # 새는 구멍: 도착에서 6방 퍼져 구조물 밖(빈 '')에 닿는가
    st=(Y0,Z0,X0); see=np.zeros(V.shape,bool); Q=deque([st]); see[st]=1; leak=[]
    while Q:
        c=Q.popleft()
        for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            n=tuple(a+b for a,b in zip(c,d))
            if min(n)<0 or any(a>=b for a,b in zip(n,V.shape)): leak.append(w(n)); continue
            if see[n] or not free[n]: continue
            if V[n]=='': leak.append(w(n)); continue
            see[n]=1; Q.append(n)
    print(' 도착에서 날아 닿는 z 최대',max(w(e)[2] for e in np.argwhere(see)),'밖으로 샘',leak[:5])
    # 특수 바닥 블록
    for b in('pearlescent_froglight','red_concrete','yellow_concrete','light_blue_concrete','cyan_concrete','orange_concrete','white_concrete'): 
        e=[w(q) for q in np.argwhere(nm==b)]; print('  ',b,len(e),e[:12])
    # 밝기(블록빛)
    LV=dict(sea_lantern=15,shroomlight=15,pearlescent_froglight=15,campfire=15,soul_campfire=10); L=np.zeros(V.shape,int)
    for q in np.argwhere(V!=''):
        q=tuple(q); n=nm[q]
        if n=='light': L[q]=int([e for e in V[q].split('|')[1].split(',') if e.startswith('level')][0][6:])
        elif n in LV: L[q]=LV[n]
    clear=np.array([n in PASS or 'glass' in n or n in('barrier','campfire','soul_campfire','white_candle') or 'slab' in n or 'stairs' in n or 'wall' in n for n in nm.ravel()]).reshape(nm.shape)
    for lv in range(15,0,-1):
        k=L==lv
        for ax in range(3):
            for sg in(1,-1): n=np.roll(k,sg,ax)&clear&(L<lv-1); L[n]=lv-1
    solid=~free&(V!=''); stand=solid[:-2]&free[1:-1]&free[2:]; q=np.argwhere(stand); r=[(int(L[a+1,b,c]),w((a+1,b,c))) for a,b,c in q if see[a+1,b,c] or True]; r=[e for e in r if e[1][1]>=0 and e[1][1]<9]
    print(' 설 자리 밝기 분포',sorted(collections.Counter(e[0] for e in r).items())); print('  어두운(3↓)',[e for e in r if e[0]<=3][:15])
    np.savez_compressed(H/f'방{s}.npz',nm=nm.astype('U32'),L=L)
    # 바닥 지도
    if s==2:
        J=[json.load(open(H.parent/f'촛불판_{n}.json',encoding='utf8')) for n in('1_1','2_2','3_2')]
        F=B.F if hasattr(B,'F') else None
        for b,(a0,z0) in zip(J,B.STG):
            Wd,Hh=b['W'],b['H']; bad=set(map(tuple,b['막힘'])); src={tuple(t['샘']):k for k,t in enumerate(b['나무'])}; tg={tuple(c):k for k,t in enumerate(b['나무']) for c in t['목표']}; err=[]
            for cx in range(Wd):
                for cy in range(Hh):
                    x=Wd//2-1-cx; z=z0+cy; f=nm[Y0-1,z+Z0,x+X0]; u=nm[Y0,z+Z0,x+X0]; c=(cx,cy)
                    kind='막힘' if f=='water' or u=='chiseled_tuff' else '샘0' if u=='campfire' else '샘1' if u=='soul_campfire' else '목표%d'%(f=='light_blue_concrete') if u=='white_candle' else '빈' if u in('air','light') else u
                    exp='막힘' if c in bad else f'샘{src[c]}' if c in src else f'목표{tg[c]}' if c in tg else '빈'
                    if kind!=exp: err.append((c,kind,exp))
            print(' 판',Wd,Hh,'바닥과 판 파일 다른 칸',err)
