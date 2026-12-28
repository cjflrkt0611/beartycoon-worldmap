from 자동 import *
def go(tag,x0,x1,z0,z1,y0,y1):
    V,A,ch,I,aa=two(tag,x0,x1,z0,z1,y0,y1); O=(x0,y0,z0); nm=LN(V); 
    f=lambda W:(LN(W)=='water')&np.array([io.REG.props[i].get('level','0')=='0' for i in range(len(io.REG.names))]+[False])[W]
    def lk(W):
        s=f(W); op=TT['air'][W]|(TT['plant'][W]&~LN(W).isin(['seagrass','kelp','kelp_plant','tall_seagrass','lily_pad'])); r=np.zeros_like(s); r[:,1:]|=s[:,:-1]; r[:,:-1]|=s[:,1:]; r[:,:,1:]|=s[:,:,:-1]; r[:,:,:-1]|=s[:,:,1:]; r[:-1]|=s[1:]; return r&op
    n=lk(V); o=lk(A); q=np.argwhere(n&~o); print(tag,(x0,z0),'고인 물(근원) 옆 빈칸 새것',len(q),[(P3(p,O),nm[tuple(p)],bool(ch[tuple(p)])) for p in q[:20]],'전부터',int((n&o).sum()))
    return V,A,ch,O
if __name__=='__main__':
    V,A,ch,O=go('바람벽',4290,4350,1935,1990,-20,90)
    V,A,ch,O=go('바람벽',5100,5180,2320,2410,60,180)
    t=np.vectorize(lambda i:{'air':'.','cave_air':'.','water':'~'}.get(io.REG.names[i],'#'))
    for y in(130,131,132):
        print('y',y,'지금 x5124~5154 / z2344~2388'); 
        for z in range(2344,2388): print(z,''.join(t(V[y-60,z-2320,24:56])),' 전 ',''.join(t(A[y-60,z-2320,24:56])))
    d=(V!=A)&((TT['air'][V])); 
