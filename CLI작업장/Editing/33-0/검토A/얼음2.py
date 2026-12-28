import sys; sys.path.insert(0,'검토A'); from 공 import *; import collections
b=(3590,3780,300,420,20,170); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_얼음칼날_가'],); n=names(N); I=np.isin(n,['ice','packed_ice','blue_ice'])
p=(61-20,355-300,3734-3590); print('외톨이 얼음 둘레',{d:str(n[tuple(np.array(p)+d)]) for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))})
l,k=ND.label(I,np.ones((3,3,3))); z=ND.sum(I,l,range(1,k+1))
for i in np.argsort(-z)[:2]:
    q=np.argwhere(l==i+1); ys=q[:,0]; print('칼날',int(z[i]),'층별 칸(5칸마다)',[(int(y+20),int((ys==y).sum())) for y in range(ys.min(),ys.max()+1,6)],'맨 끝 3층',[int((ys==y).sum()) for y in range(ys.max()-2,ys.max()+1)],'끝 자리',P(O,q[ys.argmax()]))
    # 밑동: 얼음과 땅이 맞닿은 칸, 땅 위 공기 틈
    m=l==i+1; so=~TT['air'][N]&~I&~TT['plant'][N]; ct=0
    for ax,s in((0,1),(1,1),(1,-1),(2,1),(2,-1)): ct+=int((np.roll(so,s,ax)&m).sum())
    print('   땅과 맞닿은 면',ct); lo=m&(np.arange(20,170)<ys.min()+20+12)[:,None,None]; under=lo.copy(); under[1:]&=TT['air'][N[:-1]]; print('   밑 12칸에서 아래가 빈 얼음',int(under.sum()),'/',int(lo.sum()))
    e=q[ys.argmin()]; print('   밑동 자리',P(O,e))
# 새 돌(눈밭에 박은 것) 겉으로 드러난 칸
ch=V!=N; st=ch&(n=='stone'); ex=st.copy(); ex[:-1]&=TT['air'][N[1:]]; print('겉으로 드러난 새 돌',int(ex.sum()),'새 돌',int(st.sum()),[P(O,p) for p in np.argwhere(ex)][:12]); g=np.argwhere(ex); 
if len(g): print('  범위',P(O,g.min(0)),P(O,g.max(0)),'둘레 겉 재료',collections.Counter(np.take_along_axis(n,(hmap(N,O)-20)[None],0)[0][35:85,60:150].ravel().tolist()).most_common(5))
E1=(3640,60,398); E=[('작은 칼날 밑동',(3662,56,392),(3645,48,380),80),('큰 칼날 밑동',(3672,66,378),(3668,58,350),85),('큰 칼날 끝',(3700,120,400),(3728,140,350),70),('동쪽 밑',(3752,72,385),(3728,60,350),80)]
eyes(N,O,E,'_검토A_9밑동.png')
