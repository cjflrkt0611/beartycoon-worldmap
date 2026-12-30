import sys; sys.path.insert(0,'.')
exec(open('검토/공.py',encoding='utf8').read())
a=(1040,1135,1195,1262,28,75); O=(1040,28,1195); V=rdw(*a); BK=Path('../../백업/15-1/36-1_광5r_전/region'); B0=CC.C.load_box(BK,*a)[:V.shape[0],:V.shape[1],:V.shape[2]]
n=names(V); T=높이표()[0]; so=(TT['air']|TT['plant'])[V]
print('막음·난간 자리 (윗높이): x 줄, z1234~1241')
for x in range(1096,1107): print(x,[(z,[n[y-28,z-1195,x-1040][:22] for y in range(42,46)]) for z in range(1235,1239)])
for t,W in(('지금',V),('수정 전',B0)):
    D,E=걸음판(W,O,[(1101,43,1230)],99); N=names(W); lv=N=='lava'
    hit=[k for k in D if lv[int(k[2]),k[0],k[1]] or lv[max(int(k[2])-1,0),k[0],k[1]]]
    # 막음 둘레에서 바로 용암으로
    src=[(k,m) for k,L in E.items() for m in L if m in set(hit) and k not in set(hit)]
    print(t,'닿는 자리',len(D),'용암에 닿는 자리',len(hit),'용암으로 떨어지는 모서리',len(src),[((k[1]+O[0],round(float(k[2])+O[1],1),k[0]+O[2]),(m[1]+O[0],round(float(m[2])+O[1],1),m[0]+O[2])) for k,m in src if abs(k[1]+O[0]-1101)<9][:8])
    st=[k for k in D if abs(k[1]+O[0]-1101)<=3 and 1235<=k[0]+O[2]<=1239]; print('  막음·난간 위 설 자리',[(k[1]+O[0],round(float(k[2])+O[1],2),k[0]+O[2]) for k in st])
print('--- 고쳐 본 셈')
def lavas(W):
    D,E=걸음판(W,O,[(1101,43,1230)],99); N=names(W); lv=N=='lava'; H={k for k in D if lv[int(k[2]),k[0],k[1]] or lv[max(int(k[2])-1,0),k[0],k[1]]}
    return sorted({((k[1]+O[0],round(float(k[2])+O[1],1),k[0]+O[2]),(m[1]+O[0],m[0]+O[2])) for k,L in E.items() for m in L if m in H and k not in H})
s=CC.C.load_box(OLD,*a)[:V.shape[0],:V.shape[1],:V.shape[2]]; print('짓기 전',len(lavas(s)),lavas(s)[:6])
W=V.copy()
for x in(1100,1102): W[44-28,1236-1195,x-1040]=AIR
L=lavas(W); print('막음 옆 기둥 둘을 뺀 뒤',len(L),L[:40])
for x,z in((1096,1236),(1097,1235),(1097,1236)): print((x,z),'짓기 전',[io.REG.names[int(s[y-28,z-1195,x-1040])] for y in range(42,46)])
print('=== 난간에 올라서는 곳')
for t,U in(('지금',V),('기둥 뺀 뒤',W)):
    D,E=걸음판(U,O,[(1101,43,1230)],99); N=names(U); iw=lambda k:N[max(int(np.ceil(k[2]))-2 if k[2]%1 else int(k[2])-1,0),k[0],k[1]].endswith('_wall') and k[2]%1==.5
    r=sorted({((k[1]+O[0],round(float(k[2])+O[1],1),k[0]+O[2]),(m[1]+O[0],round(float(m[2])+O[1],1),m[0]+O[2])) for k,L in E.items() for m in L if iw(m) and not iw(k)}); print(t,len(r),r[:14])
a=(4240,4345,1890,1965,-20,30); O=(4240,-20,1890); V=rdw(*a); A=CC.C.load_box(OLD,*a)[:V.shape[0],:V.shape[1],:V.shape[2]]; so=(TT['air']|TT['plant'])[V]; so0=(TT['air']|TT['plant'])[A]; n=names(V)
f=~so[:,:,4310-4240]&so[:,:,4309-4240]; f0=~so0[:,:,4310-4240]&so0[:,:,4309-4240]
print('X4310 서쪽 면 (위 Y12→-7, 가로 Z1908~1948) #=원래 바위 새로 드러남 o=놓은 블록 .=면 아님, 전부터 드러난 면=x')
for y in range(12,-8,-1): print('%3d'%y,''.join('.' if not f[y+20,z-1890] else 'x' if f0[y+20,z-1890] else '#' if V[y+20,z-1890,70]==A[y+20,z-1890,70] else 'o' for z in range(1908,1949)))
g=~so[:,1910-1890]&so[:,1911-1890]; print('Z1910 남쪽 면 칸',[(x+4240,int(g[:,x].sum())) for x in range(55,80) if g[:,x].any()])
for x,y,z in((4303,-8,1933),(4301,-6,1938),(4310,-6,1938)): print((x,y,z),n[y+20,z-1890,x-4240])
B=rdw(3236,3248,3228,3236,89,91); print('광1 남은 자갈',[(3236+int(x),89,3228+int(z)) for z,x in np.argwhere(names(B)[0]=='gravel')]); B0=CC.C.load_box(OLD,3236,3248,3228,3236,89,91); print(' 짓기 전 자갈',[(3236+int(x),89,3228+int(z)) for z,x in np.argwhere(names(B0)[0]=='gravel')])
print('=== 넷 다 뺀 뒤'); a=(1040,1135,1195,1262,28,75); O=(1040,28,1195); V=rdw(*a); W=V.copy()
for x,y in((1100,44),(1102,44),(1096,43),(1097,43),(1097,44)): W[y-28,1236-1195,x-1040]=AIR
for t,U in(('지금',V),('뺀 뒤',W)):
    D,E=걸음판(U,O,[(1101,43,1230)],99); N=names(U); print(t,'난간(Y44.5↑, X1085~1106) 위 닿는 자리',sum(1 for k in D if k[2]%1==.5 and k[2]+O[1]>=44.5 and 1085<=k[1]+O[0]<=1106 and 1236<=k[0]+O[2]<=1241),'포탈',any(k[1]+O[0]==1112 and k[0]+O[2]==1228 for k in D))
