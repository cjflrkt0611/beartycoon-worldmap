"""마지막 검토: 겹친 화분, 흙길 위 1/16칸 틈, 다리 밑 남은 흙 → 합_노점틈.npz, 합_다리밑흙3.npz"""
from 공 import *
b=(2920,3300,3040,3400,60,190); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; I=B.id; CD=I('coarse_dirt'); nm=names(A)
for x,y,z in((3157,95,3209),(3151,91,3244)):
    k=(y-O[1],z-O[2],x-O[0]); u,m,w=[str(nm[k[0]+d,k[1],k[2]]) for d in(-1,0,1)]; print((x,y,z),u,m,w)
    if m.startswith('potted_') and u.startswith(('potted_','flower_pot')): V[k]=AIR
    elif w.startswith('potted_') and m.startswith(('potted_','flower_pot')): V[k[0]+1,k[1],k[2]]=AIR
pot=np.char.find(nm,'potted_')==0; d2=np.zeros_like(pot); d2[1:]=pot[1:]&pot[:-1]; V[d2]=AIR; print('겹친 화분',int(d2.sum()))
thru=(TT['air']|TT['plant']|TT['fluid'])[V]; p=nm=='dirt_path'; q=np.zeros_like(p); q[:-1]=p[:-1]&~thru[1:]; q&=~TT['tree'][np.r_[V[1:],V[-1:]]]; up=nm[1:][q[:-1]]; print('흙길 위 얹힌 칸',int(q.sum()),collections.Counter(up.tolist()).most_common(14)); V[q]=CD
lst('합_노점틈',A,V,O)
b=(1595,1632,4852,4896,-25,12); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; I=B.id; [I(k) for k in('stone','andesite','tuff')]; Y=np.arange(A.shape[0])[:,None,None]
E_=(TT['air']|TT['plant'])[A]; s=np.zeros(E_.shape,bool); s[:,1:]|=E_[:,:-1]; s[:,:-1]|=E_[:,1:]; s[:,:,1:]|=E_[:,:,:-1]; s[:,:,:-1]|=E_[:,:,1:]
n=names(A); d=np.isin(n,['dirt','coarse_dirt','rooted_dirt'])&s; so=np.isin(n,['dirt','coarse_dirt','rooted_dirt','grass_block'])&s; tall=d&(np.roll(so,1,0)|np.roll(so,-1,0)); tall[:, :, :12]=0 if False else tall[:,:,:12]; m=np.zeros(d.shape[1:],bool); m[4860-O[2]:4886-O[2],1598-O[0]:1626-O[0]]=1; tall&=m[None]
for y,z,x in np.argwhere(tall): V[y,z,x]=I(['stone','andesite','stone','tuff'][(x//3+z//3+y)%4])
print('다리 밑 흙벽',int(tall.sum())); lst('합_다리밑흙3',A,V,O)
