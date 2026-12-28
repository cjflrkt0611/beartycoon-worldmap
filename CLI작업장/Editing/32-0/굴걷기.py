"""두 폭포 동굴 전체를 정본과 새 목록에서 걸어 봄: 입구 밖 → 굴 안 자리들 → 출구"""
from 도구 import *; t0=time.time(); w=sys.argv[1]
x0,x1,z0,z1=dict(a=(4262,4545,1850,2066),b=(5256,5606,2074,2306))[w]; y0,y1=-24,165; A=rdw(x0,x1,z0,z1,y0,y1); V=A.copy(); d=np.load('합_바람벽.npz'); c=d['c']; k=ids(d['keys']); m=((c>=[x0,y0,z0])&(c<[x1,y1,z1])).all(1); c=c[m]; V[c[:,1]-y0,c[:,2]-z0,c[:,0]-x0]=k[d['a'][m]]
M=json.load(open(f"../04-1E_동굴{dict(a=1,b=2)[w]}_meta.json",encoding='utf8')); W=np.array([q[:3] for q in M['walk']])-[0,80,0]; lab=[q[3] if len(q)>3 else '' for q in M['walk']]
mo=dict(a=(4314,-7,1977),b=(5347,-1,2253))[w]; ex=dict(a=(4336,74,1958),b=(5438,34,2260))[w]
def dry(V):
    V=V.copy(); V[np.isin(names(V),["cave_air"])]=AIR; w=TT['fluid'][V]; st=io.REG.get('stone'); run=np.zeros(w.shape[1:],int); H=len(w)
    top=w.copy(); top[:-1]&=~w[1:]; dep=np.zeros(w.shape,np.int16)
    for y in range(H): run=np.where(w[y],run+1,0); dep[y]=run
    deep=np.zeros(w.shape,bool); cur=np.zeros(w.shape[1:],bool)
    for y in range(H-1,-1,-1): cur=np.where(top[y],(dep[y]>2)&(dep[y]<9),cur&w[y]); deep[y]=cur
    V[w]=AIR; V[deep&~top]=st; return V
def go(V,t):
    V=dry(V)
    a=TT['air'][V]|TT['plant'][V]; best=None; f=TT['fluid'][V]; en=[tuple(p) for p,l in zip(W,lab) if l in('진입 굴','입구 굴')]; en=sorted(en,key=lambda p:np.hypot(p[0]-mo[0],p[2]-mo[2]))
    for p in en[len(en)//3::max(1,len(en)//12)][:9]:
        x,y,z=p[0]-x0,p[1]-y0,p[2]-z0
        for yy in(y,y+1,y-1,y+2):
            if a[yy,z,x] and a[yy+1,z,x] and not a[yy-1,z,x] and not f[yy-1,z,x]:
                D,_=walk(V,(yy,z,x)); n=int((D>=0).sum())
                if best is None or n>best[0]: best=(n,D,(yy,z,x))
                break
        if best and best[0]>2000: break
    n,D,s=best; hit=collections.defaultdict(lambda:[0,0])
    for (x,y,z),l in zip(W,lab):
        yy=y-y0
        if not 2<yy<V.shape[0]-3: continue
        hit[l][1]+=1; hit[l][0]+=(D[yy-1:yy+3,z-z0,x-x0]>=0).any()
    q=D[ex[1]-y0-3:ex[1]-y0+5,ex[2]-z0-3:ex[2]-z0+4,ex[0]-x0-3:ex[0]-x0+4]; print(t,'시작',tuple(int(v) for v in (s[2]+x0,s[0]+y0,s[1]+z0)),'닿은 칸',int((D>=0).sum()),'가장자리까지',bool((D[:,:,0]>=0).any() or (D[:,-1]>=0).any()),'출구 턱',int(q[q>=0].min()) if (q>=0).any() else -1,dict((k,tuple(v)) for k,v in list(hit.items())[:12])); return D
a=go(A,'지금'); b=go(V,'새것'); print('인공·물 바뀐 칸',int(((TT['art'][A]|TT['art'][V])&(A!=V)).sum()),int((TT['fluid'][A]!=TT['fluid'][V]).sum())); l=(a>=0)&(b<0)&(A==V); print('전에 걷던 데 못 가는 칸',int(l.sum())); 
lb,n=ND.label(ND.binary_dilation(l,iterations=1)); sz=ND.sum(l,lb,range(1,n+1))
for j in np.argsort(-sz)[:7]:
    q=np.argwhere(l&(lb==j+1)); print('  덩이',int(sz[j]),'x',int(q[:,2].min()+x0),int(q[:,2].max()+x0),'z',int(q[:,1].min()+z0),int(q[:,1].max()+z0),'y',int(q[:,0].min()+y0),int(q[:,0].max()+y0),collections.Counter(names(A)[q[:,0]-1,q[:,1],q[:,2]].tolist()).most_common(3))
ha=np.where(TT['air'][A],0,1); hv=hmap(V,(x0,y0,z0)); h0=hmap(A,(x0,y0,z0)); sh=np.clip(128+(np.roll(hv,1,0)-hv)*20+(np.roll(hv,1,1)-hv)*20,40,230).astype(np.uint8); im=np.stack([sh]*3,-1); 
ta=(a[131-y0:]>=0).any(0); tb=(b[131-y0:]>=0).any(0); im[ta&tb]=im[ta&tb]//2+np.array([0,100,0],np.uint8); im[ta&~tb]=[230,60,40]; im[~ta&tb]=[60,120,240]
Image.fromarray(im).resize((im.shape[1]*3,im.shape[0]*3),0).save(f'../../Preview/32-0/_굴걷기_{w}.png')
