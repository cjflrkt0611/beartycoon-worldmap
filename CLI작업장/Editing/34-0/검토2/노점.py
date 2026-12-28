from 공 import *
b=(3066,3170,3168,3272,80,130); V=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; n=names(V); T=TT; so=~(T['air']|T['plant']|T['fluid']|T['tree'])[V]
l,_=ND.label(so); 
for (x,y,z) in((3140,92,3185),(3082,92,3190),(3128,91,3253),(3116,91,3249),(3139,95,3180),(3110,93,3177),(3109,93,3178)):
    j=None
    for q in np.argwhere(so[y-Y0:y+4-Y0,z-1-Z0:z+3-Z0,x-1-X0:x+3-X0]): 
        i=tuple(q+np.array([y-Y0,z-1-Z0,x-1-X0])); 
        if l[i]!=l[2,l.shape[1]//2,l.shape[2]//2] and (l==l[i]).sum()<100: j=l[i]; break
    if j is None: print((x,y,z),'없음'); continue
    m=l==j; q=np.argwhere(m); lo,hi=q.min(0),q.max(0); r=ND.binary_dilation(m,np.ones((3,3,3)))&~m&~T['air'][V]; dn=np.zeros_like(m); dn[:-1]=m[1:]; print((x,y,z),int(m.sum()),'범위 x',lo[2]+X0,hi[2]+X0,'y',lo[0]+Y0,hi[0]+Y0,'z',lo[1]+Z0,hi[1]+Z0,'닿은 이웃(모서리 포함)',collections.Counter(n[r].tolist()).most_common(5),'바로 밑',collections.Counter(n[dn&~m].tolist()).most_common(4))
    s=np.s_[lo[0]-3:hi[0]+1]; print('    아래 층들',[(int(y_+Y0),dict(collections.Counter(n[y_,lo[1]-1:hi[1]+2,lo[2]-1:hi[2]+2].ravel().tolist()).most_common(5))) for y_ in range(lo[0]-2,lo[0]+1)])
eyes(V,O,[('노점 3140,92,3185',(3134,92,3194),(3143,93,3187),75),('노점 3082,92,3190',(3093,92,3199),(3084,93,3192),75),('노점 3116~3130,91,3249~',(3122,92,3240),(3123,92,3253),80),('노점 3094~3100,92,3253',(3106,92,3247),(3097,92,3255),75),('3109,93,3178 울타리',(3115,95,3186),(3110,93,3178),65),('노점 3139,95,3180',(3133,94,3188),(3141,96,3182),70)],'검토2_마지막_노점.png',size=(640,420),cols=3)
