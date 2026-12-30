from 공용 import *
def H(x0,x1,z0,z1,lo,hi,t):
    V=rdw(x0,x1+1,z0,z1+1,lo,hi); O=(x0,lo,z0); s=~(TT['air']|TT['plant'])[V]; h=np.where(s.any(0),V.shape[0]-1-np.argmax(s[::-1],0),-99)+lo; N=names(V)
    print('##',t,f'x {x0}..{x1}, z {z0}..{z1} (맨 위 단단한 칸 y)'); print('      '+' '.join(f'{x%1000:4d}' for x in range(x0,x1+1)))
    for j,z in enumerate(range(z0,z1+1)): print(z,' '.join(f'{v:4d}' for v in h[j]))
    top=collections.Counter(N[np.clip(h[j,i]-lo,0,None),j,i] for j in range(h.shape[0]) for i in range(h.shape[1])); print(top.most_common(8)); return V,O,N
def sl(V,O,N,z=None,x=None):
    A=N[:,z-O[2],:] if z is not None else N[:,:,x-O[0]]
    ks={}; 
    for y in range(A.shape[0]-1,-1,-1): print(y+O[1],' '.join((('.' if a in('air','cave_air') else ks.setdefault(a,chr(65+len(ks))))) for a in A[y]))
    print(ks)
n=sys.argv[1]
if n=='망루': H(2560,2578,3300,3320,60,100,n)
if n=='마구간':
    V,O,N=H(2848,2872,3490,3503,80,100,n); print([(int(x)+O[0],int(y)+80,int(z)+O[2],N[y,z,x]) for y,z,x in np.argwhere((N=='spruce_fence_gate')|(N=='oak_fence_gate')|(N=='dark_oak_fence_gate')|(N=='spruce_fence'))][:40])
if n=='성벽': H(2388,2412,2560,2580,-20,-5,n)
if n=='뼈': H(2766,2790,2086,2108,-15,20,n)
if n=='거상': H(1409,1433,2618,2654,-6,30,n)
if n=='다리':
    V,O,N=H(3992,4006,2740,2756,-34,-1,n); [ (print('z',z),sl(V,O,N,z=z)) for z in (2744,2745)]; print('물',max(int(y)+O[1] for y in np.argwhere(N=='water')[:,0]))
