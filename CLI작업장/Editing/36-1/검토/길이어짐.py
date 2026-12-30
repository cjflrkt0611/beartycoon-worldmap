import sys; _n=sys.argv[1]; exec(open('검토/공.py',encoding='utf8').read())
START={'광1':(3234,90,3225),'광3':(1140,-8,2492),'광4':(4984,-5,2895),'광5':(1050,41,1240),'광6':(5008,24,2010),'광7':(4030,-14,500),'광8':(3335,-13,5215),'광9':(1895,-10,4470),'광10':(2861,3,1335)}
P,f,b,O,V,A,l=싣기(_n); ch=V!=A; NV=names(V)
D1,E1=걸음판(V,O,[START[_n]],3); D0,E0=걸음판(A,O,[START[_n]],3); H,Z,X=V.shape
ed=lambda k:k[0]<1 or k[1]<1 or k[0]>Z-2 or k[1]>X-2
a={k for k in D0 if ed(k)}; c={k for k in D1 if ed(k)}; print('==',_n,'상자 가장자리에 닿는 자리 전',len(a),'후',len(c),'잃음',len(a-c))
w=lambda k:(k[1]+O[0],round(float(k[2])+O[1],1),k[0]+O[2])
nr=ch.any(0); nr2=ND.binary_dilation(nr,iterations=1); lost=[k for k in D0 if k not in D1 and not nr2[k[0],k[1]]]; print(' 바뀐 열에서 1칸 넘게 떨어졌는데 못 가게 된 자리',len(lost),[w(k) for k in lost[:6]])
# 걸음 최단 길이 변화
com=[k for k in D0 if k in D1 and k in a]; d=[D1[k]-D0[k] for k in com]; print(' 가장자리까지 걸음 수 변화 최대',max(d) if d else None)
# 걸어서 닿는 새 자리에서 발 디딤이 3칸 넘게 뚝 떨어지는 가장자리(바뀐 칸 위)
D2,E2=걸음판(V,O,[START[_n]],99); big=[]
for k,L in E2.items():
    if k in D1 and ch[max(int(np.ceil(k[2]))-1,0),k[0],k[1]]:
        m=max([k[2]-q[2] for q in L]+[0]); 
        if m>5: big.append((round(float(m),1),w(k)))
print(' 새 바닥에서 5칸 넘게 떨어지는 가장자리',len(big),sorted(big,reverse=True)[:6])
