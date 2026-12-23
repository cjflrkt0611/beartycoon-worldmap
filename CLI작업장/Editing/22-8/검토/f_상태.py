"""창 앞 막힘·문 앞, 난간/철창/계단 이음 상태, 매단 등 받침, 뜬 새 블록, 바닥 구멍 메움, 쌍둥이 대조."""
import sys; from lib import *
FULL=lambda i:boxes(i)==((0,0,0,1,1,1),)
OPQ={'north':'south','south':'north','east':'west','west':'east'}
def sturdy(w,x,y,z,f):
    """이웃 블록의 f 쪽 면이 꽉 찼나"""
    i=w.i(x,y,z); n=io.REG.names[i]; p=io.REG.props[i]
    if n.endswith('_leaves') or 'shulker' in n or n in('barrier','pumpkin','carved_pumpkin','melon','jack_o_lantern'): return False
    if FULL(i): return True
    if n.endswith('_stairs'):
        return p['facing']==f and p.get('shape','straight') in('straight','inner_left','inner_right') or p.get('shape')in('inner_left','inner_right') and {'inner_left':{'north':'west','west':'south','south':'east','east':'north'},'inner_right':{'north':'east','east':'south','south':'west','west':'north'}}[p['shape']][p['facing']]==f
    return False
def conn(w,x,y,z,d):
    i=w.i(x,y,z); n=io.REG.names[i]; dx,dz=DV[d]; m=w.n(x+dx,y,z+dz); q=w.p(x+dx,y,z+dz); s=sturdy(w,x+dx,y,z+dz,OPQ[d])
    gate=m.endswith('fence_gate') and (q['facing'] in('north','south'))==(d in('east','west'))
    if n.endswith('_fence'): return s or gate or m.endswith('_fence') and (n=='nether_brick_fence')==(m=='nether_brick_fence')
    return s or m.endswith(('_pane','bars','_wall'))
def shape(w,x,y,z):
    p=w.p(x,y,z); f=p['facing']; dx,dz=DV[f]
    st=lambda a,c:(w.n(a,y,c).endswith('_stairs') and w.p(a,y,c)['half']==p['half'])
    axis=lambda q:q in('north','south'); ccw={'north':'west','west':'south','south':'east','east':'north'}
    def can(d): a,c=x+DV[d][0],z+DV[d][1]; return not(st(a,c) and w.p(a,y,c)['facing']==f)
    if st(x+dx,z+dz):
        g=w.p(x+dx,y,z+dz)['facing']
        if axis(g)!=axis(f) and can(OPQ[g]): return 'outer_left' if g==ccw[f] else 'outer_right'
    if st(x-dx,z-dz):
        g=w.p(x-dx,y,z-dz)['facing']
        if axis(g)!=axis(f) and can(g): return 'inner_left' if g==ccw[f] else 'inner_right'
    return 'straight'
