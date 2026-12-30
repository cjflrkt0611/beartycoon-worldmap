"""던7: 다리만 밟고(물 닿지 않고) 바깥→선창→되돌아 나옴, 물→사다리→갑판, 난간 틈"""
exec(open('검토/검3_공.py',encoding='utf8').read())
n=7; O,V,B,ch=싣기(7); w=걸(V,O); nbw=w.nb
dry=lambda k:[(m,d) for m,d in nbw(k) if not (m[2] in w.col(m[0],m[1])[2] and w.wat[int(m[2])-O[1],m[1]-O[2],m[0]-O[0]])]
w.nb=dry
s=w.snap((2914,-1,4568)); print('바닷가 출발',s); a=w.snap((2885,-17,4560))
_,D=w.go(s,3.2); print('마른 길 바깥→문 자리',D.get(a)); p=w.path(a) if a in D else []; print([ (q[0],q[1],float(q[2])) for q in p]); print('최대 낙차',max([w.F.get(q,0) for q in p] or [0]))
_,D2=w.go(a,3.2); print('마른 길 문 자리→바깥',D2.get(s)); p=w.path(s) if s in D2 else []; print('되돌아 최대 낙차',max([w.F.get(q,0) for q in p] or [0]))
w.nb=nbw; L=[(k[2]+O[0],k[0]+O[1],k[1]+O[2]) for k in np.argwhere((names(V)=='ladder')&ch)]; print('사다리',sorted(L,key=lambda q:-q[1])); 
x,_,z=L[0]
for zz in range(z-3,z+4): print(zz,[(y,names(V)[y-O[1],zz-O[2],x-O[0]]) for y in range(-20,-5)])
st=(x,z-1,-19.) ; c=w.col(x,z-1); print('사다리 앞 물칸',sorted(c[2])[-4:]); t=max(c[2]); _,D3=w.go((x,z-1,t),3.2); print('물→갑판(다리 끝 2878,-12,4568)',D3.get(w.snap((2878,-12,4568))),'물→문 자리',D3.get(a)); q=w.path(a); print([(r[0],r[1],float(r[2])) for r in q[:30]])
# 사다리만으로인지: 사다리 뺀 채
w2=걸(V,O); w2.cl[:]=False; _,D4=w2.go((x,z-1,t),3.2); print('사다리 없이도 물에서 문 자리',D4.get(a))
# 다리 위 길 폭·머리 위
for xx in range(2908,2874,-2): print(xx,[ (zz,[float(g) for g in w.col(xx,zz)[1] if -20<g<3]) for zz in range(4565,4572)])
