"""던8: 밖→방. 여닫는 것(나무 다락문·울타리문) 연 셈, 대각선·한~세 칸 건너뛰기까지 넣은 셈. 짓기 전 상태로도"""
exec(open('검토/검3_공.py',encoding='utf8').read())
b=(1600,1920,4620,4960,-30,110); V=rdw(*b); O=(b[0],b[4],b[2]); z=np.load('합_던8.npz'); c=z['c']-np.array(O); B=V.copy()
def rid(k): k=str(k).replace('minecraft:',''); nm,_,p=k.partition('['); return io.REG.get(nm,**dict(q.split('=') for q in p[:-1].split(',') if '=' in q)) if p else io.REG.get(nm)
B[c[:,1],c[:,2],c[:,0]]=np.array([rid(k) for k in z['keys']])[z['b']]
def run(V,name,openq,diag,jump):
    w=걸(V,O); N=w.N
    if openq: m=np.char.endswith(N,'_trapdoor')&~np.char.startswith(N,'iron')|np.char.endswith(N,'_fence_gate'); w.lo=w.lo.copy(); w.hi=w.hi.copy(); w.lo[m]=0; w.hi[m]=0; w.cl|=np.char.endswith(N,'_trapdoor')&np.roll(N=='ladder',1,0)
    old=w.nb
    def nb(k):
        out=old(k); x,z_,f=k; c0=w.col(x,z_)
        if diag:
            for dx in(1,-1):
                for dz in(1,-1):
                    d=w.col(x+dx,z_+dz); e1,e2=w.col(x+dx,z_),w.col(x,z_+dz)
                    if None in(d,e1,e2): continue
                    for g in d[1]:
                        if -3.5<=g-f<=1.2 and all(w.free(q,max(f,g)+.01,max(f,g)+1.8) for q in(c0,d,e1,e2)): out.append(((x+dx,z_+dz,g),max(0,f-g)))
        if jump and f in c0[1]:
            for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
                for r in(2,3,4):
                    cs=[w.col(x+dx*i,z_+dz*i) for i in range(1,r+1)]
                    if any(q is None for q in cs): break
                    if not all(w.free(q,f+.3 if i==len(cs)-1 else f+.01,f+3.0) for i,q in enumerate(cs[:-1])) or not w.free(c0,f+.01,f+3.0): break
                    for g in cs[-1][1]:
                        if (-3.5<=g-f<=(1.1 if r<=3 else .1)) and w.free(cs[-1],g,f+3.0): out.append(((x+dx*r,z_+dz*r,g),max(0,f-g)))
        return out
    w.nb=nb; a=w.snap((1731,63,4847)) if name=='지금' else w.snap((1736,63,4847)); s,E=w.go((1760,-9,4937),3.5,900000); print(name,'여닫이',openq,'대각',diag,'건너뛰기',jump,'밖에서 닿는 칸',len(E),'문 자리',E.get(a),flush=True)
    if a in E: p=w.path(a); print('  ',[(k[0],k[1],float(k[2])) for k in p[::max(1,len(p)//14)]])
mode=int(sys.argv[1]); cf=[(1,0,0),(1,1,0),(1,1,1)][mode]; run(V,'지금',*cf); run(B,'짓기 전',*cf)
