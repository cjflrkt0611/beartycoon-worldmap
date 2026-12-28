from 공B import *
SOIL=['grass_block','dirt','coarse_dirt','podzol','moss_block','rooted_dirt','mud','farmland','mycelium','muddy_mangrove_roots','pale_moss_block']
GRV=('sand','red_sand','gravel','suspicious_sand','suspicious_gravel','anvil','chipped_anvil','damaged_anvil')
VEG=['short_grass','tall_grass','fern','large_fern','azure_bluet','oxeye_daisy','allium','cornflower','poppy','dandelion','lily_of_the_valley','bush','flowering_azalea','azalea','firefly_bush','blue_orchid','sweet_berry_bush','peony','rose_bush','lilac','sunflower','wildflowers','pink_petals','spruce_sapling','oak_sapling']
ANY=['snow','leaf_litter','moss_carpet','campfire','soul_campfire','torch','soul_torch','redstone_torch','flower_pot','decorated_pot','brewing_stand','dead_bush','short_dry_grass','tall_dry_grass','cactus','white_carpet','brown_carpet','red_carpet','green_carpet','light_gray_carpet','gray_carpet']
class LN:
    'V 이름을 필요할 때만'
    def __init__(s,V): s.V=V; s.nm=np.array(io.REG.names+['?']).astype(str); s.ndim=3
    def __getitem__(s,k): r=s.nm[s.V[k]]; return r
    def isin(s,l): return np.isin(s.nm,l)[s.V]
    def end(s,e): return np.array([n.endswith(e) for n in s.nm])[s.V]
    def __eq__(s,w): return (s.nm==w)[s.V]
def isin(n,l): return n.isin(list(l))
def shift_dn(M):
    """한 칸 아래의 값"""
    r=np.zeros_like(M); r[1:]=M[:-1]; return r
