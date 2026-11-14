from shared import *
from inspect_maps import color
import zipfile,io
def write():
    cache=Q/'view_cache'
    jar=Path(os.environ['APPDATA'])/'.minecraft/versions/26.2/26.2.jar'
    with zipfile.ZipFile(jar) as zipf, (cache/'materials.bin').open('wb') as out:
        out.write(struct.pack('>i',len(names)))
        for idx,(p,n) in enumerate(zip(pal,names)):
            props=p.get('Properties',{});plant=n in ('short_grass','tall_grass','short_dry_grass','tall_dry_grass','fern','large_fern','dead_bush','vine','sugar_cane','blue_orchid','dandelion','poppy','peony','lilac','rose_bush','sunflower','firefly_bush','cornflower','allium','azure_bluet','oxeye_daisy','seagrass') or n.endswith('_tulip')
            flags=(1 if n=='water' else 2 if plant else 3 if 'leaves' in n else 4 if n=='snow' or n=='dirt_path' or n.endswith('_slab') else 5 if n.endswith('_fence') else 0)
            level=(int(props.get('layers','1'))/8 if n=='snow' else .9375 if n=='dirt_path' else .5 if n.endswith('_slab') else 1)
            tint=1 if n in ['grass_block','short_grass','tall_grass','fern','large_fern','vine','sugar_cane'] else 2 if 'leaves' in n and 'cherry' not in n else 0
            out.write(struct.pack('>iifi',flags,tint,level,int(n=='grass_block')))
            for face in ['side','top']:
                t=n
                if n in ['grass_block','podzol','dirt_path']:t=n+'_'+face
                if n in ['water','lava']:t=n+'_still'
                if n in ['large_fern','tall_grass','lilac','rose_bush','tall_dry_grass','peony']:t=n+('_top' if props.get('half')=='upper' else '_bottom')
                if n=='sunflower':t='sunflower_front' if props.get('half')=='upper' else 'sunflower_bottom'
                if n.endswith('_wood'):t=n.replace('_wood','_log')
                if n.endswith('_log') and face=='top':t=n+'_top'
                if n.endswith('_fence') or n.endswith('_stairs') or n.endswith('_slab'):
                    t=n.rsplit('_',1)[0];t=t+'_planks' if t in ['spruce','dark_oak','oak'] else (t+'s' if t in ['stone_brick','deepslate_tile'] else t)
                if n in ['snow','snow_block']:t='snow'
                path=f'assets/minecraft/textures/block/{t}.png'
                if path in zipf.namelist():
                    img=Image.open(io.BytesIO(zipf.read(path))).convert('RGBA');img=img.crop((0,0,img.width,img.width)).resize((16,16),Image.Resampling.BOX)
                else:img=Image.new('RGBA',(16,16),color(n)+(255,))
                out.write(img.tobytes())
    np.asarray(mmap(OUT3/'Editing/island.npy')[3830:4900,2490:4920]).tofile(cache/'islands.bin')
if __name__=='__main__':write()
