"""넣기 전 검사: 덮은 원래 블록·나무, 심을 수 없는 땅 위 식물, 떨어질 블록, 삭을 잎, 사탕수수 물, 용암 둘레, 데이터팩이 쓰는 자리와 겹침. python 승인검사.py <이름…>(본/_이름.npz)"""
import sys,os,json,zipfile,glob,re,collections,numpy as np,scipy.ndimage as ND; H=os.path.dirname(os.path.abspath(__file__)); W=os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')
def 태그():
    J=zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
    def t(n):
        r=set()
        for v in json.loads(J.read(f'data/minecraft/tags/block/{n}.json'))['values']:
            v=v if isinstance(v,str) else v['id']; r|=t(v[1:].split(':')[-1]) if v[0]=='#' else {v.split(':')[-1]}
        return r
    return {k:t('supports_'+k) for k in('vegetation','dry_vegetation','azalea','crops','sugar_cane','sugar_cane_adjacently','cactus','stem_crops','lily_pad')}
자연='air cave_air grass_block dirt coarse_dirt podzol rooted_dirt moss_block sand red_sand mud stone andesite diorite granite gravel snow snow_block sandstone red_sandstone terracotta clay packed_mud tuff deepslate basalt smooth_basalt blackstone calcite water ice packed_ice blue_ice short_grass tall_grass fern large_fern bush leaf_litter dead_bush short_dry_grass tall_dry_grass firefly_bush moss_carpet pale_moss_carpet pale_moss_block mycelium poppy dandelion azure_bluet oxeye_daisy cornflower allium wildflowers pink_petals lily_of_the_valley blue_orchid sugar_cane seagrass tall_seagrass kelp kelp_plant cactus sulfur magma_block'.split()
꽃='poppy dandelion azure_bluet oxeye_daisy cornflower allium wildflowers pink_petals lily_of_the_valley blue_orchid short_grass tall_grass fern large_fern bush firefly_bush sunflower rose_bush peony lilac pink_tulip white_tulip red_tulip orange_tulip closed_eyeblossom open_eyeblossom sweet_berry_bush torchflower'.split()
def 자리():
    P=[]
    for f in glob.glob(W+'/datapacks/**/*.mcfunction',recursive=True)+glob.glob(W+'/datapacks/**/*.json',recursive=True):
        try: s=open(f,encoding='utf8').read()
        except Exception: continue
        for m in re.finditer(r'(?<![\d.~^-])(\d{2,4}(?:\.\d+)?)[ ,]+(-?\d{1,3}(?:\.\d+)?)[ ,]+(\d{2,4}(?:\.\d+)?)(?![\d.])',s): P.append((*map(float,m.groups()),os.path.relpath(f,W+'/datapacks')))
    return P
