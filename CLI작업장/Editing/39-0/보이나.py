"""길목을 걸으며(눈높이) 앞쪽 표지·볼거리가 보이는지, 다음 볼거리까지 달려서 몇 초인지"""
from 놓기 import *
z=np.load(H39/'_길목.npz',allow_pickle=True); V=z['V']; O=[int(i) for i in z['O']]; Q=json.load(open(H39/'길목_자리.json',encoding='utf8')); import 사람그림 as SG
m=SG.GT.ids([str(k) for k in z['keys']]); W=m[V]; so=~(TT['air'][W]|TT['plant'][W]); h=np.where(so.any(0),so.shape[0]-1-np.argmax(so[::-1],0),0)
A=np.load(H39/'_길목.npz',allow_pickle=True)['A']; g0=~(TT['air'][m[A]]|TT['plant'][m[A]]|TT['tree'][m[A]]); g=np.where(g0.any(0),g0.shape[0]-1-np.argmax(g0[::-1],0),0)
R=[(3500,2905),(3560,2935),(3666,2850),(3796,2900),(3828,2935),(3936,2953),(4039,2945),(4166,2962),(4262,2962),(4334,2910),(4420,2964),(4460,2985),(4495,3010)]; P=[]
for a,b in zip(R[:-1],R[1:]):
    n=int(math.dist(a,b)//8); P+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
def see(e,t):
    d=np.linalg.norm(t-e); q=e+(t-e)*np.linspace(0,.985,int(d*1.5))[:,None]; i=(q[:,1]//1).astype(int)-O[1]; j=(q[:,2]//1).astype(int)-O[2]; k=(q[:,0]//1).astype(int)-O[0]; return not so[np.clip(i,0,so.shape[0]-1),j,k].any()
out=[]; last=None; gap=[]; s=0; prev=None
for x,z_ in P:
    y=int(g[int(z_)-O[2],int(x)-O[0]])+O[1]; e=np.array([x,y+2.62,z_]); v=[]
    if prev: s+=math.dist(prev,(x,z_))
    prev=(x,z_)
    for q in Q:
        X,Z=q['x'],q['z']; top=int(h[Z-O[2],X-O[0]])+O[1]; d=math.dist((x,z_),(X,Z))
        if q['집']=='표지' and d<420 and X>x-20 and see(e,np.array([X+.5,top+.3+(9 if '연기' in q['것'] else 0),Z+.5])): v.append(q['것'])
        if d<46: gap.append(s)
    out.append((int(x),y,len(v)>0,v))
print('걷는 자리',len(out),'앞 표지가 보이는 자리',sum(o[2] for o in out)); 
for k in range(0,len(out),6): print(out[k])
G=sorted(set([0]+gap+[s])); print('길이',round(s),'볼거리 곁(46칸)을 지난 뒤 다음까지 가장 긴 빈 구간',round(max(b-a for a,b in zip(G,G[1:]))),'칸 = 달려서',round(max(b-a for a,b in zip(G,G[1:]))/5.612),'초')
