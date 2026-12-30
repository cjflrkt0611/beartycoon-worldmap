"""집·무덤 바깥 하늘 트인 데서 문 자리까지(넓은 상자), 되돌아 나오기까지. 인자: 던 번호"""
exec(open('검토/검3_공.py',encoding='utf8').read())
BOX={1:(3300,3560,3040,3300,40,140),3:(4860,5080,3385,3640,-10,60),8:(1690,1840,4770,4950,-20,95),7:(2850,2990,4530,4620,-30,50)}
OUT={3:(4968,26,3619),8:(1760,-9,4937)}
n=int(sys.argv[1]); b=BOX[n]; V=rdw(*b); O=(b[0],b[4],b[2]); w=걸(V,O); P=SITE[n][0]; a,D=w.go(P,3.5); print('던',n,'문 자리에서 닿는 칸',len(D),'상자 끝',len(끝칸(D,O,V.shape)))
so=~(TT['air']|TT['plant'])[V]; hm=np.where(so.any(0),V.shape[0]-1-np.argmax(so[::-1],0),0)+O[1]
sky=[k for k in D if k[2]>=hm[k[1]-O[2],k[0]-O[0]]+.5]; print('하늘 트인 칸',len(sky)); 
s=w.snap(OUT[n]) if n in OUT else (max((k for k in 끝칸(D,O,V.shape) if k in set(sky)),key=lambda k:-D[k]) if any(k in set(sky) for k in 끝칸(D,O,V.shape)) else min(sky,key=D.get) if sky else max(D,key=D.get)); print('바깥 자리',s,'거기까지(나가기)',D.get(s))
_,E=w.go(s,3.5); print('들어오기',E.get(a)); 
if a in E:
    p=w.path(a); print('물·사다리 칸',sum(k[2] in w.col(k[0],k[1])[2] for k in p),'최대 낙차',max(float(w.F.get(k,0)) for k in p),[(k[0],k[1],float(k[2])) for k in p[::max(1,len(p)//12)]])
if n==7:
    old=w.nb; w.nb=lambda k:[(m,d) for m,d in old(k) if not(m[2] in w.col(m[0],m[1])[2] and w.wat[int(m[2])-O[1],m[1]-O[2],m[0]-O[0]])]; e=[k for k in w.go(P,3.5)[1]]; e=[k for k in e if k[0]>=2985]; print('물 안 닿고 동쪽 뭍 끝까지',len(e)); 
    if e: s=e[0]; _,E=w.go(s,3.5); p=w.path(a); print('뭍→문 자리',E.get(a),'최대 낙차',max(float(w.F.get(k,0)) for k in p),[(k[0],k[1],float(k[2])) for k in p[:60:5]])
