"""검토 3차(던전 입구) 공용. 정본을 읽고, 전 상태는 목록의 전 값을 되돌려 만듦(칸대조로 목록=변화임을 확인한 뒤). 걸음은 충돌 높이로 스스로 짠 셈"""
import os,sys; exec(open('틀.py',encoding='utf8').read())
SITE={1:((3411,75,3146),'south'),2:((1022,-6,2884),'south'),3:((4968,6,3400),'south'),5:((5062,208,1772),'north'),6:((4487,64,579),'south'),7:((2885,-17,4560),'west'),8:((1731,63,4847),'east'),9:((2878,-25,1611),'south')}
def 싣기(n,m=45,up=30,dn=25):
    z=np.load(f'합_던{n}.npz'); c=z['c']; a=c.min(0); b=c.max(0); O=(int(a[0]-m),max(-64,int(a[1]-dn)),int(a[2]-m)); V=rdw(O[0],int(b[0]+m+1),O[2],int(b[2]+m+1),O[1],min(319,int(b[1]+up)))
    def rid(k):
        k=str(k).replace('minecraft:',''); nm,_,p=k.partition('['); return io.REG.get(nm,**dict(q.split('=') for q in p[:-1].split(',') if '=' in q)) if p else io.REG.get(nm)
    ids=np.array([rid(k) for k in z['keys']]); B=V.copy(); i=c-np.array(O); I=(i[:,1],i[:,2],i[:,0]); assert (V[I]==ids[z['a']]).all(); B[I]=ids[z['b']]; ch=np.zeros(V.shape,bool); ch[I]=True; return O,V,B,ch
THIN=('air','cave_air','void_air','short_grass','tall_grass','fern','large_fern','bush','firefly_bush','dandelion','poppy','lily_of_the_valley','leaf_litter','rail','powered_rail','detector_rail','activator_rail','torch','wall_torch','soul_torch','soul_wall_torch','redstone_torch','redstone_wall_torch','redstone_wire','lever','tripwire','tripwire_hook','hanging_roots','glow_lichen','sugar_cane','kelp','kelp_plant','seagrass','tall_seagrass','fire','soul_fire','dead_bush','short_dry_grass','tall_dry_grass','pink_petals','wildflowers','spore_blossom','pale_hanging_moss','brown_mushroom','red_mushroom','closed_eyeblossom','open_eyeblossom','sweet_berry_bush','nether_sprouts','warped_roots','crimson_roots','light','structure_void','cobweb','wheat','carrots','potatoes','sunflower','lilac','peony','rose_bush','oxeye_daisy','azure_bluet','cornflower','allium','resin_clump','small_dripleaf','big_dripleaf_stem','sculk_vein','frogspawn','bubble_column','bamboo_sapling','golden_dandelion','cactus_flower','ladder','vine','cave_vines','cave_vines_plant','twisting_vines','twisting_vines_plant','weeping_vines','weeping_vines_plant','water','lava','moss_carpet','pale_moss_carpet')
CLIMB={'ladder','vine','cave_vines','cave_vines_plant','twisting_vines','twisting_vines_plant','weeping_vines','weeping_vines_plant','scaffolding'}
def 충돌():
    lo=[];hi=[]
    for k in io.REG.keys:
        n,_,p=k.replace('minecraft:','').partition('['); p=dict(q.split('=') for q in p[:-1].split(',') if '=' in q); a,b=0.,1.
        if n in THIN or n.endswith(('_sapling','_tulip','_button','_pressure_plate','_sign','_banner','_coral','_coral_fan','_wall_fan','_head')) and 'coral_block' not in n and not n.endswith('_head'): a=b=0.
        elif n.endswith('_carpet'): b=.0625
        elif n.endswith('_slab'): a,b={'bottom':(0,.5),'top':(.5,1),'double':(0,1)}[p.get('type','bottom')]
        elif n=='snow': b=(int(p.get('layers',1))-1)/8
        elif n.endswith(('_fence','_wall')) : b=1.5
        elif n.endswith('_fence_gate'): b=0 if p.get('open')=='true' else 1.5
        elif n.endswith('_trapdoor'): a,b=(0,0) if p.get('open')=='true' else ((.8125,1) if p.get('half')=='top' else (0,.1875))
        elif n.endswith('_door'): a=b=0.
        elif n=='lily_pad': b=.09375
        elif n in('mud','soul_sand'): b=.875
        elif n in('dirt_path','farmland'): b=.9375
        elif n.endswith(('chest',)): b=.875
        elif n.endswith('_bed'): b=.5625
        elif 'candle' in n: b=.375
        elif n in('sea_pickle','flower_pot') or n.startswith('potted_'): b=.375
        elif n in('lantern','soul_lantern') or n.endswith('_lantern') and n!='sea_lantern' and n!='jack_o_lantern': b=.56; a=0
        lo.append(a);hi.append(b)
    return np.array(lo+[0]),np.array(hi+[0])
