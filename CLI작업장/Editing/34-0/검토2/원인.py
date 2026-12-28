from 공 import *
L=['별채언덕','둘레_북둑','둘레_동물가','둘레_서언덕','둘레_마무리']; RK={'stone','andesite','tuff','cobblestone','mossy_cobblestone'}
B={'동진흙':(1882,1893,4573,4584),'서진흙':(1740,1750,4638,4657),'네모':(1740,1748,4545,4552),'남서':(1651,1654,4773,4784)}
nm=lambda k:k.split('[')[0].split(':')[-1]
for f in L:
    d=np.load(f'합_{f}.npz',allow_pickle=True); k=[nm(q) for q in d['keys']]; c=d['c']
    for t,(x0,x1,z0,z1) in B.items():
        q=np.nonzero((c[:,0]>=x0)&(c[:,0]<=x1)&(c[:,2]>=z0)&(c[:,2]<=z1))[0]; C=collections.Counter((k[d['b'][i]],k[d['a'][i]]) for i in q if k[d['a'][i]] in RK)
        if C: print(f,t,C.most_common(4))
b=(1650,1900,4495,4555,-20,20); V=rdw(*b); n=names(V); O=(b[0],b[4],b[2]); so=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]
for x,z in((1668,4512),(1825,4531),(1880,4538)):
    w=(np.char.endswith(n,'_wood')|np.char.endswith(n,'_log')); l,_=ND.label(w,np.ones((3,3,3))); m=l==l[-11-O[1],z-O[2],x-O[0]]; t=ND.binary_dilation(m,np.ones((3,3,3)))&so; f=ND.binary_dilation(m)&so; print((x,z),'줄기',int(m.sum()),'면으로 닿은 땅',int(f.sum()),'모서리까지 닿은 땅',int(t.sum()),[(int(a[2]+O[0]),int(a[0]+O[1]),int(a[1]+O[2]),str(n[tuple(a)])) for a in np.argwhere(t)[:4]])
