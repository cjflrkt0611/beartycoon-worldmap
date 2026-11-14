"""Final-disk audit and visual comparisons. Both sides use the same palette and extents."""
from terrain_io import *
import importlib,csv,math
from collections import Counter
from PIL import ImageOps
H=importlib.import_module('02_fluid');q=importlib.import_module('02_verify')
def color(n):
    if n=='air':return (190,209,214)
    if n=='water':return (57,132,161)
    if n=='lava':return (246,113,44)
    if n=='grass_block':return (125,154,97)
    if n in ('short_grass','fern','tall_grass'):return (125,157,90)
    if 'cherry' in n or 'petals' in n:return (226,165,180)
    if 'leaves' in n:return (72,119,83)
    if 'log' in n or 'wood' in n or 'planks' in n:return (135,106,71)
    if 'dirt_path' in n:return (176,141,91)
    if 'moss' in n:return (113,130,99)
    if 'sand' in n:return (216,196,143)
    if 'terracotta' in n:return (173,107,81)
    if 'basalt' in n or 'blackstone' in n:return (78,76,78)
    if n in ('dirt','mud','coarse_dirt','podzol'):return (122,102,81)
    if 'sulfur' in n:return (196,177,96)
    if 'brick' in n:return (149,150,144)
    if n=='smooth_stone':return (190,192,184)
    if 'snow' in n:return (220,230,228)
    return (137,139,132)
