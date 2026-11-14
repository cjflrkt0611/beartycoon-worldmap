"""Patch existing F6 garden flowers, preserving all unrelated chunk states."""
from pathlib import Path
import sys, copy, gzip, json, zlib, struct, shutil, hashlib
import numpy as np

D=Path(__file__).resolve().parent
SRC=D.parent/'BearTycoon_F6_Alola'
sys.path.insert(0,str(SRC/'WorldPainter'))
from nbt_codec import parse, serialize
W=D/'Minecraft/BearTycoon_F7_Sunflowers'
a=np.load(SRC/'WorldPainter/terrain_data.npz')
mask=(a['islands']==2)&a['flowers'].astype(bool)
FLOWERS={'minecraft:'+n for n in ['dandelion','oxeye_daisy','cornflower','poppy','allium','azure_bluet','red_tulip','orange_tulip','white_tulip','pink_tulip','lily_of_the_valley','blue_orchid','wither_rose','torchflower']}

def decode(bs):
    pal=bs['palette'][1][1]
    if len(pal)==1:return np.zeros(4096,dtype=np.int32)
    bits=max(4,(len(pal)-1).bit_length()); per=64//bits
    words=np.asarray(bs['data'][1],dtype=np.int64).view(np.uint64)
    return ((words[:,None]>>(np.arange(per,dtype=np.uint64)*np.uint64(bits)))&np.uint64((1<<bits)-1)).ravel()[:4096].astype(np.int32)

def encode(values,bs):
    pal=bs['palette'][1][1];bits=max(4,(len(pal)-1).bit_length());per=64//bits
    words=np.pad(values,(0,(-len(values))%per)).reshape(-1,per).astype(np.uint64)
    words=np.bitwise_or.reduce(words<<(np.arange(per,dtype=np.uint64)*np.uint64(bits)),axis=1)
    bs['data']=(12,words.view(np.int64).tolist())

def palette_id(bs,state):
    pal=bs['palette'][1][1]
    if state not in pal:pal.append(state)
    return pal.index(state)

def sunflower(half):
    return {'Name':(8,'minecraft:sunflower'),'Properties':(10,{'half':(8,half)})}

def load_chunk(raw,i):
    loc=int.from_bytes(raw[i*4:i*4+4],'big'); off=loc>>8
    if not off:return None,None
    p=off*4096;n=int.from_bytes(raw[p:p+4],'big');assert raw[p+4]==2
    return raw[p:p+4+n],parse(zlib.decompress(raw[p+5:p+4+n]))

def states(root):
    return {s['Y'][1]:s['block_states'][1] for s in root['sections'][1][1]}

