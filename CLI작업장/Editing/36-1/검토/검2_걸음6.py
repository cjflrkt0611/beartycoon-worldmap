exec(open('검토/공.py',encoding='utf8').read()); from collections import Counter
a=(4225,4390,1850,2035,-45,75); O=(4225,-45,1850); V=rdw(*a); A=CC.C.load_box(OLD,*a)[:V.shape[0],:V.shape[1],:V.shape[2]]; ch=V!=A; nm=names(V); so=TT['air']|TT['plant']
# 폭포 굴 앞 설 자리
def st(x,z,y0,y1): 
    c=V[:,z-O[2],x-O[0]]; return [y for y in range(y0,y1) if so[c[y-O[1]]] and so[c[y+1-O[1]]] and not so[c[y-1-O[1]]]]
for x,z in((4314,1978),(4308,1978),(4300,1978),(4290,1978),(4285,1935),(4270,1928),(4250,1928)): print((x,z),'설 높이',st(x,z,-40,40),[nm[y-1-O[1],z-O[2],x-O[0]] for y in st(x,z,-40,40)])
G=(4312,-7,1928)
def near(D,x,y,z): return sorted((D[k],round(float(k[2])+O[1],1)) for k in D if k[0]==z-O[2] and k[1]==x-O[0] and abs(k[2]+O[1]-y)<=1.6)
for nme,s in(('폭포굴',(4314,st(4314,1978,-12,0)[0] if st(4314,1978,-12,0) else -6,1978)),('서쪽 들',(4250,st(4250,1928,-40,40)[-1],1928))):
    D,E=걸음판(V,O,[s],3); print(nme,s,'닿는 자리',len(D),'포탈',near(D,*G),'굴 안',near(D,4316,-7,1928))
    gk=[k for k in D if k[0]==1928-O[2] and k[1]==4312-O[0] and abs(k[2]+O[1]+7)<1]
    B=역(E,gk); s0=[k for k in D if D[k]==0]
    R_={}; D9,E9=걸음판(V,O,[G],3); print('  포탈→출발',near(D9,*s),'  포탈에서 닿는 칸',len(D9))
D0,_=걸음판(A,O,[(4250,st(4250,1928,-40,40)[-1],1928)],3); D1,_=걸음판(V,O,[(4250,st(4250,1928,-40,40)[-1],1928)],3)
nr=ND.binary_dilation(ch.any(0),iterations=2); l=[k for k in D0 if k not in D1 and not nr[k[0],k[1]]]; print('끊긴 자리(둘레 2칸 밖)',len(l),[(k[1]+O[0],round(float(k[2])+O[1],1),k[0]+O[2]) for k in l[:8]])
print('폭포 굴 전후 걸음',near(D0,4314,-6,1978),near(D1,4314,-6,1978))
# 함정
D2,E2=걸음판(V,O,[G],99); ed=lambda k:k[0]<2 or k[1]<2 or k[0]>V.shape[1]-3 or k[1]>V.shape[2]-3; B=역(E2,[k for k in D2 if ed(k) or D2[k]==0]); tr=[k for k in D2 if k not in B]; tn=[k for k in tr if ND.binary_dilation(ch,iterations=2)[min(int(k[2]),V.shape[0]-1),k[0],k[1]]]; print('못 나오는 자리',len(tr),'바뀐 곳 둘레',len(tn),[(k[1]+O[0],round(float(k[2])+O[1],1),k[0]+O[2]) for k in tn[:12]])
# 흙길·물
c=ch&(np.isin(names(A),['dirt_path','cobblestone','mossy_cobblestone'])); q=np.argwhere(c); print('사라진 길 블록',len(q),q.min(0)[[2,0,1]]+O,q.max(0)[[2,0,1]]+O); pt=np.argwhere(np.isin(nm,['dirt_path'])); pt=pt[:,[2,0,1]]+np.array(O); print('남은 dirt_path',len(pt)); d=np.array([np.hypot(p[0]-4310,p[2]-1928) for p in pt]); print(' 가까운 것',[pt[i].tolist() for i in np.argsort(d)[:25]])
A_=names(A); 
for x in(4300,4304,4308): print('전 단면 x',x,[(z,[(y+O[1],A_[y,z-O[2],x-O[0]]) for y in np.nonzero(A_[:,z-O[2],x-O[0]]=='dirt_path')[0]]) for z in range(1905,1960) if (A_[:,z-O[2],x-O[0]]=='dirt_path').any()])
w=np.argwhere(nm=='water')[:,[2,0,1]]+np.array(O); cc=np.argwhere(ch&~np.isin(nm,['snow'])&~np.isin(A_,['snow','grass_block','dirt']))[:,[2,0,1]]+np.array(O); 
from scipy.spatial import cKDTree
if len(w): dd,i=cKDTree(w).query(cc); j=dd.argmin(); print('바뀐 칸과 물 가장 가까움',dd.min(),cc[j],w[i[j]])
print('바뀐 칸과 폭포 굴(4314,-6,1978) 거리',np.linalg.norm(cc-np.array((4314,-6,1978)),axis=1).min())
# 드러난 흙
f=np.isin(nm,['dirt','coarse_dirt'])&ND.binary_dilation(ch,iterations=1); e=np.zeros_like(f)
for s_,ax in((1,1),(-1,1),(1,2),(-1,2)): e|=np.roll(so[V],s_,ax)
print('흙 옆면',[(int(x)+O[0],int(y)+O[1],int(z)+O[2],nm[y,z,x]) for y,z,x in np.argwhere(f&e)])
# 잘린 단면: 마당 둘레 바뀐 열에서 새로 드러난 곧은 수직면
h=lambda W:np.array([[max([y for y in range(W.shape[0]) if not so[W[y,z,x]] and not io.REG.names[W[y,z,x]].endswith(('_leaves','_log'))]+[0]) for x in range(60,105)] for z in range(50,105)])+O[1]
H0,H1=h(A),h(V); print('윗면 높이(후) X4285~4329 가로, Z1900~1954 세로'); 
for i in range(0,55,2): print(1900+i,' '.join('%3d'%v for v in H1[i][::2]),' || ',' '.join('%3d'%v for v in H0[i][::2]))
