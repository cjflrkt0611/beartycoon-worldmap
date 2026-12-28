import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; d=np.load('안_고목숲길.npz'); V=ids(d['keys'])[d['v']]; O=[int(q) for q in d['o']]; q=np.load('_고목길.npz'); Q=q['Q']; G=q['Gs']; n=len(Q); Y0=O[1]
def at(k): k=max(0,min(n-1,int(k))); z,x=Q[k]; return x,z,int(G[int(round(z))-2720,int(round(x))-980])
solid=lambda x,y,z:NM[V[int(np.floor(y))-Y0,int(np.floor(z))-O[2],int(np.floor(x))-O[0]]] not in('air','short_grass','fern','large_fern','azure_bluet','oxeye_daisy','lily_of_the_valley','moss_carpet','leaf_litter')
def clear(a,b,up):
    x,z,y=at(a); u,w,v=at(b); p=np.array([x+.5,y+up,z+.5]); t=np.array([u+.5,v+2.5,w+.5]); k=0
    for s in np.linspace(0,1,60):
        c=p*(1-s)+t*s
        if solid(*c): return k
        k+=1
    return k
w=sys.argv[1]; lo,hi,t={'1':(0,40,'폭포 쪽 뭍에서 들어서는 길'),'2':(50,100,'호숫가를 벗어나 숲으로'),'3':(110,165,'숲 가운데 굽이'),'4':(168,205,'고목 앞 뿌리 문'),'5':(215,280,'고목이 보이는 마지막 굽이')}[w]
best=max(((clear(a,a+L_,u)+L_*.25+u,a,L_,u) for a in range(lo,min(hi,n-14),3) for L_ in(14,20,26) for u in(3.2,4.4)),key=lambda e:e[0]); _,a,L_,u=best; print(w,n,best)
x,z,y=at(a); X,Z_,v=at(a+L_); R=75; x0,x1=int(max(min(x,X)-R,O[0])),int(min(max(x,X)+R,O[0]+V.shape[2])); z0,z1=int(max(min(z,Z_)-R,O[2])),int(min(max(z,Z_)+R,O[2]+V.shape[1])); s=Sc(V[14:120,z0-O[2]:z1-O[2],x0-O[0]:x1-O[0]],(x0,O[1]+14,z0)); pic(s,(x+.5,y+u,z+.5),(X+.5,v+2.2,Z_+.5),74,size=(900,600),title=t).save(f'../../Preview/31-3/_길눈{w}.png')
