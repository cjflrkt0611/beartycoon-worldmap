"""옛 흙길 자리: 남은 점선, 바꾼 자리와 둘레 풀 밀도 차이, 위에서 본 전후 그림"""
from 공통검 import *
PL=[(4720,1286),(4605,1370),(4540,1540),(4440,1562),(4315,1730),(4290,1950),(4335,2100),(4378,2300),(4398,2420),(4365,2548),(4134,2538)]
BX=[(4420,4760,1265,1480),(4270,4600,1480,1720),(4250,4400,1720,2050),(4260,4470,2050,2260),(4320,4440,2260,2480),(4110,4430,2480,2600)]
k=int(sys.argv[1]); c=BX[k]; m0=20; b=(c[0]-m0,c[1]+m0,c[2]-m0,c[3]+m0,-40,130); V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,[f'옛길{k}']); T=TT; H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]
def surf(W): s=~(T['air']|T['plant']|T['tree'])[W]; g=H-1-s[::-1].argmax(0); return g,names(W[g,ii,jj])
g0,t0=surf(A); g1,t1=surf(V); ch=np.zeros((Z,X),bool); d=np.load(f'합_옛길{k}.npz')['c']; ch[d[:,2]-O[2],d[:,0]-O[0]]=1; ch&=(t0!=t1)
BARE=['coarse_dirt','dirt','rooted_dirt','dirt_path','packed_mud']; b0,b1=np.isin(t0,BARE),np.isin(t1,BARE)
near=np.full((Z,X),1e9); xx,zz=jj+O[0],ii+O[2]
for (x0,z0),(x1,z1) in zip(PL,PL[1:]): e=(x1-x0,z1-z0); t=(((xx-x0)*e[0]+(zz-z0)*e[1])/(e[0]**2+e[1]**2)).clip(0,1); near=np.minimum(near,np.hypot(xx-x0-t*e[0],zz-z0-t*e[1]))
print('조각',k,'바꾼 윗면',int(ch.sum()),'높이 바뀐 열',int((g0!=g1).sum()),'길 30칸 안 맨흙 전/후',int((b0&(near<30)).sum()),int((b1&(near<30)).sum()),'재질',collections.Counter(t1[b1&(near<30)].tolist()).most_common(4))
l,n=ND.label(ND.binary_dilation(b1&(near<45),iterations=3)); l*=(b1&(near<45)); R=[]
for i,s in enumerate(ND.find_objects(l),1):
    if s is None: continue
    q=l[s]==i; R.append((int(q.sum()),[int(s[1].start+O[0]),int(s[1].stop-1+O[0])],[int(s[0].start+O[2]),int(s[0].stop-1+O[2])]))
R.sort(key=lambda r:-r[0]); print('  남은 맨흙 덩이(8칸↑)',[r for r in R if r[0]>=8][:18])
ab=V[(g1+1).clip(0,H-1),ii,jj]; pl=T['plant'][ab]&(ab!=AIR); gr=t1=='grass_block'; rg=ND.binary_dilation(ch,iterations=10)&~ch&gr; print('  풀 덮인 비율 바꾼 곳/둘레',round(float(pl[ch&gr].mean()),2),round(float(pl[rg].mean()),2),'윗면 재질 바꾼 곳',collections.Counter(t1[ch].tolist()).most_common(4),'둘레',collections.Counter(t1[ND.binary_dilation(ch,iterations=10)&~ch].tolist()).most_common(5))
ims=[]
for tg,W in(('전',A),('후',V)): topmap(W,O,f'검토_옛길{k}{tg}.png',3,50); ims.append(Image.open(PV/f'검토_옛길{k}{tg}.png').convert('RGB'))
w,h=ims[0].size; J=Image.new('RGB',(w*2+6,h) if h>=w*.8 else (w,h*2+6),'white'); J.paste(ims[0],(0,0)); J.paste(ims[1],(w+6,0) if h>=w*.8 else (0,h+6)); J.save(PV/f'검토_옛길{k}.png')
