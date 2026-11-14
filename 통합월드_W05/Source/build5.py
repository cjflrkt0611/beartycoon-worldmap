"""Reproducible W05 surface integration; W04 is an explicit voxel input."""
from pathlib import Path
import sys, shutil, json, zlib, struct, gzip
ROOT=Path(__file__).resolve().parents[2]
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT/'통합월드_W02/Source'),str(ROOT/'통합월드_W01/Source/.deps')]
from base import *
from scipy import ndimage as nd
OUT=Path(__file__).resolve().parents[1]; Q=OUT/'QA'; P=OUT/'Preview'; ED=OUT/'Editing'
SRC=ROOT/'통합월드_W04/Minecraft/BearTycoon_W04_6000'; DST=OUT/'Minecraft/BearTycoon_W05_6000'
for p in [Q,P,ED]:p.mkdir(parents=True,exist_ok=True)
def dump(n,v):save(Q/n,v)
def main():
    if not DST.exists():shutil.copytree(SRC,DST)
    a={k:np.load(ROOT/f'통합월드_W04/QA/actual/{k}.npy',mmap_mode='r') for k in ['ground','height','fluid','topid','biome']}
    # Exact column masks: surface work avoids water, cliffs, masonry and canopy.
    patches=[('화산 회복림',1550,1400,2100,2230,'volcanic'),('황혼 한랭림',3000,1050,3670,1510,'cold'),('툰드라 암릉 고개',4040,1280,4450,1860,'ridge'),('로비 서쪽 산록',1710,2570,2140,3240,'meadow'),('사막 건조 구릉',4110,2540,4550,2820,'dry'),('엘프 습윤 산록',1050,3430,1480,3990,'wet')]
    edits={}; records=[]; masks=np.zeros((6000,6000),'u1')
    natural=np.array([n in ['grass_block','coarse_dirt','podzol','dirt','gravel','short_grass','fern','snow'] for n in names])
    for pid,(name,x0,z0,x1,z1,kind) in enumerate(patches,1):
        s=np.s_[z0:z1,x0:x1];g=a['ground'][s];h=a['height'][s];f=a['fluid'][s];top=a['topid'][s]
        z,x=np.mgrid[z0:z1,x0:x1];u=(x-x0)/(x1-x0);v=(z-z0)/(z1-z0)
        envelope=np.sin(np.pi*u)*np.sin(np.pi*v)
        wave=.5+.23*np.sin(x/29+np.sin(z/73))+.18*np.cos(z/41-x/97)
        rough=nd.maximum_filter(g,5)-nd.minimum_filter(g,5)
        ok=(envelope>.16)&(f<g)&(g>64)&(h-g<=1)&natural[top]&(rough<=4)
        # Avoid every known road, plus its full shoulder.
        road=top==getid('dirt_path');ok&=~nd.binary_dilation(road,iterations=14)
        target=np.full(g.shape,getid('grass_block'),'u2')
        if kind=='volcanic':
            t=np.clip(v+.18*np.sin(x/103),0,1)
            target[(t<.28)&(wave>.35)]=getid('basalt');target[(t>=.28)&(t<.65)&(wave>.35)]=getid('coarse_dirt')
        elif kind=='cold':
            target[(wave>.59)&(g>86+18*v)]=getid('snow_block');target[(wave<.35)]=getid('podzol')
        elif kind=='ridge':target[wave>.56]=getid('andesite');target[wave<.24]=getid('gravel')
        elif kind=='dry':
            target[wave>.22]=getid('coarse_dirt');target[(u>.3)&(wave>.48)]=getid('gravel');target[(u>.65)&(wave>.66)]=getid('terracotta')
        elif kind=='wet':target[(wave>.6)&(g<80)]=getid('mud');target[wave<.28]=getid('podzol')
        else:target[wave>.76]=getid('coarse_dirt')
        ok&=(target!=top)
        zz,xx=np.where(ok);masks[s][ok]=pid
        for iz,ix in zip(zz.tolist(),xx.tolist()):
            gx,gz=x0+ix,z0+iz;edits.setdefault((gx//16,gz//16),[]).append((gx,int(g[iz,ix]),gz,int(target[iz,ix])))
        records.append({'name':name,'bbox_xz':[x0,z0,x1-1,z1-1],'columns':len(xx),'height_range':[int(g[ok].min()),int(g[ok].max())] if len(xx) else [],'area_before':len(xx),'area_after':len(xx),'boundary':'Editing/transition_mask.npy nonzero cells','reason':'지형 흐름에 맞춘 군락형 재질 전이; 수계·길·외벽 제외','kind':'수정','elevation_change':0})
    # Remove the three stray non-sunflower flowers found in the island garden audit.
    t=js(E/'transforms.json')[8];dx,dz=js(ROOT/'통합월드_W04/QA/shift.json')['9'];x0,z0,x1,z1=np.array(t['global_core_bbox_xz'])+[dx,dz,dx,dz]
    zz,xx=np.where(a['topid'][z0:z1+1,x0:x1+1]==getid('dandelion'))
    for iz,ix in zip(zz,xx):
        gx,gz=int(ix+x0),int(iz+z0);edits.setdefault((gx//16,gz//16),[]).append((gx,int(a['height'][gz,gx]),gz,0))
    records.append({'name':'멜레멜레 꽃 정리','bbox_xz':[int(x0),int(z0),int(x1),int(z1)],'columns':len(xx),'reason':'해바라기 정원의 타 꽃 3개 제거','kind':'수정','elevation_change':0})
    np.save(ED/'transition_mask.npy',masks);save(ED/'changes.json',records)
    changed=0; errors=0
    for rp in sorted((SRC/REG).glob('*.mca')):
        rx,rz=map(int,rp.stem.split('.')[1:]);data=rp.read_bytes();buf=bytearray(data[:8192]);dirty=False
        for i in range(1024):
            rec=payload(data,i)
            if rec is None:continue
            cx,cz=rx*32+i%32,rz*32+i//32
            if (cx,cz) in edits:
                root=parse(zlib.decompress(rec));vv,bb=volumes(root);prev=vv.copy()
                for gx,gy,gz,k in edits[cx,cz]:
                    lx,lz=gx%16,gz%16;vv[gy+64,lz,lx]=k
                    if names[vv[gy+65,lz,lx]] in ('short_grass','fern','snow') and names[k] not in ('grass_block','podzol','mud'):vv[gy+65,lz,lx]=0
                for sec in root['sections'][1][1]:
                    sy=sec['Y'][1]+4;sl=slice(sy*16,sy*16+16)
                    if not np.array_equal(vv[sl],prev[sl]):sec['block_states']=(10,local(vv[sl],states))
                nonair=np.array([n not in ('air','cave_air','void_air') for n in names]);ht=384-np.argmax(nonair[vv][::-1],axis=0)
                root['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(ht,9))
                rec=zlib.compress(serialize(root),4);changed+=1;dirty=True
                reread=volumes(parse(zlib.decompress(rec)))[0];errors+=int(np.any(reread!=vv))
            n=(len(rec)+5+4095)//4096;pos=len(buf)//4096;buf[i*4:i*4+4]=((pos<<8)|n).to_bytes(4,'big');buf.extend(struct.pack('>I',len(rec)+1)+b'\x02'+rec);buf.extend(bytes(-len(buf)%4096))
        if dirty:(DST/REG/rp.name).write_bytes(buf)
        print(rp.name,changed,flush=True)
    np.savez_compressed(ED/'patches.npz',xyz_state=np.asarray([row for rows in edits.values() for row in rows],dtype='i4'))
    dump('current_data_check.json',{'changed_chunks':changed,'edited_chunk_roundtrip_errors':errors,'surface_columns':sum(r['columns'] for r in records),'client_walk':'미검증','long_fluid_ticks':'미검증'})
    # Full metadata naming retains native 26.2 schema.
    level=parse(gzip.decompress((DST/'level.dat').read_bytes()));level['Data'][1]['LevelName']=(8,'BearTycoon W05 6000');(DST/'level.dat').write_bytes(gzip.compress(serialize(level)))
    shutil.copy2(ROOT/'통합월드_W04/QA/cardinal.csv',Q/'collision.csv')
    print('BUILD_DONE',flush=True)
if __name__=='__main__':main()
