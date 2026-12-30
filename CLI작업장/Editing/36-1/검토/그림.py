import sys; _n=sys.argv[1]; exec(open('검토/공.py',encoding='utf8').read())
P,f,b,O,V,A,l=싣기(_n); air=(TT['air']|TT['plant'])[V]
def E(u,h,v,lift=True):
    x,y,z=l.w(u,h,v); 
    if lift:
        i,j=int(z)-O[2],int(x)-O[0]
        if 0<=i<V.shape[1] and 0<=j<V.shape[2]:
            while y-O[1]<V.shape[0]-2 and not(air[int(y)-O[1],i,j] and air[int(y)-O[1]-1,i,j]): y+=1
    return (float(x),float(y),float(z))
g=lambda t,e,k,fv:(t+str(tuple(int(c) for c in E(*e))),E(*e),tuple(map(float,l.w(*k))),fv)
S=(840,540)
L1=[g('정면 ',(0,3,-24),(0,8,0),80),g('왼쪽 비스듬히 ',(-19,4,-17),(1,6,0),76),g('오른쪽 비스듬히 ',(19,4,-17),(-1,6,0),76),g('안에서 밖 ',(0,2,8),(0,3,-10),90)]
L2=[g('뒤 위 ',(4,34,36),(0,6,0),70),g('위 ',(-3,52,-16),(0,2,-2),66),g('왼옆 ',(-36,16,-4),(0,7,-2),66),g('오른옆 ',(36,16,-4),(0,7,-2),66)]
찍기(V,O,L1,f'검_{_n}_가.jpg',cols=2,size=S); 찍기(V,O,L2,f'검_{_n}_나.jpg',cols=2,size=S)
