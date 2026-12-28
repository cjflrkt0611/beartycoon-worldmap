from 공통검 import *
q=np.load('합_옛계단.npz',allow_pickle=True); c=q['c']; ky=ids(q['keys']); a,b=ky[q['a']],ky[q['b']]; lo,hi=c.min(0),c.max(0); print('칸',len(c),'상자',lo,hi)
W=rdw(int(lo[0])-24,int(hi[0])+25,int(lo[2])-24,int(hi[2])+25,int(lo[1])-10,215); O=(int(lo[0])-24,int(lo[1])-10,int(lo[2])-24); v=W[c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]]; print('지금 세계 = 후',int((v==a).sum()),'= 전',int((v==b).sum()),'둘 다 아님',int(((v!=a)&(v!=b)).sum()))
