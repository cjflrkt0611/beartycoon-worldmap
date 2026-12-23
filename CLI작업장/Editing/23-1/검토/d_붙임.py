"""덧창·창턱·화분 짝, 뒤 빈 곳, 창 가림, 실내 붙음, 남은 옛 재료, 겉 재료가 실내에만 보이는 곳, 모양 바뀐 칸(새 틈), 불 옆 타는 재료"""
from cm import *; from scipy import ndimage as ND
FULL=lambda i:boxes(i)==((0,0,0,1,1,1),)
def lab(w):
    nm=io.REG.names; solid=np.array([not(n.endswith('air') or C.PLANT(n) or n.endswith(('torch','lantern','_sign','carpet','_banner','button','chain','_trapdoor','_pot')) or n.startswith('potted') or 'leaves' in n) for n in nm])[w.V]
    l,k=ND.label(~solid); return l,l==l[-1,0,0],solid      # 바깥 = 하늘과 면으로 이어진 빈칸(문·창·계단 막힘)
def main(no):
    A,B=World(no,'전'),World(no,'후'); b=E[no]['box']; ch=[q for q in LIST if b['x1']-4<=q[0]<=b['x2']+4 and b['z1']-4<=q[2]<=b['z2']+4]; o=B.o; print('##',no,NAMES[no],b)
    l,out,solid=lab(A); at=lambda a,x,y,z:a[y-o[1],z-o[2],x-o[0]]
    n0=lambda s:s.split('[')[0][10:]; cnt=collections.defaultdict(list)
    N6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
    for x,y,z,p,q in ch:
        pn,qn=n0(p),n0(q); c=(x,y,z)
        if not pn.endswith('air') and boxes(A.i(*c))!=boxes(B.i(*c)): cnt['모양 바뀜 '+pn+'→'+qn].append(c)
        if pn.endswith('air'):
            if not at(out,*c): cnt['바깥이 아닌 빈칸에 붙임(실내?) '+qn].append(c)
        if qn.endswith('_trapdoor'):
            f=B.p(*c); dx,dz=DV[f['facing']]; bk=(x-dx,y,z-dz); m=B.n(*bk)
            if f['open']=='true':
                if m.endswith('air'): cnt['덧창 뒤 빈칸'].append(c)
                elif 'glass' in m: cnt['덧창이 유리 앞'].append(c)
                elif not FULL(B.i(*bk)): cnt['덧창 뒤 꽉 안 찬 블록 '+m].append(c)
                tx,tz=(1,0) if dz else (0,1); s=[('glass' in B.n(bk[0]+g*tx,y,bk[2]+g*tz)) for g in(-1,1)]
                if not any(s): cnt['덧창 옆에 창 없음'].append(c)
                fr=B.n(x+dx,y,z+dz)
                if not fr.endswith('air') and not C.PLANT(fr): cnt['덧창 앞이 막힘 '+fr].append(c)
            else:
                if 'glass' in m: cnt['창턱이 유리 앞'].append(c)
                elif m.endswith('air'): cnt['창턱 뒤 빈칸'].append(c)
                if 'glass' not in B.n(bk[0],y+1,bk[2]): cnt['창턱 위에 창 없음'].append(c)
        if qn.startswith('potted'):
            u=B.k(x,y-1,z)
            if not('trapdoor' in u and 'half=top' in u): cnt['화분 밑이 창턱 아님 '+u[:30]].append(c)
        if qn in('white_terracotta','stripped_dark_oak_log','mossy_stone_bricks','cracked_stone_bricks') or pn=='dark_oak_planks':
            nb=[(x+i,y+j,z+k) for i,j,k in N6]; op=[t for t in nb if B.i(*t) is not None and not at(solid,*t)]
            if op and not any(at(out,*t) for t in op):
                # 옆 유리·문 너머로도 바깥 아님
                cnt['실내에만 보임 '+qn].append(c)
            elif not op: cnt['사방 막힘 '+qn].append(c)
    # 남은 옛 재료
    nm=np.array(io.REG.names)[B.V]
    for t in('deepslate_tiles','deepslate_tile_stairs','deepslate_tile_slab','deepslate_tile_wall','stripped_spruce_log','dark_oak_planks','stone_brick_stairs','stone_brick_slab'):
        r=[(int(X)+o[0],int(Y)+o[1],int(Z_)+o[2]) for Y,Z_,X in np.argwhere(nm==t)]; cs={q[:3] for q in ch}
        r=[c for c in r if c not in cs and any(B.i(c[0]+i,c[1]+j,c[2]+k) is not None and at(out,c[0]+i,c[1]+j,c[2]+k) for i,j,k in N6)]
        if r: cnt['겉에 남은 옛 '+t]=r
    for k,v in sorted(cnt.items()): print('  ',k,len(v),sorted(v)[:9 if '남은' not in k else 14], 'y',dict(sorted(collections.Counter(c[1] for c in v).items())) if len(v)>9 else '')
    # 창마다 덧창 짝
    nw=collections.Counter(); one=[]
    pane=nm=='glass_pane'; tr={(int(X),int(Y),int(Z_)) for Y,Z_,X in np.argwhere(np.char.endswith(nm.astype(str),'_trapdoor'))}
    for d,(dx,dz) in DV.items():
        tx,tz=(1,0) if dz else (0,1); seen=set()
        for Y,Z_,X in np.argwhere(pane):
            F=(X+dx,Y,Z_+dz)
            if not(0<=F[0]<out.shape[2] and 0<=F[2]<out.shape[1]) or not out[Y,F[2],F[0]] or pane[Y-1,Z_,X]: continue
            if pane[Y,Z_-tz,X-tx]: continue
            w=0
            while pane[Y,Z_+tz*w,X+tx*w]: w+=1
            L=(F[0]-tx,Y,F[2]-tz) in tr; Rr=(F[0]+tx*w,Y,F[2]+tz*w) in tr; nw['양쪽' if L and Rr else '한쪽' if L or Rr else '없음']+=1
            if L!=Rr: one.append((d,w,int(X)+o[0],int(Y)+o[1],int(Z_)+o[2],'왼빔' if not L else '오빔'))
    print('   창 덧창 짝',dict(nw)); print('   한쪽만',one[:40])
    # 불
    fl=lambda n:any(t in n for t in('oak','spruce')) ; fire=[(int(X)+o[0],int(Y)+o[1],int(Z_)+o[2],nm[Y,Z_,X],B.p(int(X)+o[0],int(Y)+o[1],int(Z_)+o[2]).get('lit')) for Y,Z_,X in np.argwhere(np.isin(nm,['lava','fire','soul_fire','campfire','soul_campfire','lava_cauldron','magma_block','furnace','blast_furnace','smoker']))]
    print('   불',collections.Counter((f[3],f[4]) for f in fire))
    for x,y,z,f,li in fire:
        if f in('lava','fire','soul_fire','campfire','lava_cauldron','soul_campfire'):
            h=[q[:3]+(n0(q[3]),n0(q[4])) for q in ch if abs(q[0]-x)<=2 and abs(q[2]-z)<=2 and -1<=q[1]-y<=4 and fl(q[4]) and not fl(q[3])]
            if h: print('    ',f,li,(x,y,z),len(h),h[:5])
if __name__=="__main__":
    for n in map(int,sys.argv[1:]): main(n)