changes=[];old_counts={};regions_changed=0;chunks_changed=0;records_unchanged=0
srcworld=SRC/'Minecraft/BearTycoon_F6_Alola'
shutil.copytree(srcworld,W,dirs_exist_ok=True)
reg=W/'dimensions/minecraft/overworld/region'
for rp in sorted(reg.glob('*.mca')):
    raw=rp.read_bytes(); out=bytearray(raw[:8192]); changed_region=False
    for i in range(1024):
        record,root=load_chunk(raw,i)
        if root is None:continue
        cx=root['xPos'][1];cz=root['zPos'][1]
        local=mask[cz*16:cz*16+16,cx*16:cx*16+16]
        replacements=[]
        if local.shape==(16,16) and local.any():
            sections=states(root); arrays={sy:decode(bs) for sy,bs in sections.items()}
            for sy,bs in sections.items():
                pal=bs['palette'][1][1]
                targets=[k for k,p in enumerate(pal) if p['Name'][1] in FLOWERS]
                if not targets:continue
                for idx in np.flatnonzero(np.isin(arrays[sy],targets)):
                    ly=int(idx)//256;lz=(int(idx)%256)//16;lx=int(idx)%16
                    if not local[lz,lx]:continue
                    y=sy*16+ly; usy=(y+1)//16;ui=((y+1)%16)*256+lz*16+lx
                    assert usy in sections,'Upper section missing'
                    above=sections[usy]['palette'][1][1][int(arrays[usy][ui])]['Name'][1]
                    assert above=='minecraft:air' or above.endswith('_leaves'),(cx,cz,y,lx,lz,'obstructed',above)
                    by=y-1;bsy=by//16;bi=(by%16)*256+lz*16+lx
                    support=sections[bsy]['palette'][1][1][int(arrays[bsy][bi])]['Name'][1]
                    assert support in {'minecraft:grass_block','minecraft:dirt','minecraft:coarse_dirt','minecraft:rooted_dirt','minecraft:podzol','minecraft:moss_block'},support
                    old=pal[int(arrays[sy][idx])]['Name'][1]
                    replacements.append((sy,int(idx),usy,ui,old,cx*16+lx,y,cz*16+lz,above))
            if replacements:
                changed_sections=set()
                for sy,idx,usy,ui,old,x,y,z,above in replacements:
                    arrays[sy][idx]=palette_id(sections[sy],sunflower('lower'))
                    arrays[usy][ui]=palette_id(sections[usy],sunflower('upper'))
                    changed_sections.update([sy,usy]);old_counts[old]=old_counts.get(old,0)+1
                    changes.append([x,y,z,old,above])
                for sy in changed_sections:encode(arrays[sy],sections[sy])
                # Existing F6 exports have empty heightmaps. Require this before adding tall plants.
                assert not root.get('Heightmaps',(10,{}))[1], 'Nonempty heightmaps need explicit recomputation'
                payload=zlib.compress(serialize(root),5)
                record=struct.pack('>I',len(payload)+1)+b'\x02'+payload
                chunks_changed+=1;changed_region=True
        if not replacements:records_unchanged+=1
        record+=bytes((-len(record))%4096)
        sectors=len(record)//4096;assert sectors<256
        out[i*4:i*4+4]=((len(out)//4096<<8)|sectors).to_bytes(4,'big');out.extend(record)
    if changed_region:rp.write_bytes(out);regions_changed+=1

# Independent readback: compare every section voxel and all non-section NBT data.
expected={(x,y,z):(old,above) for x,y,z,old,above in changes};lower=upper=0;verified=0;remaining=0
for rp in sorted(reg.glob('*.mca')):
    before=(srcworld/'dimensions/minecraft/overworld/region'/rp.name).read_bytes();after=rp.read_bytes()
    for i in range(1024):
        brec,b=load_chunk(before,i);arec,r=load_chunk(after,i)
        if b is None:assert r is None;continue
        verified+=1
        if brec==arec:continue
        cx=b['xPos'][1];cz=b['zPos'][1]
        bc=copy.deepcopy(b);rc=copy.deepcopy(r)
        bs=states(bc);rs=states(rc)
        for sy in bs:
            bv=decode(bs[sy]);rv=decode(rs[sy]);bp=bs[sy]['palette'][1][1];rpals=rs[sy]['palette'][1][1]
            for idx in range(4096):
                old=bp[int(bv[idx])];new=rpals[int(rv[idx])]
                if old==new:continue
                x=cx*16+idx%16;z=cz*16+(idx%256)//16;y=sy*16+idx//256
                if (x,y,z) in expected:
                    assert old['Name'][1]==expected[x,y,z][0] and new==sunflower('lower');lower+=1
                else:
                    assert (x,y-1,z) in expected and old['Name'][1]==expected[x,y-1,z][1] and new==sunflower('upper');upper+=1
            # Only block_states may change; section lighting/biomes and every other tag preserved.
        for sec in bc['sections'][1][1]:sec.pop('block_states',None)
        for sec in rc['sections'][1][1]:sec.pop('block_states',None)
        assert bc==rc, 'Unrelated NBT modification'
assert len(changes)>0 and lower==upper==len(changes)
for p in srcworld.rglob('*'):
    if p.is_file() and p.suffix!='.mca':assert p.read_bytes()==(W/p.relative_to(srcworld)).read_bytes()
report={'source':'F6','output':'F7 Sunflowers (local layout unchanged)','arc_layout_selected':'B semicircle, global placement pending','garden_mask':'islands == 2 AND flowers','replaced_plants':len(changes),'original_flowers':old_counts,'sunflower_lower':lower,'sunflower_upper':upper,'changed_regions':regions_changed,'changed_chunks':chunks_changed,'unchanged_chunk_records':records_unchanged,'all_chunks_readback':verified,'unexpected_block_or_nbt_changes':0,'non_region_files_unchanged':True,'heightmaps_empty_preserved':True,'game_client_run':False,'long_tick_test':False,'note':'LevelName remains F6 to preserve level.dat. F7 is the enclosing directory name.'}
report['leaf_blocks_trimmed_for_upper_half']=sum(above.endswith('_leaves') for x,y,z,old,above in changes)
(D/'Verification').mkdir(exist_ok=True)
(D/'Verification/flower_changes.json').write_text(json.dumps(changes,ensure_ascii=False),encoding='utf-8')
(D/'Verification/sunflower_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
