from 걷 import *
import pickle
R,RV=pickle.load(open(H+'/_서는자리.pkl','rb')); Z,X=N.shape[1:]; w=np.zeros((Z,X),bool)
for (x,z),r in R.items():
    if any(f in(50,50.5,51) for f in r): w[z,x]=1
print('3173 행',''.join('1' if w[3173-OZ,x-OX] else '0' for x in range(3300,3320)))
e=w&np.roll(w,-1,0)&np.roll(w,-1,1)&np.roll(np.roll(w,-1,0),-1,1); l,n=ND.label(e); g=lambda x,z:int(l[z-OZ,x-OX])
print('2폭 덩이',[(x,z,g(x,z)) for x,z in((3293,3179),(3300,3178),(3306,3177),(3306,3176),(3308,3175),(3311,3173),(3310,3172))])
for z in range(3171,3182): print(z,''.join(str(min(g(x,z),9)) for x in range(3286,3318)))
# 깎아서 생긴 작은 빈 주머니
A=~NOEMP[N]&~WATt[N]; l,k=ND.label(A); big=np.bincount(l.ravel()); ch=N!=V; near=ND.binary_dilation(ch,iterations=2)
ids=[i for i in np.unique(l[near&A]) if i and big[i]<400]; print('굴 둘레 막힌 작은 빈칸 덩이',len(ids),[(int(big[i]),C(np.argwhere(l==i).min(0)),NM[V[tuple(np.argwhere(l==i)[0])]]) for i in ids][:20])
# 겉땅까지 지붕 두께
n=NM[N]; sol=NOEMP[N]&~TREt[N]&~np.isin(n,['lantern','iron_chain','pointed_dripstone']); P=np.load(D+'_판.npz'); tun=P['tun']; bk=(P['bank']|P['water'])&tun
r=[]
for z,x in np.argwhere(bk):
    c=sol[:,z,x]; s=np.nonzero(c)[0]; s=s[s>50]
    if not len(s): r.append((0,x+OX,z+OZ,0,0)); continue
    a=s[0]; t=s[-1]; th=int(c[a:t+1].sum()); r.append((th,x+OX,z+OZ,a+40,t+40))
q=[(int(a),int(b),int(c),int(d),int(e)) for a,b,c,d,e in r]; print('길·물 위 지붕(겉땅까지) <3:',len([1 for a in q if a[0]<3]),[a for a in q if a[0]<3][:30],' <5:',len([1 for a in q if a[0]<5]))
# 곧은 선: 새 수면·뭍 경계, 깎은 높이 경계
def runs(B,tag,x0,x1,z0,z1,y,L=10):
    o=[]
    b=B[z0-OZ:z1-OZ,x0-OX:x1-OX]
    for ax,bb in((0,b),(1,b.T)):
        d=bb[1:]!=bb[:-1]; sgn=bb[1:]&~bb[:-1]; sg2=~bb[1:]&bb[:-1]
        for s_ in(sgn,sg2):
            for i in range(s_.shape[0]):
                j=0
                while j<s_.shape[1]:
                    if s_[i,j]:
                        k=j
                        while k<s_.shape[1] and s_[i,k]: k+=1
                        if k-j>=L: o.append((k-j,'z=%d x %d~%d'%(i+1+z0,j+x0,k-1+x0) if ax==0 else 'x=%d z %d~%d'%(i+1+x0,j+z0,k-1+z0)))
                        j=k
                    else: j+=1
    print(tag,sorted(o,reverse=True)[:8])
for y in range(47,62): 
    B=NOEMP[N[y]]; C0=NOEMP[V[y]]; runs(B,f'y{y+40} 경계',3159,3320,3165,3232,y,9)
runs(WATt[N][49],'물가',3142,3320,3165,3232,49,8)
# 높이 지도 겉땅 전후 차이의 곧은 선·절벽
hN=np.where((NOEMP[N]&~TREt[N]).any(0),134-np.argmax((NOEMP[N]&~TREt[N])[::-1],0),0); hV=np.where((NOEMP[V]&~TREt[V]).any(0),134-np.argmax((NOEMP[V]&~TREt[V])[::-1],0),0)
dd=hN!=hV; runs(dd,'깎은 자리 둘레',3142,3330,3150,3240,0,8)
cl=np.zeros_like(hN); 
for s,ax in((1,0),(-1,0),(1,1),(-1,1)): cl=np.maximum(cl,np.roll(hN,s,ax)-hN)
print('깎은 가장자리 수직 벽 높이',collections.Counter((cl[ND.binary_dilation(dd)]).tolist()))
b=ND.binary_dilation(dd)&(cl>=5); l,k=ND.label(b,np.ones((3,3))); print('5칸 이상 벽 덩이',[(int((l==i).sum()),C((0,*np.argwhere(l==i).min(0)))[::2],C((0,*np.argwhere(l==i).max(0)))[::2],int(cl[l==i].max())) for i in range(1,k+1)][:20])
