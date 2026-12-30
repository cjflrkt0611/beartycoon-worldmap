exec(open('검토/공.py',encoding='utf8').read())
a=(4225,4390,1850,2035,-45,75); O=(4225,-45,1850); V=rdw(*a); A=CC.C.load_box(OLD,*a)[:V.shape[0],:V.shape[1],:V.shape[2]]
def m(W):
    n=names(W); P=(n=='dirt_path').any(0); w=(n=='water')[20:60].any(0); return P,w
P0,w0=m(A); P1,w1=m(V); ch=((V!=A)&~np.isin(names(V),['snow'])).any(0)
print('길 지도 X4285~4325: o=길 그대로 x=사라진 길 ,=바뀐 열 ~=물')
for z in range(1890,1990): print(z,''.join('x' if P0[z-1850,x-4225] and not P1[z-1850,x-4225] else 'o' if P1[z-1850,x-4225] else ',' if ch[z-1850,x-4225] else '~' if w1[z-1850,x-4225] else '.' for x in range(4270,4330)))
def st(W,x,y,z): return [io.REG.names[int(W[y+k-O[1],z-O[2],x-O[0]])] for k in(-1,0,1,2)]
print('구덩이 후',[st(V,4309+i,-5,1945+j) for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))]); print('전',[st(A,4309+i,-5,1945+j) for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))])
# 바위에 묻힌 집: 두 집 상자 안 자연 바위와 집 앞·옆이 막힌 정도
n=names(V); nA=names(A)
for z0 in(1919,1937):
    print('집',z0)
    for y in(9,11,13,15,17):
        print(' y',y); 
        for x in range(4303,4316): print('  x',x,' '.join(n[y-O[1],z-O[2],x-O[0]][:11].ljust(11) for z in range(z0-4,z0+5)))
# 드러난 자연 돌의 곧은 수직면(잘린 단면): 바뀐 칸과 맞닿은 원래 바위 면
so=(TT['air']|TT['plant'])[V]; so0=(TT['air']|TT['plant'])[A]; f=[]
for d,s,ax in(('서',1,2),('북',1,1),('남',-1,1)):
    e=~so&np.roll(so,s,ax)&~np.roll(so0,s,ax)&(V==A); f.append((d,int(e.sum()))); q=np.argwhere(e)[:,[2,0,1]]+np.array(O); k=0 if ax==2 else 2
    from collections import Counter
    print('새로 드러난 자연면',d,len(q),'같은 줄에 몰린 것',Counter(q[:,k].tolist()).most_common(5),'Y',q[:,1].min(),q[:,1].max())