pal=np.array([color(n) for n in names])
fields=ROOT/'통합월드_W05/QA/actual'
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n)
def report():
    hg=np.load(fields/'height.npy',mmap_mode='r').copy();gg=np.load(fields/'ground.npy',mmap_mode='r').copy()
    tt=np.load(fields/'topid.npy',mmap_mode='r').copy();fg=np.load(fields/'fluid.npy',mmap_mode='r').copy()
    log=[];rc=Counter();protected=Counter();namesarr=np.array(names)
    wet=np.array([n in ('water','lava') for n in names])
    wood=np.array([n.startswith(('spruce_','stripped_spruce_')) for n in names])
    for rp in sorted((WORLD/REG).glob('*.mca')):
        a=(OLD/REG/rp.name).read_bytes();b=rp.read_bytes()
        if a==b:continue
        rx,rz=map(int,rp.stem.split('.')[1:])
        for i in range(1024):
            old=payload(a,i);new=payload(b,i)
            if new==old:continue
            r=parse(zlib.decompress(new));v,bio=volumes(r);prev,ob=volumes(parse(zlib.decompress(old)))
            cx,cz=rx*32+i%32,rz*32+i//32;assert (cx,cz)==(r['xPos'][1],r['zPos'][1]);yy=319-np.argmax((v!=0)[::-1],axis=0)
            zz,xx=np.mgrid[:16,:16];sl=np.s_[cz*16:cz*16+16,cx*16:cx*16+16]
            hg[sl]=yy;gg[sl]=surface(v);tt[sl]=v[yy+64,zz,xx];w=wet[v];fg[sl]=np.where(w.any(axis=0),319-np.argmax(w[::-1],axis=0),-64)
            diff=(v!=prev);columns=diff.any(axis=0);n=int(diff.sum())
            gx=cx*16+xx;gz=cz*16+zz
            for tag,mask in [('성채',(gx>=4295)&(gx<=4554)&(gz>=490)&(gz<=704)),('벚꽃연못',(gx>=1864)&(gx<=1901)&(gz>=3850)&(gz<=3878)),('벚꽃나무',(gx>=1893)&(gx<=1936)&(gz>=3848)&(gz<=3887))]:
                protected[tag]+=int(diff[:,mask].sum())
            for x0,z0,x1,z1 in importlib.import_module('02_shelves').BRIDGES:
                m=(gx>=x0)&(gx<=x1)&(gz>=z0)&(gz<=z1)
                if m.any():protected['바람교목재']+=int((diff[:,m]&wood[prev[:,m]]).sum())
            log.append([rp.name,cx,cz,n,int(columns.sum()),int((bio!=ob).sum())]);rc[rp.name]+=1
    with (OUT/'QA/02_최종_변경청크.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['리전','청크X','청크Z','변경블록','변경지면열','변경바이옴셀']);w.writerows(log)
    oldh=np.load(fields/'height.npy',mmap_mode='r');oldt=np.load(fields/'topid.npy',mmap_mode='r')
    def plate(label,box,section,zoom=48):
        x0,z0,x1,z1=box;sl=np.s_[z0:z1+1,x0:x1+1];px,pz=section
        ims=Image.new('RGB',(1140,855),'#1c282a');d=ImageDraw.Draw(ims)
        d.text((19,9),label,fill='white',font=font(24))
        d.text((1140-410,17),f'X {x0}–{x1}   Z {z0}–{z1}    북쪽 ↑',font=font(15),fill='#abc7c3')
        sy=max(30,int(min(oldh[pz,px],hg[pz,px]))-36);ey=min(319,max(sy+59,int(max(hg[pz,px],oldh[pz,px]))+28))
        for j,(h,t,world) in enumerate([(oldh,oldt,OLD),(hg,tt,WORLD)]):
            off=18+565*j
            v=h[sl].astype(float);dz,dx=np.gradient(v);shade=np.clip(.92-.14*dx-.20*dz,.44,1.24);rgb=pal[t[sl]]*shade[:,:,None]
            im=Image.fromarray(np.uint8(np.clip(rgb,0,255)));im.thumbnail((548,330),Image.Resampling.LANCZOS)
            # Scale to fit without changing geographic aspect.
            scale=min(548/im.width,330/im.height);im=im.resize((int(im.width*scale),int(im.height*scale)),Image.Resampling.NEAREST)
            ims.paste(im,(off+(548-im.width)//2,80+(330-im.height)//2));d.text((off,45),'W05   편집 전' if j==0 else 'W07   최종 저장본',font=font(17),fill='#dce6df')
            for k in (0,1):
                bb=(px-zoom,pz,px+zoom,pz) if k==0 else (px,pz-zoom,px,pz+zoom)
                s=H.slab(world,bb,sy,ey);s=s[:,0,:] if k==0 else s[:,:,0]
                im=Image.fromarray(pal[s[::-1]].astype('u1')).resize((265,118),Image.Resampling.NEAREST)
                ims.paste(im,(off+278*k,466));d.text((off+278*k,437),'서 → 동 단면' if k==0 else '북 → 남 단면',font=font(14),fill='#abc7c3')
            step=max(1,math.ceil(max(v.shape)/450));hh=v[::step,::step];colors=rgb[::step,::step]
            camera=Image.new('RGB',(548,204),'#c3d4d5');painter=ImageDraw.Draw(camera)
            zz,xx=np.indices(hh.shape);ang=.31
            vx=xx*math.cos(ang)-zz*math.sin(ang);depth=xx*math.sin(ang)+zz*math.cos(ang)
            vy=depth*.58-(hh-hh.min())*.77/step
            sc=min(530/max(1,np.ptp(vx)),190/max(1,np.ptp(vy)))
            u=(vx-vx.min())*sc+9;vv=(vy-vy.min())*sc+7;radius=max(1,int(math.ceil(sc*.7)))
            order=np.argsort(depth,axis=None)
            cast=np.uint8(np.clip(colors,0,255)).reshape(-1,3);ux=u.ravel().astype(int);uz=vv.ravel().astype(int)
            for ix in order:
                px0,py0=int(ux[ix]),int(uz[ix]);painter.rectangle((px0-radius,py0-radius//2,px0+radius,py0+radius+1),fill=tuple(cast[ix]))
            ims.paste(camera,(off,620));d.text((off,590),'저장 표면 사선 조감',font=font(14),fill='#abc7c3')
        d.text((19,830),f'단면 중심 X {px}, Z {pz}   ·   Y {sy}–{ey}   ·   1열 = 1블록, 재질색은 판독용',font=font(15),fill='#dce6df')
        out=OUT/'Preview/02_최종';out.mkdir(exist_ok=True);ims.save(out/(label+'.png'))
    for label,box,section in [
        ('학원과 석교',(1708,4336,1956,4504),(1850,4430)),('중앙 협곡과 제단',(1748,3675,1824,3970),(1785,3800)),('제단 해자',(1765,3777,1808,3822),(1785,3800)),('서봉 등반로',(1620,3570,1775,4005),(1707,3718)),('동봉과 사토리 연못',(1795,3565,1948,3999),(1844,3865)),('바람 W 고원',(4280,1760,4710,2140),(4506,1814)),('바람 S 고원',(4870,2080,5255,2350),(5080,2310)),('바람 SE 고원',(5200,1930,5630,2265),(5420,2145)),('포니섬',(4280,4320,4880,4955),(4518,4578)),('네 섬과 항로',(2480,3800,4970,5040),(3398,4351)),('버려진 섬',(2510,4090,3150,4790),(2870,4485)),('아칼라',(3060,3880,3730,4660),(3430,4351)),('멜레멜레',(3660,4050,4310,4780),(3999,4505)),('로비 서문과 산록',(2240,3360,2380,3480),(2316,3423)),('로비 북동문',(3750,2575,3840,2660),(3795,2617)),('바람 협곡',(4765,2000,4850,2088),(4808,2045)),('사막 북서 진입로',(4170,2745,4270,2815),(4221,2775)),('북측 통로',(1750,3380,1840,3565),(1799,3470)),('늪측 통로',(1710,4020,1870,4390),(1790,4180))]:
        plate(label,box,section,18 if label=='제단 해자' else 48)
    for i,(x,z,u,v) in enumerate([(1729,616,1822,699),(323,1391,446,1479),(1665,1692,1791,1779)],1):
        plate('미니화산 '+str(i),(x-108,z-86,x+108,z+86),(x,z));plate('온천 '+str(i),(u-112,v-90,u+110,v+88),(u,v))
    orig=0
    for ln in (OUT/'QA/W05_원본_SHA256.txt').read_text(encoding='utf-8-sig').splitlines():
        if not ln or ln.startswith('#'):continue
        name,size,sha=ln.split('\t');p=OLD/name;assert p.stat().st_size==int(size) and hashlib.sha256(p.read_bytes()).hexdigest()==sha;orig+=1
    sea=importlib.import_module('02_islands');mask=(sea.owner==12)&(fg==66)&(gg<66);dep=66-gg[mask]
    # Independently flood dry columns at sea level. Each island must be a separate
    # component and may not touch continental or another island's dry shore.
    coast=(gg>=62)&~np.isin(tt,[i for i,n in enumerate(names) if n=='water'])
    west,south=2200,3750;localmask=coast[south:5401,west:5301]
    group=Image.fromarray(np.uint8(localmask)*255).copy();owner=sea.dest[south:5401,west:5301]
    distinct={}
    for k in (11,10,9,8):
        zz,xx=np.where((owner==k)&localmask);j=len(xx)//2;ImageDraw.floodfill(group,(int(xx[j]),int(zz[j])),k)
        component=np.asarray(group)==k
        distinct[str(k)]=dict(area=int(component.sum()),touches_other=bool(np.any(component&((owner!=k)&(owner!=0)))),touches_box=bool(component[[0,-1],:].any() or component[:,[0,-1]].any()))
    stats=dict(island_components=distinct,regions=len(rc),chunks=len(log),blocks=sum(r[3] for r in log),columns=sum(r[4] for r in log),biomes=sum(r[5] for r in log),protected=protected,original_hashes=orig,swamp_depth={int(i):int(n) for i,n in zip(*np.unique(dep,return_counts=True))})
    print(stats);(OUT/'QA/02_최종_수치.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':report()


