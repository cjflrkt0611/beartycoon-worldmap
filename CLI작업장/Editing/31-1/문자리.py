"""고목으로 들어가는 입구(폭포 뒤 틈)의 바닥·천장 단면"""
import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('_자리.npz'); X0,Y0,Z0=O; N=Nm(V); T=C.tables(); so=~(T['air'][V]|T['fluid'][V]|T['plant'][V]|T['tree'][V]); wa=N.isin(['water']); print(O,V.shape)
for z in range(2784,2862,4):
    r=[]
    for x in range(1240,1400,8):
        c=so[:,z-Z0,x-X0]; w=wa[:,z-Z0,x-X0]
        k=[y for y in range(-34,40) if c[y-Y0] and not c[y+1-Y0:y+4-Y0].any()]; f=k[0] if k else None
        up=None
        if f is not None:
            u=np.nonzero(c[f+1-Y0:])[0]; up=f+1+int(u[0]) if len(u) else 99
        ws=np.nonzero(w[:40-Y0])[0]; r.append(f"{f}/{'~' if up==99 else up}{'w'+str(int(ws.max())+Y0) if len(ws) else ''}")
    print(z,r)
print('x',list(range(1240,1400,8)))
