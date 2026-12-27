from 공 import *
import json,zipfile,glob,os
AO=np.load(H/'_옛.npy'); H_,K=feet(V); mask=np.load(H/'_닿음.npy'); nn=[str(a) for a in NM]
raws={k:(Path(L.AR)/f'r.9.{k}.mca').read_bytes() for k in(6,7)}
D=V!=AO; bad=[]
for cx in range(4968-112>>4,(4968+112>>4)+1):
    for cz in range(3493-112>>4,(3493+112>>4)+1):
        r=io.parse(io.payload(raws[cz>>5],(cx&31)+(cz&31)*32))[1]; on=r['isLightOn'][1][0] if 'isLightOn' in r else 0
        x0,z0=cx*16-4968+170,cz*16-3493+170; s=np.s_[:,z0:z0+16,x0:x0+16]; dd=int(D[s].sum()); li=int(np.isin(N[s],['lantern','campfire','ochre_froglight','soul_lantern','candle']).sum())
        if on and (dd or li): bad.append((cx,cz,dd,li))
        if on==0 and not dd: pass
        for g in (r['block_entities'][1][1] if 'block_entities' in r else []):
            if 'chest' in str(g['id'][1]): print('상자',io.gint(g,'x'),io.gint(g,'y'),io.gint(g,'z'),{k:(v[1] if k in('LootTable','Lock','CustomName') else str(v)[:200]) for k,v in g.items()})
print('빛 다시 계산 안 될 청크(바뀐 칸/등 있음)',bad)
z=zipfile.ZipFile(glob.glob(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))[0]); print(json.loads(z.read('version.json'))['pack_version'])
# 낮은 등
o=[]
for p in np.argwhere(np.isin(N,['lantern','soul_lantern'])):
    x,y,zz=rel(p)
    if max(abs(x),abs(zz))>97: continue
    f=1
    while K[p[0]-f,p[1],p[2]]==0: f+=1
    o.append((f-1,(x,y,zz),str(N[p[0]-f,p[1],p[2]]),PR[V[tuple(p)]]['hanging']))
print('매단 등 밑 빈칸 분포',sorted(Counter(a[0] for a in o if a[3]=='true').items())); print('밑 3칸 미만',[a for a in o if a[3]=='true' and a[0]<3]); print('바닥 등',[a[1] for a in o if a[3]=='false'])
# 떨어지는 가장자리
e=Counter(); ex=[]
for y,zz,x in np.argwhere(mask):
    if y<60 or max(abs(x-170),abs(zz-170))>86: continue
    for a,b in((0,1),(0,-1),(1,0),(-1,0)):
        q=(zz+a,x+b)
        if K[y+1,q[0],q[1]]==0 and K[y+2,q[0],q[1]]==0:
            f=0
            while K[y-f,q[0],q[1]]==0: f+=1
            if f>=3: ex.append((rel((y+1,zz,x)),f))
print('떨어지는 가장자리(3칸↑)',len(ex),ex[:40])
# 좌우 대칭: 모양(찬/빈)
t=np.array([0 if a in('air','cave_air') else 1 for a in nn],np.int8); S=t[V]; sl=np.s_[64:165,80:261,80:261]; a=S[sl]; b=a[:,:,::-1]; df=(a!=b); df[:,:,:90]=0; l,k=ndi.label(df,np.ones((3,3,3))); ob=ndi.find_objects(l); c=np.bincount(l.ravel()); print('좌우 다른 칸(동쪽 기준)',int(df.sum()),'덩어리',k)
for i in np.argsort(-c[1:])[:40]+1:
    q=ob[i-1]; g=l[q]==i; E_=N[sl][q][g]; Wv=N[sl][:,:,::-1][q][g]; print('  ',c[i],'x',q[2].start-90,q[2].stop-91,'y',q[0].start,q[0].stop-1,'z',q[1].start-90,q[1].stop-91,'동',Counter(E_.tolist()).most_common(3),'서',Counter(Wv.tolist()).most_common(3))
# 바닥 색줄 이어짐
def ln(f,ks): 
    r=''.join({'terracotta':'='}.get(str(N[I(*f(k))]).split('_')[-1],'.' if str(N[I(*f(k))]).endswith('sandstone') else '?') for k in ks); return r
for o_ in(-2,2): print('서줄',ln(lambda k:(-k,3,o_),range(8,60)),'동줄',ln(lambda k:(k,3,o_),range(8,60)),'북줄',ln(lambda k:(o_,3,-k),range(8,60)),'남',ln(lambda k:(o_,3,k),range(8,60)))
print('발코니길 서',ln(lambda k:(-k,23,16),range(20,64)),'동',ln(lambda k:(k,23,16),range(20,64)),'북',ln(lambda k:(24,23,-k),range(20,64)))
# 밑이 빈 찬 칸(기둥 끊김 후보)
so=np.array([a in('cut_sandstone','chiseled_sandstone','smooth_sandstone','sandstone') or a.endswith('terracotta') for a in nn])[V]; air=np.isin(N,['air']); h=np.zeros_like(so); h[1:]=so[1:]&air[:-1]
side=sum(np.roll(air,s,ax).astype(int) for s in(1,-1) for ax in(1,2)); q=np.argwhere(h&(side>=2)); q=[p for p in q if 64<=p[0]<165 and max(abs(p[1]-170),abs(p[2]-170))<=88]; print('밑·옆이 빈 돌',len(q),[(rel(p),str(N[tuple(p)]),int(side[tuple(p)])) for p in q][:60])
