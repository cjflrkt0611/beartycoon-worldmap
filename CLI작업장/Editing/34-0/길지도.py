from 공 import *
k=int(sys.argv[1]); XS=[4280,4507,4734,4961,5188,5415,5642]; ZS=[1270,1850,2430]; b=(XS[k%6],XS[k%6+1],ZS[k//6],ZS[k//6+1],-15,185); Hs=[];Ns=[]
for z in range(b[2],b[3],145):
    V=rdw(b[0],b[1],z,min(z+145,b[3]),b[4],b[5]); s=~(TT['air']|TT['plant']|TT['tree'])[V]; g=V.shape[0]-1-s[::-1].argmax(0); Hs.append((g-15).astype(np.int16)); Ns.append(names(np.take_along_axis(V,g[None],0)[0]))
np.savez(f'_길{k}.npz',h=np.concatenate(Hs),n=np.concatenate(Ns))