if __name__=='__main__':
    for no in NOS:
        b=E[no]['box']; A,B=World(no,'전'),World(no,'후'); ch=[q for q in LIST if b['x1']<=q[0]<=b['x2'] and b['z1']<=q[2]<=b['z2']]; cs={q[:3] for q in ch}; print('##',no,NAMES[no],len(ch))
        near={(x+a,y+c,z+d) for x,y,z in cs for a,c,d in((0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))}
        for x,y,z in sorted(near):
            n=B.n(x,y,z); p=B.p(x,y,z); new=(x,y,z) in cs
            if n.endswith(('_fence','_pane','bars')) and 'north' in p:
                bad=[d for d in DV if (p[d]=='true')!=bool(conn(B,x,y,z,d))]; was=[] if new else [d for d in DV if (p[d]=='true')!=bool(conn(A,x,y,z,d))]
                if bad and bad!=was: print('  이음 다름',(x,y,z),n,'새것' if new else '옛것',[(d,'지금',p[d],'이웃',B.k(x+DV[d][0],y,z+DV[d][1])) for d in bad])
                if new and n.endswith('_fence') and B.n(x,y-1,z).endswith('air'): print('  난간 밑 빈칸',(x,y,z))
            if n.endswith('_stairs'):
                s=shape(B,x,y,z)
                if s!=p['shape'] and (new or shape(A,x,y,z)==p['shape']): print('  계단 모양 다름',(x,y,z),'지금',p['shape'],'맞는 값',s,p['facing'],'새것' if new else '옛것')
            if n.endswith('lantern') and n!='sea_lantern':
                h=p.get('hanging')=='true'; m=B.n(x,y+(1 if h else -1),z)
                if m.endswith('air') or n.endswith('stairs'): print('  등 받침 없음',(x,y,z),p,m)
            if n in('ladder',) or 'wall_' in n and p.get('facing'):
                dx,dz=DV[p['facing']]; 
                if not sturdy(B,x-dx,y,z-dz,p['facing']): print('  벽 붙이 받침 없음',(x,y,z),B.k(x,y,z),B.k(x-dx,y,z-dz))
            if (n.endswith(('carpet','_door','torch','candle','rail','pressure_plate')) or n.startswith('potted') or n=='flower_pot') and 'wall' not in n and (x,y-1,z) in cs and B.n(x,y-1,z).endswith('air'): print('  밑 받침 없음',(x,y,z),n)
            if new and n!='air' and not n.endswith('air') and all(B.n(x+a,y+c,z+d).endswith('air') for a,c,d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))): print('  뜬 새 블록',(x,y,z),n)
        # 창 앞
        for x,y,z in sorted(cs):
            n=B.n(x,y,z)
            if n.endswith('air'): continue
            for d,(dx,dz) in DV.items():
                m=B.n(x+dx,y,z+dz)
                if 'glass' in m or m.endswith('bars') and (x+dx,y,z+dz) not in cs: 
                    c=A.n(x,y,z); print('  창 앞',(x,y,z),c,'→',n,'창',(x+dx,y,z+dz),m)
            for dx in(-1,0,1):
                for dz in(-1,0,1):
                    for dy in(-1,0,1):
                        if abs(dx)+abs(dz)==1 and B.n(x+dx,y+dy,z+dz).endswith('_door') and dy==0: print('  문 바로 앞 새 블록',(x,y,z),n,'문',(x+dx,y,z+dz),B.p(x+dx,y,z+dz)['facing'])
        gone=[q for q in ch if not q[3].split('[')[0].endswith(('air','ladder'))]
        c=collections.Counter((q[3].split('[')[0][10:],q[4].split('[')[0][10:]) for q in gone); print('  바뀐 원래 블록',dict(c))
        # 새 난간이 문·통로 폭
    # 쌍둥이
    from itertools import product
    D=['north','east','south','west']
    def turn(p,k): return ','.join(sorted(f'{D[(D.index(a)+k)%4] if a in D else a}={D[(D.index(v)+k)%4] if v in D else ({"x":"z","z":"x"}.get(v,v) if a=="axis" and k%2 else v)}' for a,v in (t.split('=') for t in p.split(','))))
    def st(s,k): return s if '[' not in s else s.split('[')[0]+'['+turn(s.split('[')[1][:-1],k)+']'
    for a,c in((5,10),(23,141),(142,143)):
        ba,bc=E[a]['box'],E[c]['box']; la=[q for q in LIST if ba['x1']<=q[0]<=ba['x2'] and ba['z1']<=q[2]<=ba['z2']]; lc={(q[0]-bc['x1'],q[1]-bc['y1'],q[2]-bc['z1']):q[3:] for q in LIST if bc['x1']<=q[0]<=bc['x2'] and bc['z1']<=q[2]<=bc['z2']}
        best=None
        for k in range(4):
            r={}
            for x,y,z,p,q in la:
                X,Zz,WX,WZ=x-ba['x1'],z-ba['z1'],ba['x2']-ba['x1']+1,ba['z2']-ba['z1']+1
                for _ in range(k): X,Zz,WX,WZ=WZ-1-Zz,X,WZ,WX
                r[X,y-ba['y1'],Zz]=(st(p,k),st(q,k))
            ns=lambda t:tuple(st(s,0) for s in t); df=[(t,r.get(t),lc.get(t)) for t in set(r)|set(lc) if ns(r.get(t,('','')))!=ns(lc.get(t,('','')))]
            if best is None or len(df)<best[0]: best=(len(df),k,df[:6])
        print('쌍둥이',a,c,'다른 칸',best)
