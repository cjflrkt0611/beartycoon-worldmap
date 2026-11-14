"""Lossless region patching. Reuse the project's 26.2 palette and NBT codec."""
from pathlib import Path
import sys, struct, zlib, hashlib, json, gzip
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parent
sys.path.insert(0,str(ROOT/'통합월드_W02/Source'))
from base import payload, parse, serialize, volumes, states, state_index, names, REG, getid, local, packed, key
from common import state
from audit_sources import NATURAL
OLD=ROOT/'통합월드_W05/Minecraft/BearTycoon_W05_6000'
WORLD=OUT/'Minecraft/BearTycoon_W07_6000'
if 'smooth_stone' not in names:
    p=state('smooth_stone')
    state_index[key(p)]=len(states)
    states.append(p)
    names.append('smooth_stone')
ground_ids=np.array([n in NATURAL or n.endswith('_terracotta') for n in names])
def surface(v):
    return 319-np.argmax(ground_ids[v][::-1],axis=0)
def chunk(raw,i):
    return parse(zlib.decompress(payload(raw,i)))
def region_path(world,rx,rz):
    return world/REG/f'r.{rx}.{rz}.mca'
def digest(a):
    return hashlib.sha256(a.tobytes()).hexdigest()
def edit_area(label,box,edit):
    xmin,zmin,xmax,zmax=box
    rows=[]; changes={}
    before=np.zeros((zmax-zmin+1,xmax-xmin+1),np.int16); after=before.copy()
    for rz in range(zmin//512,zmax//512+1):
        for rx in range(xmin//512,xmax//512+1):
            path=region_path(WORLD,rx,rz); raw=path.read_bytes()
            expected={}; patches={}
            for cz in range(max(rz*32,zmin//16),min(rz*32+31,zmax//16)+1):
                for cx in range(max(rx*32,xmin//16),min(rx*32+31,xmax//16)+1):
                    i=32*(cz%32)+cx%32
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
                    newg=surface(v)
                    zs=slice(max(0,zmin-cz*16),min(16,zmax-cz*16+1)); xs=slice(max(0,xmin-cx*16),min(16,xmax-cx*16+1))
                    after[cz*16+zs.start-zmin:cz*16+zs.stop-zmin,cx*16+xs.start-xmin:cx*16+xs.stop-xmin]=newg[zs,xs]
                    delta=v!=old
                    if not delta.any():continue
                    for tag in ('fluid_ticks','block_ticks','block_entities'):
                        arr=root[tag][1][1]
                        for e in arr[:]:
                            x,y,z=[e[k][1] for k in ('x','y','z')]
                            if delta[y+64,z%16,x%16]:
                                if tag=='block_entities': raise ValueError(('occupied',x,y,z))
                                arr.remove(e)
                    for s in root['sections'][1][1]:
                        n=s['Y'][1]+4; sl=slice(n*16,n*16+16)
                        if delta[sl].any():s['block_states']=(10,local(v[sl],states))
                    assert set(root['Heightmaps'][1])=={'WORLD_SURFACE'}
                    root['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(384-np.argmax((v!=0)[::-1],axis=0),9))
                    patches[i]=zlib.compress(serialize(root),5); expected[i]=(digest(v),digest(b))
                    rows.append([cx,cz,int(delta.sum())])
            if patches:
                data=bytearray(raw[:8192])
                for i in range(1024):
                    oldloc=int.from_bytes(raw[i*4:i*4+4],'big')
                    if not oldloc: continue
                    if i in patches:
                        rec=struct.pack('>IB',1+len(patches[i]),2)+patches[i];rec+=bytes(-len(rec)%4096)
                    else:
                        start=(oldloc>>8)*4096;rec=raw[start:start+(oldloc&255)*4096]
                    data[i*4:i*4+4]=struct.pack('>I',(len(data)//4096<<8)+len(rec)//4096); data.extend(rec)
                tmp=path.with_suffix('.stage02');tmp.write_bytes(data); check=tmp.read_bytes()
                for i in range(1024):
                    if i in expected:
                        a,b=volumes(chunk(check,i));assert (digest(a),digest(b))==expected[i]
                    else: assert payload(check,i)==payload(raw,i)
                assert path.read_bytes()==raw
                tmp.replace(path);changes[path.name]=len(expected)
    (OUT/f'QA/02_{label}_청크.json').write_text(json.dumps(dict(regions=changes,chunks=rows),ensure_ascii=False),encoding='utf8')
    return before,after
def plot(label,a,b,box,section):
    font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',18)
    canvas=Image.new('RGB',(1000,480),'#182122');d=ImageDraw.Draw(canvas)
    low=min(a.min(),b.min());high=max(a.max(),b.max()); high=max(high,low+1)
    for j,h in enumerate([a,b]):
        h=h.astype(float);gz,gx=np.gradient(h);shade=np.clip(.75-.16*gx-.21*gz,.48,1.18)
        t=(h-low)/(high-low);rgb=np.stack([95+100*t,135+48*t,94+32*t],axis=2)*shade[:,:,None]
        im=Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((470,290),Image.Resampling.NEAREST)
        x=15+j*500;canvas.paste(im,(x,42)); d.text((x,9),['편집 전','저장 후'][j],font=font,fill='white')
        line=h[section-box[1]];d.line([(x+i*469/(len(line)-1),445-76*(v-low)/(high-low)) for i,v in enumerate(line)],fill='#d5bf86',width=2)
    d.text((15,336),f'지반 단면  Z {section}   ·   X {box[0]}–{box[2]}   ·   Y {low}–{high}',font=font,fill='white')
    canvas.save(OUT/f'Preview/02_{label}_전후.png')
