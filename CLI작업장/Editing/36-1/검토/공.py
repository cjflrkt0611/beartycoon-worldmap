exec(open('틀.py',encoding='utf8').read())
OLD=Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261230_1839\dimensions\minecraft\overworld\region')
SITE={'광1':((3241,90,3242),'north',(3218,3258,89,105,3229,3253)),'광3':((1136,-8,2525),'north',(1118,1155,-9,15,2508,2536)),'광4':((4974,-5,2863),'south',(4961,4989,-6,17,2852,2878)),'광5':((1112,43,1228),'west',(1056,1123,41,72,1211,1249)),'광6':((5039,45,1999),'west',(5026,5050,38,70,1983,2015)),'광7':((4056,-14,505),'west',(4042,4067,-16,11,479,524)),'광8':((3309,-7,5210),'east',(3298,3336,-15,14,5188,5230)),'광9':((1866,-5,4467),'east',(1851,1897,-12,22,4440,4492)),'광10':((2861,-3,1372),'north',(2838,2883,-5,30,1356,1383))}
def 싣기(n,m=45,up=45,dn=25):
    P,f,b=SITE[n]; O=(b[0]-m,max(-64,b[2]-dn),b[4]-m); a=(b[0]-m,b[1]+m+1,b[4]-m,b[5]+m+1,O[1],b[3]+up)
    V=rdw(*a); A=CC.C.load_box(OLD,*a)[:V.shape[0],:V.shape[1],:V.shape[2]]
    s=VEC[f]; l=L_(V,O,P[0]+2*s[0],P[1],P[2]+2*s[1],f); return P,f,b,O,V,A,l
def props(k): return dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {}
SMALL=('rail','torch','wall_torch','soul_torch','iron_chain','vine','glow_lichen','hanging_roots','cave_vines','cave_vines_plant','spore_blossom','lily_pad','leaf_litter','tripwire','redstone_wire','candle','string','sea_pickle','pointed_dripstone')
def 높이표():
    """상태마다 (부딪히는 높이, 물, 용암, 오름)"""
    n=len(io.REG.keys); t=np.zeros(n+1); w=np.zeros(n+1,bool); la=np.zeros(n+1,bool); cl=np.zeros(n+1,bool); T=TT['air']; Pn=TT['plant']; Fl=TT['fluid']
    for i,k in enumerate(io.REG.keys):
        nm=io.REG.names[i]; p=props(k); w[i]=nm in('water','kelp','seagrass','tall_seagrass','kelp_plant','bubble_column') or p.get('waterlogged')=='true'; la[i]=nm=='lava'; cl[i]=nm in('ladder','vine','cave_vines','cave_vines_plant','scaffolding','weeping_vines','twisting_vines')
        if T[i] or Pn[i] or Fl[i] or nm in SMALL or nm.endswith(('_button','_sign','_banner','_pressure_plate')): continue
        if nm.endswith('_slab'): t[i]={'bottom':.5,'top':1,'double':1}[p.get('type','bottom')]
        elif nm.endswith('_carpet'): t[i]=.0625
        elif nm=='snow': t[i]=(int(p.get('layers',1))-1)/8
        elif nm.endswith(('_fence','_wall')) : t[i]=1.5
        elif nm.endswith('_fence_gate'): t[i]=0 if p.get('open')=='true' else 1.5
        elif nm.endswith('_door'): t[i]=0
        elif nm.endswith('_trapdoor'): t[i]=0 if p.get('open')=='true' else (.19 if p.get('half')=='bottom' else 1)
        elif nm in('lantern','soul_lantern'): t[i]=.56
        elif nm in('campfire','soul_campfire'): t[i]=.44
        elif nm=='mud': t[i]=.875
        elif nm=='powder_snow': t[i]=0
        else: t[i]=1
    return t,w,la,cl
def 자리(V):
    t,w,la,cl=높이표(); h=t[V]; H,Z,X=V.shape
    return h,w[V],la[V],cl[V]
def 그물(V,O):
    """설 자리: dict[(z,x)] -> [발높이...]. 물은 칸마다"""
    h,w,la,cl=자리(V); H,Z,X=V.shape
    empty=h<=.0; L={}
    # 칸 y 의 발높이 y+h (h>0) 또는 물/오름 칸
    def clear(z,x,a,b):
        # a..b 높이 사이에 부딪히는 것 없음
        y=int(np.floor(a+1e-6)); 
        while y<b-1e-6:
            if y>=H: return True
            q=h[y,z,x]
            if q>0 and y+q>a+1e-6: 
                return False
            y+=1
        # 아래 칸 담장(1.5)
        y0=int(np.floor(a+1e-6))-1
        return not(y0>=0 and h[y0,z,x]>1 and y0+h[y0,z,x]>a+1e-6)
    return h,w,la,cl,clear
def 걸음판(V,O,starts,fall=99,lim=None):
    """세계 좌표 발칸에서 닿는 (z,x,발높이) 전부와 앞으로 가는 모서리. fall=내려가는 최대 칸"""
    from collections import deque
    h,w,la,cl,clear=그물(V,O); H,Z,X=V.shape; mem={}
    def stands(z,x):
        k=(z,x)
        if k in mem: return mem[k]
        r=[]; c=h[:,z,x]; ww=w[:,z,x]; cc=cl[:,z,x]
        for y in range(1,H-3):
            if c[y]>0 and clear(z,x,y+c[y],y+c[y]+1.8): r.append((y+c[y],0))
            elif c[y]==0 and (ww[y] or cc[y]) and clear(z,x,y,y+.6 if ww[y] else y+1.8): r.append((float(y)+(.0 if not(c[y-1]>=1) else .0),1 if ww[y] else 2))
        mem[k]=r; return r
    def nb(z,x,f,kd):
        R=[]
        if kd:
            for f2,k2 in stands(z,x):
                if f2!=f and abs(f2-f)<=1.01: R.append((z,x,f2,k2))
        for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
            z2,x2=z+dz,x+dx
            if not(0<=z2<Z and 0<=x2<X): continue
            up=1.0 if kd==1 else 1.25
            S=stands(z2,x2)
            for f2,k2 in S:
                if f2-f>up+1e-6: continue
                if f2>=f:
                    if clear(z,x,f,f2+1.8 if not k2 else f2+.6): R.append((z2,x2,f2,k2))
                elif f-f2<=fall or k2==1:
                    if clear(z2,x2,f2,f+(1.8 if not k2 else .6)): 
                        # 사이에 다른 설 자리 없으면
                        if not any(f2<g<=f and gk==0 for g,gk in S): R.append((z2,x2,f2,k2))
        return R
    D={}; q=deque(); E={}
    for s in starts:
        z,x=s[2]-O[2],s[0]-O[0]; y=s[1]-O[1]; S=[a for a in stands(z,x) if abs(a[0]-y)<=1.1]
        if not S: print('출발칸 못 섬',s); continue
        a=min(S,key=lambda a:abs(a[0]-y)); k=(z,x)+a; D[k]=0; q.append(k)
    while q:
        k=q.popleft(); E[k]=nb(*k)
        for m in E[k]:
            if m not in D: D[m]=D[k]+1; q.append(m)
    return D,E
def 역(E,goals):
    from collections import deque,defaultdict
    R=defaultdict(list)
    for a,L in E.items():
        for b in L: R[b].append(a)
    S=set(goals); q=deque(goals)
    while q:
        a=q.popleft()
        for b in R[a]:
            if b not in S: S.add(b); q.append(b)
    return S
