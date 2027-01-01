from 기본 import *
ch=N!=V; c=np.argwhere(ch); print('모양',N.shape,'번호 최대',N.max(),len(K),'바뀐 칸',len(c),C(c.min(0)),C(c.max(0)))
d=np.load(D+'합_물길동굴.npz',allow_pickle=True); cc=d['c']; kk=d['keys']; i=(cc[:,1]-OY,cc[:,2]-OZ,cc[:,0]-OX)
print('npz',len(cc),'중복',len(cc)-len(np.unique(cc,axis=0)),'전 불일치',int((kk[d['b']]!=ks[V[i]]).sum()),'후 불일치',int((kk[d['a']]!=ks[N[i]]).sum()),'ch와 같음',len(cc)==len(c))
print('번호표 밖 이름',[k for k in kk if str(k) not in K][:5])
W=WATt[N]; ty=collections.Counter(ks[N[W&ch]].tolist()); print('새 물 종류',ty.most_common(8))
y=49
for nm,A in(('지금',V),('뒤',N)):
    s=WATt[A][y]; l,n=ND.label(s); f=lambda x,z:int(l[z-OZ,x-OX]); print(nm,'수면 덩이 분수',f(3141,3219),f(3142,3219),'못',f(3168,3216),'굴',f(3229,3186),'동못',f(3293,3188),'호수',f(3319,3176),f(3330,3176), '크기',np.bincount(l.ravel())[1:8])
# 분수 둘레 그림
for yy in (50,49,48): 
    print('y',yy+40); 
    for z in range(3208,3232): print(z,''.join('~' if WATt[N[yy,z-OZ,x-OX]] else '.' if AIRt[N[yy,z-OZ,x-OX]] else ',' if PLt[N[yy,z-OZ,x-OX]] else '#' for x in range(3120,3180)))
# 샘
op=(AIRt|PLt)[N]&~W; near=ND.binary_dilation(ch,iterations=2)
for nm,ax,s in (('아래',0,1),('x',2,1),('x',2,-1),('z',1,1),('z',1,-1)):
    r=W&np.roll(op,s,ax)&near; print('샘',nm,int(r.sum()),[C(p) for p in np.argwhere(r)][:8])
src=m(lambda a,b:a=='water' and 'level=0' not in b); r=src[N]&near; print('흐르는 물',int(r.sum()),[C(p) for p in np.argwhere(r)][:8])
hi=W&near; print('새 둘레 물 y분포',{int(k)+40:int(v) for k,v in zip(*np.unique(np.argwhere(hi)[:,0],return_counts=True))})
top=W&near; top[:-1]&=~W[1:]; print('수면(위에 물 없는) y분포',{int(k)+40:int(v) for k,v in zip(*np.unique(np.argwhere(top)[:,0],return_counts=True))})
t=top.copy(); t[49]=0; print([ (C(p),K[N[tuple(p)]],K[N[p[0]+1,p[1],p[2]]]) for p in np.argwhere(t)][:25])
