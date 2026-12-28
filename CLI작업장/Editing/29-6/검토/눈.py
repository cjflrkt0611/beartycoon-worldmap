"""눈.py <이름…> : 눈높이·하늘 그림을 전/후 나란히(왼쪽 전, 오른쪽 후). 눈 y None = 그 자리에 서서"""
from 공검 import *; import 눈그림 as E; from 위지도 import TINT
_b=T.boxes; PLT=('tall_grass','large_fern','fern','oxeye_daisy','cornflower','dandelion','allium','azure_bluet','poppy','short_dry_grass','tall_dry_grass','dead_bush','bush','firefly_bush','sugar_cane','sweet_berry_bush','leaf_litter')
def boxes(i):
    n=io.REG.names[i]
    if n in('leaf_litter','short_dry_grass','short_grass'): return []
    if n in PLT: return [(0,0,0,.45,1 if n.startswith('tall') or n=='large_fern' else .5,.45)]
    return _b(i)
T.boxes=boxes; _a=T.alb; PC=dict(tall_grass=(105,150,70),large_fern=(95,135,65),fern=(95,135,65),oxeye_daisy=(235,235,220),cornflower=(90,120,230),dandelion=(245,215,50),allium=(185,120,225),azure_bluet=(230,235,235),dead_bush=(120,85,45),bush=(100,140,65),tall_dry_grass=(195,170,100))
def alb(n,top):
    if n in('tinted_glass','lectern','cartography_table'): return np.ones((16,16,3),np.float32)*np.array((60,50,75) if n=='tinted_glass' else (130,95,60),np.float32)
    if n in PC: return np.ones((16,16,3),np.float32)*np.array(PC[n],np.float32)
    return _a(n,top)
T.alb=alb; MP={}
def mp(n,w): return MP.setdefault((n,w),dict(np.load(HERE/f'지도_{n}_{w}.npz')))
def tint(V,n,w,x0,z0):
    M=mp(n,w); o=M['o']; b=M['bio'][z0-o[1]:z0-o[1]+V.shape[1],x0-o[0]:x0-o[0]+V.shape[2]]; NM=names()[V]; lf=np.isin(NM,['oak_leaves','dark_oak_leaves']); gr=NM=='grass_block'
    for i in np.unique(b):
        q=str(M['bn'][i])
        if not q.startswith('beartycoon:'): continue
        q=q.split(':')[1]; g=np.broadcast_to(b==i,V.shape)
        for a,k,m in((lf,'tintl','oak_leaves'),(gr,'tintg','grass_block')): V[a&g]=io.REG.get(f'{k}.{q}.{m}')
    return V
VW=json.load(open(HERE/'보기.json',encoding='utf8'))
def shot(k,only=None):
    n,e,l,f,r=VW[k]; fly=e[1] is not None; g=[mp(n,w) for w in('전','후')]; o=g[0]['o']; hg=max(int(m['hg'][e[2]-o[1],e[0]-o[0]]) for m in g); e=(e[0]+.5,e[1] if fly else hg+2.62,e[2]+.5)
    b=[int(min(e[0],l[0])-r),int(max(e[0],l[0])+r),int(min(e[2],l[2])-r),int(max(e[2],l[2])+r)]; mm=np.s_[b[2]-o[1]:b[3]-o[1],b[0]-o[0]:b[1]-o[0]]; lo=min(int(np.percentile(m['hg'][mm],1)) for m in g)-8; hi=max(int(m['hs'][mm].max()) for m in g)+3; lo=max(lo,min(l[1],int(e[1]))-60); ims=[]
    for w in('전','후'):
        if only and w!=only: continue
        V=ld(w,*b,lo,hi); V=tint(V,n,w,b[0],b[2]); ims.append(pic(Sc(V,(b[0],lo,b[2])),e,l,f,size=(820,520),title=f'{w} · {k} ({int(e[0])},{int(e[1])},{int(e[2])})'))
    W_=Image.new('RGB',(sum(i.width for i in ims)+6*(len(ims)-1),ims[0].height),'white'); x=0
    for i in ims: W_.paste(i,(x,0)); x+=i.width+6
    W_.save(HERE/f'눈_{k}.png'); print(k,b,lo,hi,flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:
        q=k.split('@'); t=time.time()
        try: shot(q[0],q[1] if len(q)>1 else None)
        except Exception as x: import traceback; print(k,'오류',repr(x),traceback.format_exc()[-500:])

