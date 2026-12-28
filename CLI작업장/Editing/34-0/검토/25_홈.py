from 공통검 import *
d=np.load('검토/_칸.npz'); sh=tuple(d['sh']); P,S=[np.unpackbits(d[k])[:np.prod(sh)].reshape(sh).astype(bool) for k in 'PS']; X0,Z0,Y0=4230,1250,-40
# 단단한 땅만(나무·물은 빈칸으로 봄) 하늘 트임
A=~S; sky=np.cumprod(A[::-1],0,dtype=np.uint8)[::-1].astype(bool)
n=A&~sky                                   # 지붕 밑 빈칸
o=np.zeros_like(n)
for ax in(1,2):
    for s in(1,-1): o|=np.roll(sky,s,ax)
o&=n                                       # 바깥으로 바로 트인 홈
o2=n&ND.binary_dilation(o,iterations=2)     # 두 칸 깊이까지
H=np.where(S.any(0),sh[0]-1-S[::-1].argmax(0),0); near=ND.maximum_filter(H,11)-ND.minimum_filter(H,11)
o[:, near<25]=0
o[:25]=0; o[200:]=0                         # y -15 밑·160 위 빼기
np.save('검토/_홈.npy',np.packbits(o)); print('바깥으로 트인 홈 칸',int(o.sum()))
l,k=ND.label(ND.binary_dilation(o,np.ones((3,3,3)),iterations=3)); l[~o]=0; sz=np.bincount(l.ravel()); sz[0]=0; ob=ND.find_objects(l); R=[]
for i in np.nonzero(sz>=12)[0]:
    a=ob[i-1]; q=o[a]&(l[a]==i); ys=np.nonzero(q.any((1,2)))[0]; R.append((int(sz[i]),'높이칸',len(ys),[a[2].start+X0,a[2].stop+X0-1],[a[0].start+Y0,a[0].stop+Y0-1],[a[1].start+Z0,a[1].stop+Z0-1]))
R.sort(key=lambda r:-r[0]); print('덩이',len(R)); [print(r) for r in R[:70]]
# 지도
m=o.sum(0); I=np.zeros(m.shape+(3,),np.uint8); h=np.clip((H+Y0+20)*1.1,0,200).astype(np.uint8); I[...]=h[...,None]; I[ND.maximum_filter(m,3)>0]=(255,160,0); I[ND.maximum_filter(m,3)>=4]=(255,0,0); Image.fromarray(I).save(PV/'검토_홈지도.png')
