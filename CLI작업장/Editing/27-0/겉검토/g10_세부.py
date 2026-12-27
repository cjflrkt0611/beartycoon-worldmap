from g2_그래프 import *
V=full(); O=full('겉_지금'); nm=io.REG.names; pr=io.REG.props; NM=np.array(nm+['?']); T=C.tables(); a=T['air'][V]|T['plant'][V]; N=NM[V]; ch=V!=O; gz,gx=np.mgrid[-250:251,-250:251]; MM=np.maximum(abs(gx),abs(gz)); mn=np.minimum(abs(gx),abs(gz))
def sec(k,u0,u1,w0,w1,y,full_=False):
    for w in range(w0,w1+1): print(f'w{w:4d}',''.join(sym(k,u,w,y) for u in range(u0,u1+1)))
SY={'air':'.','smooth_sandstone':'s','cut_sandstone':'c','sandstone':'o','chiseled_sandstone':'h','smooth_quartz':'q','gold_block':'G','ochre_froglight':'*','water':'~','raw_gold_block':'g','sand':',','iron_chain':'!','lantern':'L','prismarine_bricks':'P','lapis_block':'P','orange_terracotta':'P','yellow_terracotta':'P','jungle_leaves':'&','jungle_log':'|','stripped_spruce_log':'|','cyan_wool':'W','blue_wool':'W','lily_pad':'_','end_rod':'i'}
def sym(k,u,w,y):
    x,z=rot(k,u,w); i=V[y+64,z+250,x+250]; n=nm[i]
    if n.endswith('_stairs'):
        f=pr[i]['facing']; r=['south','east','north','west']; j=(r.index(f)-k)%4; c='vrʌl'.translate(str.maketrans('ʌ','^'))[j]; return c if pr[i]['half']=='bottom' else c.upper() if c not in 'v^' else {'v':'V','^':'A'}[c]
    if n.endswith('_slab'): return '-'
    return SY.get(n,'?')
def ver(k,u0,u1,w,y0,y1):
    for y in range(y1,y0-1,-1): print(f'y{y:4d}',''.join(sym(k,u,w,y) for u in range(u0,u1+1)))
def side(k,u,w0,w1,y0,y1):
    for y in range(y1,y0-1,-1): print(f'y{y:4d}',''.join(sym(k,u,w,y) for w in range(w0,w1+1)))
if __name__=='__main__':
    # 밑이 빈 바뀐 꽉찬 칸(처마 등): 아래 빈 깊이
    s=~a; up=s&ch; under=np.zeros_like(a); under[1:]=a[:-1]; q=np.argwhere(up&under); c=Counter(); ex={}
    for y,z,x in q:
        d=0
        while y-1-d>=0 and a[y-1-d,z,x]: d+=1
        k=(int(y)-64,int(MM[z,x])); c[k+(d,)]+=1; ex.setdefault(k+(d,),(x-250,y-64,z-250))
    print('밑이 빈 바뀐 칸 묶음(y, 가운데서 거리, 빈 깊이): 수'); [print('  ',k,n,tuple(map(int,ex[k])),NM[V[k[0]+64,ex[k][2]+250,ex[k][0]+250]]) for k,n in sorted(c.items()) if k[0]<30 or n<9][:90]
    # 기둥머리와 천장
    r=(MM>=99)&(MM<=134); print('주랑 천장 Y24 빈칸',int((a[24+64]&r).sum()),'Y25 바닥 빈칸',int((a[25+64]&(MM>=101)&(MM<=134)).sum()))
    col=(~a[10+64])&r; lab,n=ndi.label(col); gap=0;L=[]
    for i,o in enumerate(ndi.find_objects(lab)):
        m=lab==i+1; 
        if m.sum()>60: L.append((int(m.sum()),o[1].start-250,o[0].start-250)); continue
        for y in range(11,24):
            if (a[y+64]&m).any(): gap+=1; print('기둥 틈',o[1].start-250,o[0].start-250,y); break
    print('주랑 기둥',n,'틈',gap,'큰 덩이',L)
    lamp=np.argwhere(np.isin(N[4+64:26+64],['iron_chain','lantern'])&r); print('주랑 등·사슬',len(lamp),Counter(int(p[0])+4 for p in lamp))
