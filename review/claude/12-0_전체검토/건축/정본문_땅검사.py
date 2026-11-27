import sys, json, struct, numpy as np
sys.path.insert(0, 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source')
import b31_io as B
S='C:/Users/처리/AppData/Local/Temp/claude/38cc650df89c5242/a7603fd1-8044-47b4-aaf4-68e87003ad76/scratchpad'
RD=S+'/정본분석사본/dimensions/minecraft/overworld/region/'
d=json.load(open(S+'/agent1/command_storage.json',encoding='utf-8'))
recs=[(o['label'],o['box']) for o in d['data']['contents']['s']['log']]
seen=set(); R=[]
for l,b in recs:
    k=(b['x1'],b['z1'])
    if k in seen: continue
    seen.add(k); R.append((l,b))
R.append(('박공집(오두막, 스크립트)',{'x1':3205,'x2':3230,'z1':2995,'z2':3015,'y1':165,'y2':195}))
cache={}
def col(cx,cz):
    rx,rz=cx>>5,cz>>5
    if (rx,rz) not in cache: cache[(rx,rz)]=open(RD+f'r.{rx}.{rz}.mca','rb').read()
    raw=cache[(rx,rz)]; p=B.payload(raw,(cz&31)*32+(cx&31))
    _,root=B.parse(p); return B.chunk_volume(root)
def box(x1,x2,y1,y2,z1,z2):
    V=np.zeros((y2-y1+1,z2-z1+1,x2-x1+1),np.int32)
    for cz in range(z1>>4,(z2>>4)+1):
        for cx in range(x1>>4,(x2>>4)+1):
            v=col(cx,cz)
            ax0,ax1=max(x1,cx*16),min(x2,cx*16+15); az0,az1=max(z1,cz*16),min(z2,cz*16+15)
            V[:,az0-z1:az1-z1+1,ax0-x1:ax1-x1+1]=v[y1+64:y2+65,az0-cz*16:az1-cz*16+1,ax0-cx*16:ax1-cx*16+1]
    return V
SOFT=('air','cave_air','short_grass','tall_grass','fern','large_fern','snow','dandelion','poppy','torch','wall_torch','lantern','light','carpet','rail','button','pressure_plate','vine','sign','banner','flower','tulip','bush','dead_bush','water')
def soft(i): n=B.REG.names[i]; return any(s in n for s in SOFT) or n.endswith('_door') or 'trapdoor' in n or 'carpet' in n
NAT=('grass_block','dirt','coarse_dirt','stone','andesite','gravel','sand','podzol','snow_block','rooted_dirt','mud','deepslate','tuff','calcite','diorite','granite')
out=[]
for lab,b in R:
    x1,x2,y1,y2,z1,z2=b['x1']-3,b['x2']+3,b['y1']-3,b['y2']+2,b['z1']-3,b['z2']+3
    V=box(x1,x2,y1,y2,z1,z2)
    doors=0; bad=[]
    for i in np.unique(V):
        n=B.REG.names[i]; pr=B.REG.props[i]
        if not n.endswith('_door') or 'trap' in n or pr.get('half')!='lower': continue
        for y,z,x in zip(*np.nonzero(V==i)):
            doors+=1; f=pr.get('facing'); ax=(1,0) if f in('north','south') else (0,1)  # (dz,dx)
            below=V[y-1,z,x]; wx,wy,wz=x+x1,y+y1,z+z1
            prob=[]
            if soft(below) : prob.append('문 밑이 빔(뜬 문)')
            for s in (1,-1):
                zz,xx=z+s*ax[0],x+s*ax[1]
                if not(0<=zz<V.shape[1] and 0<=xx<V.shape[2]): continue
                a,h=V[y,zz,xx],V[y+1,zz,xx]
                if not(soft(a) and soft(h)):
                    nm=B.REG.names[a] if not soft(a) else B.REG.names[h]
                    prob.append(f'{"앞" if s==1 else "뒤"} 막힘({nm}{" 땅" if nm in NAT else ""})')
                elif soft(V[y-1,zz,xx]) and soft(V[y-2,zz,xx]) and not B.REG.names[V[y-1,zz,xx]]=='water':
                    prob.append(f'{"앞" if s==1 else "뒤"} 2칸 이상 낭떠러지')
            if prob: bad.append(((wx,wy,wz),prob))
    out.append((lab,b,doors,bad))
    print(lab,'문',doors,'문제',len(bad),[(p,q) for p,q in bad ])
json.dump([(l,b,dn,[(list(map(int,p)),q) for p,q in bad]) for l,b,dn,bad in out],open(S+'/doorchk.json','w',encoding='utf-8'),ensure_ascii=False)
