"""서쪽 다리 밑 남은 흙벽(재검토 14번)과 우물 지붕 기둥 잇기 → 합_다리밑흙2.npz, 합_우물지붕.npz"""
from 공 import *
b=(1590,1632,4852,4896,-25,12); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; I=B.id; [I(k) for k in('stone','andesite','tuff')]; g=hmap(A,O)-O[1]; Y=np.arange(A.shape[0])[:,None,None]
E=(TT['air']|TT['plant'])[A]; s=np.zeros(E.shape,bool); s[:,1:]|=E[:,:-1]; s[:,:-1]|=E[:,1:]; s[:,:,1:]|=E[:,:,:-1]; s[:,:,:-1]|=E[:,:,1:]; d=np.isin(names(A),['dirt','coarse_dirt','rooted_dirt'])&s
for x0,x1,z0,z1,t in((1609,1625,4865,4869,'a'),(1617,1625,4878,4882,'b'),(1598,1614,4878,4885,'c')):
    q=d.copy(); m=np.zeros(q.shape[1:],bool); m[z0-O[2]:z1+1-O[2],x0-O[0]:x1+1-O[0]]=1; q&=m[None]&(Y+O[1]<=-11)
    for y,z,x in np.argwhere(q): V[y,z,x]=I(['stone','andesite','stone','tuff'][(x//3+z//3+y)%4])
    print(t,'흙벽',int(q.sum()))
lst('합_다리밑흙2',A,V,O)
b=(3215,3545,3075,3245,84,136); A=rdw(*b); O=(b[0],b[4],b[2]); V=A.copy(); n=names(A)
for cx,cz,y0 in((3228,3231,126),(3533,3086,91)):
    for z in range(cz-3,cz+4):
        for x in range(cx-3,cx+4):
            c=[str(n[y-O[1],z-O[2],x-O[0]]) for y in range(y0,y0+9)]
            for k in range(1,8):
                if c[k-1]=='spruce_log' and c[k] in('air','cave_air') and c[k+1].endswith(('_slab','_stairs')): V[y0+k-O[1],z-O[2],x-O[0]]=A[y0+k-1-O[1],z-O[2],x-O[0]]; print('기둥 잇기',(x,y0+k,z),c)
lst('합_우물지붕',A,V,O)
