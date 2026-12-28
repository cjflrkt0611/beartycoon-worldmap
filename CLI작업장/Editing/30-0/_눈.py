import sys; sys.path.insert(0,'../26-0'); from 공통 import *
def view(nm,B):
    V=C.load_box(Path('바탕섬'),B[0],B[1],B[2],B[3],B[4],B[5]).copy(); d=np.load(f'합_{nm}.npz'); c=d['c']; m=np.all((c>=[B[0],B[4],B[2]])&(c<[B[1],B[5],B[3]]),1); c=c[m]
    sp=mod('W',WS/'Source/22-7_배열쓰기.py'); i=sp.ids(d['keys']); V[c[:,1]-B[4],c[:,2]-B[2],c[:,0]-B[0]]=i[d['a'][m]]; return V
if __name__=='__main__':
    B=(1674,1692,4500,4518,-20,10); V=view('늪',B); N=np.array(io.REG.names); T=C.tables(); so=~T['air'][V]&~T['fluid'][V]; lb,k=ndi.label(so,ndi.generate_binary_structure(3,3)); j=lb[-9+20,4509-4500,1682-1674]; print(j)
    for y,z,x in np.argwhere(lb==j)[:30]: print(x+1674,y-20,z+4500,N[V[y,z,x]])
