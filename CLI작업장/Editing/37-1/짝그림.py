import sys; sys.path.insert(0,'.'); from 장면39 import *; import math
def two(k):
    from 자리39 import body; from 새자리 import 짝; W={u:g for g in G for u in g['사람']}; a=짝[k][0]; Bs=[]; ft=[]; ps=[]; top=0
    for u in(a,k):
        q=W[u]['사람'][u]; b,sc,_=body(u); y=q[1]-(b.meta.get('seat',0)*.9375/16*sc if q[5] else 0); Bs+=b.world(q[0],y,q[2],q[3],sc); ft.append((q[0],y,q[2],.5*sc)); ps.append(q[:4]); top=max(top,b.height()*.9375/16*sc)
    for u in(a,k):
        for p in W[u]['소품']: Bs+=prop(p)
    c=np.mean([p[:3] for p in ps],0); t=math.atan2(*np.mean([(math.sin(math.radians(p[3])),math.cos(math.radians(p[3]))) for p in ps],0)) if a!='cheombeong' else 0; v=(c[0]-5*math.sin(t),c[1]+(1.62 if a!='cheombeong' else 1.2),c[2]+5*math.cos(t)); x,y,z=map(int,c); b=(x-44,x+44,z-44,z+44,max(-64,y-14),y+34); V=rdw(*b)
    return draw(V,(b[0],b[4],b[2]),Bs,v,(c[0],c[1]+top*.5,c[2]),68,(W0,H0),title=f"{M[a]['이름']} · {M[k]['이름']} ({W[k]['마을']})",feet=ft,ss=1)
if __name__=='__main__':
    from 새자리 import 짝
    with Pool(6) as p: R=p.map(two,list(짝))
    I=Image.new('RGB',(W0*4,H0*3)); [I.paste(m,(W0*(i%4),H0*(i//4))) for i,m in enumerate(R)]; I.save(sys.argv[1])