class 걸:
    """플레이어 걸음: 키 1.8, 뛰어 1.2칸까지 오름, 거미줄·용암은 못 지남(용암은 따로 셈), 사다리·덩굴·물 오르내림. 자리=(x,z,발높이)"""
    def __init__(s,V,O):
        lo,hi=충돌(); s.V,s.O=V,O; s.lo=lo[V]; s.hi=hi[V]; N=names(V); s.web=N=='cobweb'; s.lava=N=='lava'; s.stair=np.char.endswith(N,'_stairs')
        wl=np.array(['waterlogged=true' in k for k in io.REG.keys]+[False])[V]; s.wat=np.isin(N,['water','kelp','kelp_plant','seagrass','tall_seagrass','bubble_column'])|(wl&(s.hi==0)); s.cl=np.isin(N,list(CLIMB)); s.N=N; s.C={}; s.S=V.shape
    def col(s,x,z):
        k=(x,z)
        if k not in s.C:
            i,j=z-s.O[2],x-s.O[0]
            if not(0<=i<s.S[1] and 0<=j<s.S[2]): s.C[k]=None; return None
            L=[]; 
            for y in np.flatnonzero(s.hi[:,i,j]>s.lo[:,i,j]): L.append((y+s.O[1]+s.lo[y,i,j],y+s.O[1]+s.hi[y,i,j]))
            for y in np.flatnonzero(s.web[:,i,j]|s.lava[:,i,j]): L.append((y+s.O[1]+.001,y+s.O[1]+.999))
            L.sort(); fl=[]; bad={y+s.O[1]+.999 for y in np.flatnonzero(s.web[:,i,j]|s.lava[:,i,j])}
            for a,b in L:
                if b not in bad and not any(p<b+1.8-1e-6 and q>b+1e-6 for p,q in L): fl.append(b)
            sw=[float(y+s.O[1]) for y in np.flatnonzero(s.wat[:,i,j]|s.cl[:,i,j]) if not any(p<y+s.O[1]+1.8-.301 and q>y+s.O[1]+1e-6+.1 for p,q in L)]
            s.C[k]=(L,sorted(set(fl)),set(sw))
        return s.C[k]
    def free(s,c,a,b): return not any(p<b-1e-6 and q>a+1e-6 for p,q in c[0])
    def nb(s,n):
        x,z,f=n; c=s.col(x,z); sw=f in c[2]; out=[]
        if sw:
            for d in(1.,-1.):
                if f+d in c[2]: out.append(((x,z,f+d),0))
            out+=[((x,z,g),0) for g in c[1] if f-1.<=g<=f+1. and g!=f and s.free(c,min(f,g)+.6,max(f,g)+1.8)]
        for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
            d=s.col(x+dx,z+dz)
            if d is None: continue
            up=1.1 if sw else 1.2
            for g in d[1]:
                if g<=f+up+1e-6 and s.free(c,f+(.6 if sw else 0),max(f,g)+1.8) and s.free(d,g,max(f,g)+1.8): out.append(((x+dx,z+dz,g),f-g))
            for g in d[2]:
                if g<=f+1 and s.free(c,f+.6,max(f,g)+1.5) and s.free(d,g+.1,max(f,g)+1.5) and not(g+1 in d[2] and g+1<=f): out.append(((x+dx,z+dz,g),0))
        if not sw:
            for g in c[2]:
                if abs(g-f)<=1 and s.free(c,min(f,g)+.1,max(f,g)+1.5): out.append(((x,z,g),0))
        return out
    def snap(s,p):
        c=s.col(p[0],p[2]); return min([(p[0],p[2],g) for g in list(c[1])+list(c[2])],key=lambda n:abs(n[2]-p[1]))
    def go(s,p,fall=99.,lim=400000):
        from collections import deque; a=s.snap(p) if len(p)==3 and not isinstance(p[2],float) else p; D={a:0}; P={a:None}; F={}; q=deque([a])
        while q and len(D)<lim:
            n=q.popleft()
            for m,dr in s.nb(n):
                if dr>fall: 
                    continue
                if m not in D: D[m]=D[n]+1; P[m]=n; F[m]=dr; q.append(m)
        s.P,s.F=P,F; return a,D
    def path(s,m): 
        L=[]
        while m is not None: L.append(m); m=s.P[m]
        return L[::-1]
def 끝칸(D,O,S): return [k for k in D if k[0]<=O[0]+1 or k[0]>=O[0]+S[2]-2 or k[1]<=O[2]+1 or k[1]>=O[2]+S[1]-2]
