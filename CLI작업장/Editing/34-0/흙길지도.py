from 공 import *
k=int(sys.argv[1]); xs=[4100,4260,4420,4580,4760]; i,j=k%4,k//4; z0=1260+j*370; Hs=[];Ns=[]
for z in range(z0,z0+370,185):
    V=rdw(xs[i],xs[i+1],z,z+185,-40,130); s=~(TT['air']|TT['plant']|TT['tree'])[V]; s[-1]=False; g=V.shape[0]-1-s[::-1].argmax(0); Hs.append((g-40).astype(np.int16)); Ns.append(names(np.take_along_axis(V,g[None],0)[0]))
np.savez(f'_흙{k}.npz',h=np.concatenate(Hs),n=np.concatenate(Ns))
