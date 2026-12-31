import sys; from 실내 import *
def show(i,ys=None):
    V,nm,O=읽기(i,1); r,f,h,d=방(i,V,nm); S=[y for y,n,_ in 재기(i)[3]] if ys is None else ys
    G=[]
    for y in S:
        k=y-O[1]; A=[]
        for z in range(V.shape[1]):
            s=''
            for x in range(V.shape[2]):
                n=nm[V[k,z,x]]; u=nm[V[k-1,z,x]]; a=nm[V[k+1,z,x]]
                c='.' if r[k,z,x] else ' ' if n.endswith('air') else 'D' if n.endswith('_door') else 'H' if n=='ladder' else 's' if 'stairs' in n else '_' if 'slab' in n else 'f' if 'fence' in n else 'W' if 'glass' in a else 't' if 'trapdoor' in n else ',' if 'carpet' in n else 'k' if any(q in n for q in 가구) else '#' 
                if c==' ' and u.endswith('air') and nm[V[k-2,z,x]].endswith('air'): c='o' if (r[k,max(0,z-1):z+2,max(0,x-1):x+2]).any() else ' '
                s+=c
            A.append(s)
        G.append((y,A))
    print(i,이름[i],O); n=0
    for a in range(0,len(G),3):
        g=G[a:a+3]; print('   '.join(f'y{y}'.ljust(len(A[0])) for y,A in g))
        for z in range(len(g[0][1])): print('   '.join(A[z] for _,A in g).rstrip())
if __name__=='__main__': [show(int(a)) for a in sys.argv[1:]]
