from g10_세부 import *
Gd=lambda A:ground(A)-64
g1,g0=Gd(V),Gd(O)
print('돌바늘 받침: 둘레 땅높이(5칸 밖)와 밑동 y -15..-13, 새김단 -12..-11')
for k in range(4):
    for sg in(1,-1):
        L=[]; 
        for du in range(-5,6):
            for dw in range(-5,6):
                if max(abs(du),abs(dw))==4: x,z=rot(k,sg*43+du,158+dw); L.append(int(g1[z+250,x+250]))
        x,z=rot(k,sg*43,158); print(SN[k],(x,z),'둘레 땅',min(L),max(L),Counter(L).most_common(4))
print('큰 곰 받침 앞(w154) 땅과 받침 밑')
for k in range(4):
    for sg in(1,-1):
        L=[int(g1[rot(k,sg*27+d,154)[1]+250,rot(k,sg*27+d,154)[0]+250]) for d in range(-9,10)]; b=[]
        for d in(-9,0,9):
            x,z=rot(k,sg*27+d,153); y=5
            while not a[y+64,z+250,x+250]: 
                y-=1
                if y<-40: break
            b.append(y+1)
        print(SN[k],sg,'앞 땅',L,'받침 가장 아래',b)
# 앞마당에서 없앤 옛 돌바늘 자리 구덩이 깊이
for k in range(4):
    for sg in(1,-1):
        A=[];Bf=[];RM=[]
        for u in range(12,23):
            for w in range(154,162):
                x,z=rot(k,sg*u,w); A.append(int(g1[z+250,x+250])); Bf.append(int(g0[z+250,x+250]))
        for u in range(11,24):
            for w in range(153,163):
                if u in(11,23) or w==162: x,z=rot(k,sg*u,w); RM.append(int(g1[z+250,x+250]))
        x0,z0=rot(k,sg*12,154); x1,z1=rot(k,sg*22,161); print('구덩이',SN[k],'세계 x',sorted((x0+4968,x1+4968)),'z',sorted((z0+3493,z1+3493)),'바닥',Counter(A).most_common(2),'가장자리',min(RM),max(RM),'전',Counter(Bf).most_common(4), '바닥재',Counter(NM[V[int(g1[rot(k,sg*u,w)[1]+250,rot(k,sg*u,w)[0]+250])+64,rot(k,sg*u,w)[1]+250,rot(k,sg*u,w)[0]+250]] for u in range(12,23) for w in range(154,162)).most_common(3))
