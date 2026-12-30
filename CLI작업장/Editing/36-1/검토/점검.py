exec(open('검토/공.py',encoding='utf8').read())
from collections import Counter
KS=lambda i:io.REG.keys[int(i)]
def col(V,A,O,x,z,y0,y1): 
    for y in range(y1,y0-1,-1): a,b=KS(A[y-O[1],z-O[2],x-O[0]]),KS(V[y-O[1],z-O[2],x-O[0]]); print('  ',(x,y,z),a if a==b else a+'  ==>  '+b)
P,f,b,O,V,A,l=싣기('광1',25,40,20); NA,NV=names(A),names(V)
print('광1 사슬'); col(V,A,O,3230,3239,88,101)
for n in('iron_chain','lantern','candle','cauldron','water_cauldron','campfire','barrel'):
    p=np.argwhere(NA==n); print(n,'원래',len(p),[(int(x)+O[0],int(y)+O[1],int(z)+O[2],NV[y,z,x]) for y,z,x in p[:14]])
w=NA=='water'; h=w.sum(0); q=np.argwhere(h>=4); print('물기둥 열',[(int(x)+O[0],int(z)+O[2],int(h[z,x])) for z,x in q[:10]],'원래 물 칸',int(w.sum()),'그대로',int((w&(V==A)).sum()))
if len(q):
    z,x=q[0]; ys=np.where(w[:,z,x])[0]; print('물기둥 Y',ys.min()+O[1],ys.max()+O[1]); col(V,A,O,int(x)+O[0],int(z)+O[2],int(ys.max())+O[1]-3,int(ys.max())+O[1]+5)
    y0=int(ys.min()); 
    for y in(y0-1,y0,y0+1):
        print('Y',y+O[1]); 
        for zz in range(z-8,z+12): print(zz+O[2],' '.join(('*' if V[y,zz,xx]!=A[y,zz,xx] else ' ')+({'air':'.','cave_air':'.','water':'~','stone':'s'}.get(NV[y,zz,xx],NV[y,zz,xx][:3])+(KS(V[y,zz,xx]).split('level=')[1][0] if 'level=' in KS(V[y,zz,xx]) else '')).ljust(3) for xx in range(x-14,x+10)))
P,f,b,O,V,A,l=싣기('광8',25,25,15); print('광8'); col(V,A,O,3309,5208,8,16); col(V,A,O,3309,5209,8,16)
P,f,b,O,V,A,l=싣기('광5',10,10,5); print('광5 받침'); [print((x,y,z),KS(V[y-O[1],z-O[2],x-O[0]])) for x in(1100,1101,1102) for y in(43,44) for z in(1236,1237)]
# 못 나오는 7광 틈의 높이
P,f,b,O,V,A,l=싣기('광7',15,20,10)
for z in range(517,524): print('광7 틈',z,[ (y,names(V)[y-O[1],z-O[2],4053-O[0]][:4]) for y in range(-11,10) if TT['air'][V[y-O[1],z-O[2],4053-O[0]]]])
for x,z in((4054,498),(4046,518)): print('광7',x,z); col(V,A,O,x,z,-15,6)
