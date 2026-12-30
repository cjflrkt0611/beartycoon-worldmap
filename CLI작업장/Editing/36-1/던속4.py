from 틀 import *
w=sys.argv[1]
def 재(b): O=(b[0],b[4],b[2]); V=rdw(*b); so=TT['air'][V]|TT['plant'][V]; T=np.where(so.all(0),0,V.shape[0]-1-np.argmax(~so[::-1],0))+O[1]+1; return V,O,so,T
def 표(T,O,x0,x1,z0,z1,s): print('z\\x '+''.join(f'{x:5d}' for x in range(x0,x1,s))); [print(z,''.join(f'{T[z-O[2],x-O[0]]:5d}' for x in range(x0,x1,s))) for z in range(z0,z1,s)]
if w=='7':
    V,O,so,T=재((2825,2935,4520,4610,-40,40)); 표(T,O,2862,2926,4544,4592,3); n=names(V)
    P=np.argwhere(np.isin(n[18:40,10:72,8:72],['waxed_exposed_copper','waxed_exposed_cut_copper','brown_terracotta','granite'])); print(len(P))
    c=n[:, 4560-O[2],2880-O[0]]; print([ (y+O[1],a) for y,a in enumerate(c) if a!='air'][-14:])
    print(collections.Counter(n[24:36,30:52,48:66].ravel().tolist()).most_common(20))
if w=='3':
    V,O,so,T=재((4940,4996,3400,3420,-2,30)); n=names(V)
    for h in range(3,9): print('y',h); [print(z,' '.join(f'{n[h-O[1],z-O[2],x-O[0]][:9]:9s}' for x in range(4961,4976))) for z in range(3406,3417)]
    print('천장',[int(np.argmax(~so[6-O[1]:,z-O[2],4968-O[0]]))+6 for z in(3408,3412,3420-1)]); print(collections.Counter(n[4:,6:8].ravel().tolist()).most_common(12))
if w=='5': V,O,so,T=재((5030,5095,1745,1815,200,245)); 표(T,O,5050,5076,1764,1794,2); print(collections.Counter(names(V).ravel().tolist()).most_common(24)); n=names(V); print([n[208-O[1]-1,z-O[2],5062-O[0]] for z in range(1766,1792)], n[206-O[1]:210-O[1],1789-O[2],5062-O[0]])
if w=='6': V,O,so,T=재((4455,4520,560,600,55,110)); 표(T,O,4473,4502,574,594,1); print(collections.Counter(names(V).ravel().tolist()).most_common(20))
if w=='2':
    V,O,so,T=재((995,1055,2840,2905,-14,50)); n=names(V); print([(y,''.join('.' if so[y-O[1],2857-O[2],x-O[0]] else '#' for x in range(1008,1042))) for y in range(-6,14,3)])
    for z in range(2853,2864): print(z,''.join('.' if so[-5-O[1],z-O[2],x-O[0]] else '#' for x in range(1008,1042)),''.join('.' if so[5-O[1],z-O[2],x-O[0]] else '#' for x in range(1008,1042)))
    print('천장',[int(np.argmax(~so[-6-O[1]:,z-O[2],1025-O[0]])) for z in(2857,2860,2866,2872)])
if w=='8':
    V,O,so,T=재((1716,1745,4830,4865,58,100)); n=names(V)
    for x in range(1727,1734): print(x,' '.join(f'{n[63-O[1],z-O[2],x-O[0]][:8]:8s}' for z in range(4840,4855)))
    for y in range(62,82): print(y,' '.join(f'{n[y-O[1],z-O[2],1731-O[0]][:8]:8s}' for z in range(4840,4855)))
    print('천장',int(np.argmax(~so[5:,4847-O[2],1733-O[0]]))); print([n[65-O[1],4847-O[2],x-O[0]] for x in range(1718,1742)])
if w=='9':
    V,O,so,T=재((2850,2905,1595,1645,-45,20)); 표(T,O,2866,2890,1602,1632,1)
