from 도구 import *
b=(1335,1480,2690,2815,-30,40); V=rdw(*b); O=(b[0],b[4],b[2]); C=V.copy(); C[names(V)=='cave_air']=AIR
k=[y for y in range(1,60) if C[y,2776-O[2],1410-O[0]]==AIR and C[y-1,2776-O[2],1410-O[0]]!=AIR and y+O[1]>-12][0]; D,_=walk(C,(k,2776-O[2],1410-O[0]))
W=D>=0
def show(x0,x1,z0,z1):
    print('     '+''.join(str(x%10) for x in range(x0,x1)),x0)
    for z in range(z0,z1):
        s=''
        for x in range(x0,x1):
            c=W[:,z-O[2],x-O[0]]; ys=np.nonzero(c)[0]; s+=chr(ord('a')+int(-(ys[0]+O[1]))) if len(ys) and ys[0]+O[1]<0 else ('0' if len(ys) else '#')
        print(z,s)
show(1355,1385,2710,2766); print(); show(1336,1385,2766,2800)
eyes(V,O,[('북문 굴 안에서 마을',(1367.5,-5,2722),(1367,-6,2746),75),('마을에서 굴',(1372,-5,2756),(1367,-5,2742),75),('서문',(1343,-6,2792),(1360,-8,2784),80),('개울 옆 집',(1366,-6,2765),(1354,-7,2760),80)],'_굴문.png')
