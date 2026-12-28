import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; d=np.load(sys.argv[1]); V=ids(d['keys'])[d['v']]; O=[int(q) for q in d['o']]; q=np.load('_고목길.npz'); Q=q['Q']; G=q['Gs']; n=len(Q)
def at(k): k=max(0,min(n-1,int(k))); z,x=Q[k]; return x,z,int(G[int(round(z))-2720,int(round(x))-980])
def go(a,b,out,t,up=2.2,fov=70):
    x,z,y=at(a); u,w,v=at(b); d_=np.hypot(u-x,w-z); up=2.7; R=60; x0,x1=int(max(min(x,u)-R,O[0])),int(min(max(x,u)+R,O[0]+V.shape[2])); z0,z1=int(max(min(z,w)-R,O[2])),int(min(max(z,w)+R,O[2]+V.shape[1])); s=Sc(V[14:100,z0-O[2]:z1-O[2],x0-O[0]:x1-O[0]],(x0,O[1]+14,z0)); pic(s,(x,y+up,z),(u,v+2.6,w),fov,size=(900,600),title=t).save(out)
for w in sys.argv[2].split(','):
    k={'1':(2,26,'들머리 뿌리 문'),'2':(70,96,'호숫가 숲길'),'3':(n*.5,n*.5+26,'숲 가운데'),'4':(n*.62-22,n*.62+8,'고목 앞 뿌리 문'),'5':(n-46,n-14,'고목 앞마당')}[w]; go(k[0],k[1],f'../../Preview/31-3/_길눈{w}.png',k[2])
