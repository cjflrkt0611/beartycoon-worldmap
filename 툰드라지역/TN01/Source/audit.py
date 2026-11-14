"""Read-only project inventory and direct Anvil column probes. Run from any directory."""
from pathlib import Path
import csv,gzip,json,re,struct,zlib,hashlib
import numpy as np
from nbt_codec import parse
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parents[1];QA=HERE/'QA'
def save(name,val): (QA/name).write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding='utf8')
def getchunk(w,cx,cz):
    p=w/f'dimensions/minecraft/overworld/region/r.{cx//32}.{cz//32}.mca'
    with p.open('rb') as f:
        f.seek(((cz%32)*32+cx%32)*4); off=int.from_bytes(f.read(4),'big')>>8
        if not off: raise ValueError((w,cx,cz))
        f.seek(off*4096);n=int.from_bytes(f.read(4),'big');assert f.read(1)==b'\x02'
        return parse(zlib.decompress(f.read(n-1)))
def decode(t,kind):
    palette=t['palette'][1][1]
    if kind=='block_states': names=[b['Name'][1].removeprefix('minecraft:') for b in palette];n=16;bits=max(4,(len(names)-1).bit_length())
    else: names=palette;n=4;bits=max(1,(len(names)-1).bit_length())
    if len(names)==1: return names,np.zeros((n,n,n),np.uint8)
    v=np.array(t['data'][1],dtype=np.int64).view('uint64');i=np.arange(n**3);per=64//bits
    return names,((v[i//per]>>((i%per*bits).astype(np.uint64)))&((1<<bits)-1)).reshape(n,n,n)
def column(w,x,z):
    c=getchunk(w,x//16,z//16);col={};bio={}
    for s in c['sections'][1][1]:
        sy=s['Y'][1]
        if 'block_states' not in s:continue
        pal,idx=decode(s['block_states'][1],'block_states')
        col.update({sy*16+j:pal[k] for j,k in enumerate(idx[:,z%16,x%16])})
        if 'biomes' in s:
            bp,bi=decode(s['biomes'][1],'biomes');bio.update({sy*4+j:bp[k] for j,k in enumerate(bi[:,(z%16)//4,(x%16)//4])})
    solid=lambda b: b not in ('air','cave_air','void_air','snow','water','short_grass','tall_grass','fern','large_fern','leaf_litter','dead_bush','poppy','dandelion','oxeye_daisy') and not b.endswith(('_log','_leaves','_sapling','_flowers'))
    y=max(k for k,b in col.items() if solid(b));return dict(x=x,y=y,z=z,surface=col[y],above=col.get(y+1),biome=bio.get(y//4),chunkDV=c['DataVersion'][1])
def main():
    files=sorted(p for p in ROOT.rglob('*') if p.is_file() and not p.is_relative_to(HERE) and not any(a in ('__pycache__','.git') for a in p.parts) and not (p.parent==HERE.parent and p.suffix=='.zip'))
    def role(p):
        if p.name.startswith('.r.') and p.suffix!='.mca':return '실행 폴더 내부 임시 파일'
        if p.name=='level.dat' or 'dimensions' in p.parts or 'datapacks' in p.parts or p.name=='world_gen_settings.dat' or p.name=='icon.png':return '실행 월드'
        if p.suffix=='.world':return 'WorldPainter 편집본'
        if p.name=='설원 성채와 얼어붙은 협곡 다리.png':return '기준 이미지'
        if p.suffix=='.zip':return '과거 소스 보관'
        if p.suffix in ('.py','.js','.java'):return '생성·후처리·검수 소스'
        if p.suffix=='.md':return '기준·설정·안내 문서'
        if 'Preview' in p.parts or 'QA' in p.parts or 'Verification' in p.parts or re.search(r'valid|verif|metrics|readback|report|result|check|stats',p.name,re.I):return '검수·측정·미리보기'
        return '설정·마스크·편집 보조 데이터'
    with (QA/'input_inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f);out.writerow(['relative_path','category','bytes']);out.writerows((p.relative_to(ROOT),role(p),p.stat().st_size) for p in files)
    worlds={};wp={}
    for p in files:
        if p.suffix=='.world':
            with gzip.open(p) as f:data=f.read(200000)
            keys=[s.decode(errors='replace') for s in re.findall(rb'BearTycoon[A-Za-z0-9_ -]+',data)[:8]]
            wp[p.parent.parent.name]={'path':str(p.relative_to(ROOT)),'stream_HEADER':data[:4].hex(),'embedded_ids':keys}
        if p.name!='level.dat':continue
        w=p.parent;ld=parse(gzip.decompress(p.read_bytes()))['Data'][1];regions=list(w.rglob('*.mca'));chunks=[]
        for r in regions:
            _,rx,rz,_=r.name.split('.')
            with r.open('rb') as f:header=f.read(4096)
            chunks.extend((int(rx)*32+i%32,int(rz)*32+i//32) for i in range(1024) if int.from_bytes(header[4*i:4*i+4],'big'))
        xy=np.array(chunks);c=getchunk(w,*map(int,xy[0]));worlds[w.name]=dict(path=str(w.relative_to(ROOT)),level_name=ld['LevelName'][1],level_DV=ld['DataVersion'][1],sample_chunk_DV=c['DataVersion'][1],regions=len(regions),chunks=len(chunks),canvas=[(xy.min(axis=0)*16).tolist(),(xy.max(axis=0)*16+15).tolist()])
        pts=[]
        if '_B3_' in w.name:pts=[(829,1204),(959,1213),(1205,1159),(1333,1121),(935,745),(0,160),(64,192),(260,1500)]
        if '_A_v11' in w.name:
            a=np.load(next(ROOT.glob('로비*/**/route_samples.npz')))
            for k in a.files:
                if k.endswith('_path'):pts.extend([tuple(map(int,np.rint(v))) for v in a[k][[0,5,-6,-1]]])
        if '_T08_' in w.name:pts=[(x,z) for x in (768,1024,1280,1440,1520) for z in (0,31,80)]+[(747,660),(880,624),(728,703)]
        worlds[w.name]['probes']=[column(w,*v) for v in pts]
    save('input_worlds.json',worlds);save('input_wp_streams.json',wp)
    print(json.dumps({k:(v['level_DV'],v['sample_chunk_DV'],[(t['x'],t['y'],t['z'],t['surface']) for t in v['probes']]) for k,v in worlds.items()},ensure_ascii=False));print(wp)
if __name__=='__main__':main()

