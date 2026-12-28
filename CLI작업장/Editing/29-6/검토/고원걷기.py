from 발 import *
b=(4230,5640,2690,4085,-32,92); O=(b[0],b[4],b[2]); w=sys.argv[1]; t=time.time(); Q=load_c(w,b); np.savez_compressed(HERE/f'발_{w}.npz',Q=Q); print(w,Q.shape,f'{time.time()-t:.0f}s',flush=True)
G,idx,P,h=graph(Q); Y=h+O[1]; s=nid(idx,O,(5100,-11,3250)); print('시작',P[s][[2,0,1]]+O,'선 자리',len(P),f'{time.time()-t:.0f}s',flush=True); F=bfs(G,s); B=bfs(G.T.tocsr(),s)
np.savez_compressed(HERE/f'닿음_{w}.npz',P=P.astype(np.int16),h=h,F=F,B=B); M=np.load(HERE/f'지도_사막_{w}.npz'); 
X_,Z_=P[:,2]+O[0],P[:,1]+O[2]; top=(Y>=48)&(abs(Y-1-M['hg'][Z_-M['o'][1],X_-M['o'][0]])<=1)
print(w,'윗면 선 자리(y48 위, 땅 겉)',int(top.sum()),'닿음',int((top&F).sum()),'되돌아옴까지',int((top&F&B).sum()),'갇힘(닿고 못 돌아옴) 전체',int((F&~B).sum()),'윗면에서',int((top&F&~B).sum()))
Gn,_,_,_=graph(Q,up=.6); Fn=bfs(Gn,s); print(w,'뛰지 않고 닿는 윗면',int((top&Fn).sum()),f'{time.time()-t:.0f}s')
