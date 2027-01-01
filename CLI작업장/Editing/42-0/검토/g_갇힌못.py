from f_걷기 import *
p=P('폭'); ox,oy,oz=p.O; M=masks(p,p.N); n,w,fl,hb,sol=M; s0=w&~D(w)&~fl; s0[56:]=0; l,c=ND.label(s0,ST)
for c_ in((5131,9,2404),(5126,12,2410),(5122,12,2412),(5092,12,2368)):
    for i in range(1,c+1):
        q=np.argwhere(l==i); 
        if q[0][0]+oy==c_[1] and abs(q[:,2].mean()+ox-c_[0])<1.6 and abs(q[:,1].mean()+oz-c_[2])<1.6:
            print('==',c_,len(q)); 
            for a,b,d in q: print((int(d)+ox,int(a)+oy,int(b)+oz),'위:',[p.nm[p.N[a+j,b,d]] for j in range(1,5)],'전 위:',[p.nm[p.V[a+j,b,d]] for j in range(1,5)])
def sec(z=None,x=None,a=(5110,5165),y=(0,34)):
    G=lambda A,q:{'air':'.','water':'~','stone':'#','calcite':'C','grass_block':'g','dirt':'d','andesite':'a','gravel':'v'}.get(p.nm[A[q]],'%')
    for t,A in(('전',p.V),('후',p.N)):
        print(t,'z' if z else 'x',z or x,a)
        for h in range(y[1],y[0]-1,-1): print(f'{h:3d} '+''.join(('!' if p.nm[A[h-oy,(z-oz if z else c-oz),(c-ox if z else x-ox)]]=='water' and fl_[t][h-oy,(z-oz if z else c-oz),(c-ox if z else x-ox)] else G(A,(h-oy,(z-oz if z else c-oz),(c-ox if z else x-ox)))) for c in range(*a)))
fl_={'전':masks(p,p.V)[2],'후':fl}
sec(z=2404); sec(z=2410); sec(z=2396); sec(x=5131,a=(2376,2425))
