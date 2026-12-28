from 공검 import *
def show(x0,x1,z0,z1,ys):
    A,V=[ld(w,x0,x1,z0,z1,min(ys),max(ys)+1) for w in('전','후')]; N=names()
    for y in ys:
        print('--- y',y,'x',x0,'..')
        for z in range(z1-z0): print(z+z0,' '.join(N[V[y-min(ys),z,x]][:9].ljust(9)+('*' if V[y-min(ys),z,x]!=A[y-min(ys),z,x] else ' ') for x in range(x1-x0)))
show(4772,4784,1668,1678,(155,156,157,158)); show(4676,4686,1559,1567,(155,156,157,158)); show(5388,5396,2108,2117,(145,146,147)); show(5298,5306,2130,2147,(144,145))
d=np.load(HERE/'실제차이.npz'); c,b,a,_=diffs(); K=d['keys'].astype(str); m=(a=='tall_grass'); hf=np.array([('upper' in k) for k in K])[d['a']]; q={tuple(p) for p in c[m&hf]}; lo=c[m&~hf]; mis=[tuple(int(v) for v in p) for p in lo if (p[0],p[1]+1,p[2]) not in q]; print('위쪽 없는 두 칸 풀',len(mis),mis[:20])
