from 도구 import *; import 그림도구; 그림도구.CAVE=True
b=(796,1204,976,1296,6,134); V=rdw(*b); O=(b[0],b[4],b[2]); W=V.copy(); d=np.load(sys.argv[1]); c=d['c']; K=ids(d['keys']) if 'ids' in globals() else None
W[c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]]=K[d['a']]
D=np.load('_등_걷는칸.npy') if Path('_등_걷는칸.npy').exists() else None
L=json.loads(sys.argv[2]); eyes(V,O,[('전 · '+a,tuple(b_),tuple(c_),f) for a,b_,c_,f in L],sys.argv[3]+'_전.png'); eyes(W,O,[('후 · '+a,tuple(b_),tuple(c_),f) for a,b_,c_,f in L],sys.argv[3]+'_후.png')