def 봄(a):
    k,PT,S=a; d=np.load(f'{H}/본/_{k}.npz',allow_pickle=True); V,A=d['V'],d['A']; O=[int(v) for v in d['O']]; K=[str(q).split(':',1)[-1] for q in d['keys']]; N=np.array([q.split('[')[0] for q in K]); o=[f'## {k}']; C=V!=A; isn=lambda *q:np.isin(N,q); pos=lambda e:tuple(int(v) for v in(e[2]+O[0],e[0]+O[1],e[1]+O[2]))
    def 말(t,M,아래=False): q=np.argwhere(M); len(q) and o.append(f'  {t} {len(q)}: '+str([(pos(e),N[V[tuple(e)]],'←',N[A[tuple(e)]],'밑',N[V[e[0]-1,e[1],e[2]]]) for e in q[:: max(1,len(q)//5)][:6]]))
    odd=~np.isin(N,자연); tr=np.array([q.endswith(('_leaves','_log','_wood')) for q in N]); 말('지은 것·기타 원래 블록 바꿈',C&(odd&~tr)[A]); 말('원래 나무 바꿈',C&tr[A]&~(tr[V]&(N[V]==N[A]))); 말('원래 잎 상태만',C&tr[A]&(N[V]==N[A]))
    dn=np.roll(V,1,0); up=np.roll(V,-1,0); B=C|np.roll(C,1,0); low=~np.array(['half=upper' in q for q in K]); ok=lambda s:np.isin(N,sorted(s))
    for nm,g,s in(('풀·꽃',꽃,S['vegetation']),('마른풀',['short_dry_grass','tall_dry_grass','dead_bush'],S['dry_vegetation']),('진달래',['azalea','flowering_azalea'],S['azalea']),('밭작물',['wheat','carrots','potatoes','beetroots'],S['crops']),('덩굴줄기',['pumpkin_stem','melon_stem','attached_pumpkin_stem','attached_melon_stem'],S['stem_crops']),('선인장',['cactus'],S['cactus']|{'cactus'}),('수수',['sugar_cane'],S['sugar_cane']|{'sugar_cane'}),('수련',['lily_pad'],S['lily_pad']|{'water','ice'})): 말('못 심는 땅 '+nm,B&(isn(*g)&low)[V]&~ok(s)[dn])
    비=isn('air','cave_air','water','short_grass','tall_grass','fern','large_fern','bush','leaf_litter','snow'); 말('밑이 빈 깔개',B&isn('leaf_litter','moss_carpet','pale_moss_carpet','snow','brown_mushroom','red_mushroom')[V]&비[dn]); 말('떨어질 블록',B&isn('sand','red_sand','gravel','suspicious_sand','suspicious_gravel')[V]&비[dn])
    sg=isn('sugar_cane')[V]&B&~isn('sugar_cane')[dn]; w=np.array([q.startswith('water') or 'waterlogged=true' in q or q.startswith(('seagrass','frosted_ice')) for q in K])[dn]; 말('물 없는 수수',sg&~(np.roll(w,1,1)|np.roll(w,-1,1)|np.roll(w,1,2)|np.roll(w,-1,2)))
    lf=np.array([q.endswith('_leaves') for q in N])[V]; np_=np.array(['persistent=false' in q for q in K])[V]; log=np.array([q.endswith(('_log','_wood','_stem')) for q in N])[V]; r=log.copy()
    for _ in range(6): r=log|lf&(r|np.roll(r,1,0)|np.roll(r,-1,0)|np.roll(r,1,1)|np.roll(r,-1,1)|np.roll(r,1,2)|np.roll(r,-1,2))
    말('삭을 잎',C&lf&np_&~r)
    lv=isn('lava')[V]; 
    if lv.any():
        비L=isn('air','cave_air','short_grass','fern','bush','leaf_litter','snow')[V]; q=np.zeros(V.shape,bool)
        for a,b in((1,1),(-1,1),(1,2),(-1,2),(1,0)): q|=np.roll(lv,a if b else -1,b)
        말('용암 옆이 새로 빔',C&q&비L); 불=np.array([bool(re.search('leaves|_log|_wood|planks|fence|hay|wool|carpet|bush|grass$|fern|stairs|slab',n)) and not re.search('stone|brick|slate|tuff|andesite|granite|sand|moss_carpet|grass_block|blackstone|nylium',n) for n in N])[V]; 말('용암 네 칸 안 타는 것(새것)',C&불&ND.binary_dilation(lv,np.ones((9,9,9))))
    말('자작',C&np.array(['birch' in q for q in N])[V]); 말('빛나는 것',C&isn('torch','wall_torch','lantern','campfire','glowstone','jack_o_lantern','shroomlight','sea_lantern','soul_lantern')[V])
    c=ND.binary_dilation(C.any(0),iterations=2); hit=collections.OrderedDict()
    for x,y,z,f in PT:
        i,j,l=int(x)-O[0],int(y)-O[1],int(z)-O[2]
        if 0<=i<c.shape[1] and 0<=l<c.shape[0] and c[l,i] and -8<=j<V.shape[0]+8: hit.setdefault((int(x),int(y),int(z)),f)
    o.append(f'  데이터팩 자리 {len(hit)} '+str(list(hit.items())[:8])); z,x=np.nonzero(C.any(0)); rg=sorted({(int(a+O[0])>>9,int(b+O[2])>>9) for a,b in zip(x,z)}); o.append(f'  칸 {int(C.sum())} X{x.min()+O[0]}~{x.max()+O[0]} Z{z.min()+O[2]}~{z.max()+O[2]} 리전 {rg}'); return '\n'.join(o)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    PT=자리(); S=태그(); print('데이터팩 좌표',len(PT))
    with ProcessPoolExecutor(5) as e:
        for r in e.map(봄,[(k,PT,S) for k in sys.argv[1:]]): print(r,flush=True)
