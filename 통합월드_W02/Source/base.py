"""W02 uses the W01 save, global coordinates and block-state codec as immutable inputs."""
from pathlib import Path
import sys, json, gzip, zlib, struct, hashlib, os
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parents[1]
BASE = OUT.parent / '통합월드_W01'
sys.path[:0] = [str(BASE/'Source'), str(BASE/'Source/.deps')]
import numpy as np
from common import parse, serialize, key, unplain, decode, packed, SOURCES
from export_world import local
EDIT = OUT/'Editing'
QA = OUT/'QA'
PREVIEW = OUT/'Preview'
E = BASE/'Editing'
OLD = BASE/'Minecraft/BearTycoon_W01_6000'
NEW = OUT/'Minecraft/BearTycoon_W02_6000'
REG = Path('dimensions/minecraft/overworld/region')
def js(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def mmap(p):
    return np.load(p,mmap_mode='r')
def field(name):
    return mmap(E/(name+'.npy'))
def before(name):
    return mmap(BASE/'QA'/('actual_'+name+'.npy'))
def digest(data):
    return hashlib.sha256(data).hexdigest()
pal = js(E/'palette.json')
states = [unplain(p) for p in pal]
biomes = js(E/'biomes.json')
state_index = {key(s):i for i,s in enumerate(states)}
names = [p['Name'].split(':')[-1] for p in pal]
native = js(E/'native_names.json')
def getid(n):
    return native[n] if n in native else names.index(n)
def payload(raw,i):
    loc = int.from_bytes(raw[i*4:i*4+4],'big')
    if not loc: return None
    pos=(loc>>8)*4096
    size=int.from_bytes(raw[pos:pos+4],'big'); assert 0<size<=((loc&255)*4096-4) and raw[pos+4]==2
    return raw[pos+5:pos+4+size]
def volumes(root):
    v=np.zeros((384,16,16),np.uint16); b=np.zeros((96,4,4),np.uint16)
    for s in root['sections'][1][1]:
        sy=s['Y'][1]+4
        for prop,out,lookup,n,width,minimum in [('block_states',v,state_index,4096,16,4),('biomes',b,biomes,64,4,1)]:
            bs=s[prop][1]; palette=bs['palette'][1][1]
            lut=[lookup[key(p)] for p in palette] if minimum==4 else [lookup.index(p) for p in palette]
            target=out[sy*width:(sy+1)*width]
            if len(lut)==1: target[:]=lut[0]
            else: target[:]=np.asarray(lut,np.uint16)[decode(bs,n,minimum)].reshape(target.shape)
    return v,b
def one_chunk(world,x,z):
    raw=(world/REG/f'r.{x//512}.{z//512}.mca').read_bytes()
    index=(z//16%32)*32+x//16%32
    return volumes(parse(zlib.decompress(payload(raw,index))))[0]
def stage(name,shape,dtype):
    return np.lib.format.open_memmap(EDIT/(name+'.npy'),mode='w+',dtype=dtype,shape=shape)

def threshold_blocks():
    """Only these explicit W01 masonry/air cells may differ inside a ruin footprint."""
    by_chunk={}
    for route in js(EDIT/'trails.json'):
        x,y,z=route['threshold_xyz']
        for zz,floor in [(z-1,y-1),(z,y)]:
            for xx in range(x-2,x+3):
                for yy in range(floor,floor+5):
                    assert field_owner()[zz,xx]==0
                    k=getid('mossy_cobblestone') if yy==floor else 0
                    by_chunk.setdefault((xx//16,zz//16),[]).append((xx,yy,zz,k))
    return by_chunk

from functools import lru_cache
@lru_cache(maxsize=1)
def field_owner():
    return field('owner')

def pier_floor(z):
    # The landward road already stands at Y75. The last steps reach the boat.
    return int(np.interp(z,[4270,4275,4311,4346,4358,4360],[75,75,67,67,63,63]).round())

def pier_blocks():
    by_chunk={};ground=field('height')
    for z in range(4275,4361):
        floor=pier_floor(z)
        for x in range(3446,3455):
            assert field_owner()[z,x]==0
            ys={floor:getid('dark_oak_planks'),**{y:0 for y in range(floor+1,floor+5)}}
            if floor>67:
                depth=int(ground[z,x])-67
                ys[67]=getid('dirt') if depth>=0 else 0
            for y,k in ys.items():by_chunk.setdefault((x//16,z//16),[]).append((x,y,z,k))
    return by_chunk
