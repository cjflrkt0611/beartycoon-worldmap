import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(3050,3190,3155,3290,60,150); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_분수깃발']); nv,nn=names(V),names(N)
print('빨간 깃발 둘레'); 
for y in range(97,88,-1):
    print(y,[f"{nv[y-O[1],3242-O[2],x-O[0]]}>{nn[y-O[1],3242-O[2],x-O[0]]}" if nv[y-O[1],3242-O[2],x-O[0]]!=nn[y-O[1],3242-O[2],x-O[0]] else nn[y-O[1],3242-O[2],x-O[0]] for x in range(3127,3136)])
zz,xx=np.mgrid[b[2]:b[3],b[0]:b[1]]; R=np.hypot(xx-3117,zz-3219)<=50
for t in ('lantern','dark_oak_fence','cobblestone_wall','shroomlight'):
    for lab,A in(('전',nv),('후',nn)):
        q=(A==t)&R[None]; print(t,lab,int(q.sum()),[P(O,p) for p in np.argwhere(q)][:40] if lab=='후' else '')
# 빛: 광장 서는 칸
def stand(A):
    so=~(TT['air']|TT['plant']|TT['fluid'])[A]; s=np.zeros(A.shape,bool); s[1:-1]=so[:-2]&~so[1:-1]&~so[2:]&~TT['fluid'][A[1:-1]]; return s
for lab,A in(('전',V),('후',N)):
    s=stand(A)&(R)[None]; s[:85-O[1]]=0; s[100-O[1]:]=0; L=light(A); print(lab,'서는 칸',int(s.sum()),'빛0',int((s&(L==0)).sum()),'빛<4',int((s&(L<4)).sum()),'평균',round(float(L[s].mean()),1))
ch=V!=N; print('물 바뀐 칸',int((TT['fluid'][V]!=TT['fluid'][N]).sum()))
E=[('남쪽 빨간 깃발',(3132,94.6,3250),(3132,94,3242),75),('서쪽',(3090,95,3219),(3117,95,3219),85),('북서 위',(3080,112,3185),(3117,90,3225),75),('동쪽',(3150,95,3225),(3117,94,3222),85)]
eyes(N,O,E,'_검토A_1분수.png')