def run(tag,x0,x1,z0,z1,y0,y1,most=12,noA=False):
    V,A,ch,I,aa=two(tag,x0,x1,z0,z1,y0,y1); O=(x0,y0,z0); nm=LN(V); R=dict(tag=tag,O=O)
    if not ch.any(): return None
    near=ND.binary_dilation(ch,np.ones((3,3,3)),iterations=2); print(f'\n== {tag} x{x0}~{x1} z{z0}~{z1} 바뀐 칸',int(ch.sum()),'지금≠후',int((V[I]!=aa).sum()))
    d=V[I]!=aa
    if d.any(): print('  뒤에 달라진 칸',collections.Counter(zip(names(aa[d]).tolist(),names(V[I][d]).tolist())).most_common(6))
    f,l=floats(V); f0,_=floats(A); g=f&near; ks=np.unique(l[g]); ks=ks[ks>0]; new=0; o=[]
    sl=ND.find_objects(l)
    for k in ks:
        b=sl[k-1]; m=l[b]==k; w=np.argwhere(m)+[s.start for s in b]; isnew=not f0[tuple(w.T)].any(); o.append((len(w),isnew,P3(w[0],O),P3(w.min(0),O),P3(w.max(0),O),cnt(nm[tuple(w.T)],3)))
    o.sort(key=lambda t:(-t[1],-t[0])); print('  뜬 덩이(26)',len(o),'새것',sum(t[1] for t in o),'칸',sum(t[0] for t in o if t[1])); [print('    ',*t) for t in o[:most]]
    f6,l6=floats(V,6); g6=f6&~f&ch; ks=np.unique(l6[g6]); ks=ks[ks>0]; s6=[]; sl=ND.find_objects(l6)
    for k in ks:
        b=sl[k-1]; m=l6[b]==k; w=np.argwhere(m)+[s.start for s in b]; s6.append((len(w),P3(w[0],O),cnt(nm[tuple(w.T)],3)))
    s6.sort(key=lambda t:-t[0]); print('  모서리로만 붙은 덩이(6)',len(s6),s6[:5])
    air=TT['air'][V]; pl=TT['plant'][V]; opn=air|(pl&~isin(nm,['seagrass','kelp','kelp_plant','tall_seagrass'])); n0=LN(A); op0=TT['air'][A]|(TT['plant'][A]&~isin(n0,['seagrass','kelp','kelp_plant','tall_seagrass']))
    for w in('water','lava'):
        z=nm==w; z0_=n0==w
        def leak(z,o_):
            s=np.zeros_like(z); s[:,1:]|=z[:,:-1]; s[:,:-1]|=z[:,1:]; s[:,:,1:]|=z[:,:,:-1]; s[:,:,:-1]|=z[:,:,1:]; s[:-1]|=z[1:]; return s&o_
        e=leak(z,opn); e0=leak(z0_,op0); q=np.argwhere(e&near&~e0); print('  새',w,'옆·밑 빈칸',len(q),[(P3(p,O),str(nm[tuple(p)])) for p in q[:8]],'전부터',int((e&near&e0).sum()))
    bot=np.concatenate([np.ones((1,)+V.shape[1:],bool),(TT['air']|TT['fluid']|TT['plant'])[V][:-1]]); G=isin(nm,GRV)|nm.end('concrete_powder'); q=np.argwhere(G&bot&near); print('  떨어질 것',len(q),[(P3(p,O),str(nm[tuple(p)]),bool(ch[tuple(p)])) for p in q[:8]])
    b_soil=shift_dn(isin(nm,SOIL)); b_emp=shift_dn(air|TT['fluid'][V]|pl); low=np.array(['half=lower' in k for k in io.REG.keys]+[False])[V]; up=np.array(['half=upper' in k for k in io.REG.keys]+[False])[V]
    veg=isin(nm,VEG); bad=veg&near&~b_soil&~up; bad|=isin(nm,ANY)&near&b_emp
    dbl=isin(nm,['tall_grass','large_fern','peony','rose_bush','lilac','sunflower','tall_dry_grass']); lo_=dbl&low; up_=dbl&up; t=lo_.copy(); t[:-1]&=~up_[1:]; t2=up_.copy(); t2[1:]&=~lo_[:-1]; bad|=(t|t2)&near; bad|=(nm=='lily_pad')&near&~shift_dn(nm=='water')
    q=np.argwhere(bad); print('  받침 없는 식물·깔개',len(q),cnt(nm[bad]),[(P3(p,O),str(nm[tuple(p)]),str(nm[p[0]-1,p[1],p[2]]) if p[0] else '',bool(ch[tuple(p)])) for p in q[:8]])
    # 덩굴
    q=[]
    for p in np.argwhere((nm=='vine')&near):
        y,z,x=p; pr=io.REG.props[V[y,z,x]]; ok=False
        for k,dz,dx in(('north',-1,0),('south',1,0),('west',0,-1),('east',0,1)):
            if pr.get(k)=='true' and 0<=z+dz<V.shape[1] and 0<=x+dx<V.shape[2] and (full(int(V[y,z+dz,x+dx])) or nm[y,z+dz,x+dx].endswith('_leaves')): ok=True
        if pr.get('up')=='true' and y+1<len(V) and (full(int(V[y+1,z,x])) or nm[y+1,z,x].endswith('_leaves')): ok=True
        if not ok and y+1<len(V) and nm[y+1,z,x]=='vine': ok=True
        if not ok: q.append(P3(p,O))
    print('  붙을 곳 없는 덩굴',len(q),q[:6])
    # 잎: 줄기에서 6칸 넘게(잎을 따라)
    lv=nm.end('_leaves'); lg=nm.end('_log')|nm.end('_wood')|isin(nm,['mangrove_roots']); r=lg.copy()
    for _ in range(6): r|=ND.binary_dilation(r)&lv
    far=lv&~r; per=np.array(['persistent=true' in k for k in io.REG.keys]+[False])[V]; f_=far&near; print('  줄기 먼 잎(바뀐 둘레)',int(f_.sum()),'그중 사라질 잎(persistent=false)',int((f_&~per).sum()))
    ll,n=ND.label(lv|lg,np.ones((3,3,3))); z=np.bincount(ll.ravel(),minlength=n+1); gl=np.bincount(ll[lg],minlength=n+1); t=np.zeros(n+1,bool); t[np.unique(ll[near&lv])]=1; t[0]=0; ks=np.nonzero(t&(gl==0))[0]; o=[]; sl=ND.find_objects(ll)
    for k in ks:
        w=np.argwhere(ll[sl[k-1]]==k)+[s.start for s in sl[k-1]]; o.append((len(w),P3(w[len(w)//2],O),bool(ch[tuple(w.T)].any()),cnt(nm[tuple(w.T)],2)))
    o.sort(key=lambda t:-t[0]); print('  줄기 없는 잎 덩이',len(o),o[:8])
    # 줄기 밑동 뜬 나무(아래로 땅)
    L,n=ND.label(lg,np.ones((3,3,3))); so=~(air|TT['fluid'][V]|pl|lv|lg); on=np.zeros_like(lg); on[1:]=lg[1:]&so[:-1]; ok=np.zeros(n+1,bool); ok[np.unique(L[on])]=1; ok[0]=1; t=np.zeros(n+1,bool); t[np.unique(L[near&lg])]=1; ed=np.zeros_like(lg); ed[0]=ed[-1]=1; ed[:,[0,-1]]=1; ed[:,:,[0,-1]]=1; ok[np.unique(L[ed&lg])]=1; ks=np.nonzero(t&~ok)[0]; o=[]; sl=ND.find_objects(L)
    for k in ks:
        w=np.argwhere(L[sl[k-1]]==k)+[s.start for s in sl[k-1]]; o.append((len(w),P3(w[0],O),cnt(nm[tuple(w.T)],2)))
    o.sort(key=lambda t:-t[0]); print('  땅에 안 닿은 줄기',len(o),o[:8]); print('  자작',cnt([n for n in nm[ch].tolist() if 'birch' in n])); sys.stdout.flush()
    return V,A,ch,O,nm
if __name__=='__main__':
    for t in sys.argv[1:]:
        c,b,a=chg(t); lo,hi=c.min(0)-12,c.max(0)+13; run(t,int(lo[0]),int(hi[0]),int(lo[2]),int(hi[2]),int(lo[1]),int(hi[1]),most=20)
