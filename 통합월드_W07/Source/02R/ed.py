"""Region patcher for the 2단계 rework, adapted from ChatGPT terrain_io.edit_area (palette-robust)."""
import sys, json, struct, zlib, pathlib
sys.path.insert(0,'/home/claude/r2/scripts')
from rio import *
import numpy as np
W=pathlib.Path('/home/claude/r2/world'); LOG=pathlib.Path('/home/claude/r2/log')
W05=pathlib.Path('/mnt/user-data/outputs/W07/통합월드_W07/Minecraft/BearTycoon_W07_6000/dimensions/minecraft/overworld/region')
def ids(*ns): return {n:sid(n) for n in ns}
def gid(n,**p):
    if p: return sid(n,**p)
    if n in names: return names.index(n)
    return sid(n)
def stairs(facing,half='bottom'):
    return sid('stone_brick_stairs',facing=facing,half=half,shape='straight',waterlogged='false')
def surface(v):
    nat=nat_ids(); return 319-np.argmax(nat[v][::-1],axis=0)
def top_nonair(v):
    air=np.array([n in ('air','cave_air','void_air') for n in names]); return 319-np.argmax((~air[v])[::-1],axis=0)
_w05={}
def w05col(x,z):
    """Column (384,) of state ids from the untouched W05 copy."""
    rx,rz=x//512,z//512; cx,cz=x//16,z//16; k=(cx,cz)
    if k not in _w05:
        if len(_w05)>400: _w05.clear()
        raw=(W05/f'r.{rx}.{rz}.mca').read_bytes(); _w05[k]=volumes(chunk(raw,32*(cz%32)+cx%32))[0]
    return _w05[k][:,z%16,x%16].copy()
def edit_area(label,box,edit,chunk_hook=None):
    xmin,zmin,xmax,zmax=box; rows=[]; changes={}
    before=np.full((zmax-zmin+1,xmax-xmin+1),-99,np.int16); after=before.copy()
    for rz in range(zmin//512,zmax//512+1):
        for rx in range(xmin//512,xmax//512+1):
            path=W/f'r.{rx}.{rz}.mca'; raw=path.read_bytes(); expected={}; patches={}
            for cz in range(max(rz*32,zmin//16),min(rz*32+31,zmax//16)+1):
                for cx in range(max(rx*32,xmin//16),min(rx*32+31,xmax//16)+1):
                    i=32*(cz%32)+cx%32
                    if payload(raw,i) is None: continue
                    root=chunk(raw,i); assert (cx,cz)==(root['xPos'][1],root['zPos'][1])
                    v,b=volumes(root); old=v.copy(); g=surface(v)
                    for lz in range(16):
                        z=cz*16+lz
                        if not zmin<=z<=zmax: continue
                        for lx in range(16):
                            x=cx*16+lx
                            if not xmin<=x<=xmax: continue
                            before[z-zmin,x-xmin]=g[lz,lx]
                            edit(x,z,int(g[lz,lx]),v[:,lz,lx])
                    if chunk_hook: chunk_hook(cx,cz,v)
                    newg=surface(v)
                    for lz in range(16):
                        z=cz*16+lz
                        if zmin<=z<=zmax:
                            for lx in range(16):
                                x=cx*16+lx
                                if xmin<=x<=xmax: after[z-zmin,x-xmin]=newg[lz,lx]
                    delta=v!=old
                    if not delta.any(): continue
                    for tag in ('fluid_ticks','block_ticks','block_entities'):
                        if tag not in root: continue
                        arr=root[tag][1][1]
                        for e in arr[:]:
                            x,y,z=[e[k][1] for k in ('x','y','z')]
                            if delta[y+64,z%16,x%16]: arr.remove(e)
                    for s in root['sections'][1][1]:
                        n=s['Y'][1]+4
                        if not 0<=n<24: continue
                        sl=slice(n*16,n*16+16)
                        if delta[sl].any(): s['block_states']=(10,local(v[sl],states))
                    root['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(384-np.argmax((v!=0)[::-1],axis=0),9))
                    patches[i]=zlib.compress(serialize(root),5); expected[i]=(digest(v),digest(b))
                    rows.append([cx,cz,int(delta.sum())])
            if patches:
                data=bytearray(raw[:8192])
                for i in range(1024):
                    oldloc=int.from_bytes(raw[i*4:i*4+4],'big')
                    if not oldloc: continue
                    if i in patches:
                        rec=struct.pack('>IB',1+len(patches[i]),2)+patches[i]; rec+=bytes(-len(rec)%4096)
                    else:
                        start=(oldloc>>8)*4096; rec=raw[start:start+(oldloc&255)*4096]
                    data[i*4:i*4+4]=struct.pack('>I',(len(data)//4096<<8)+len(rec)//4096); data.extend(rec)
                tmp=path.with_suffix('.tmp'); tmp.write_bytes(data); check=tmp.read_bytes()
                for i in range(1024):
                    if i in expected:
                        a,b=volumes(chunk(check,i)); assert (digest(a),digest(b))==expected[i]
                    else: assert payload(check,i)==payload(raw,i)
                tmp.replace(path); changes[path.name]=len(expected)
    (LOG/f'{label}.json').write_text(json.dumps(dict(box=box,regions=changes,chunks=rows),ensure_ascii=False),encoding='utf8')
    print(label,'regions',changes,'chunks',len(rows),'blocks',sum(r[2] for r in rows),flush=True)
    return before,after
ORIG=pathlib.Path('/home/claude/r2/orig')
_orig={}
def origcol(x,z):
    cx,cz=x//16,z//16; k=(cx,cz)
    if k not in _orig:
        if len(_orig)>400: _orig.clear()
        raw=(ORIG/f'r.{x//512}.{z//512}.mca').read_bytes(); _orig[k]=volumes(chunk(raw,32*(cz%32)+cx%32))[0]
    return _orig[k][:,z%16,x%16].copy()
def restore_box(label,box,mask=None):
    def edit(x,z,g,col):
        if mask is not None and not mask(x,z): return
        col[:]=origcol(x,z)
    return edit_area(label,box,edit)
