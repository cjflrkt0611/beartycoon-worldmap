from base import *
import csv
from PIL import Image
from scipy.ndimage import distance_transform_edt

def main():
    data={}
    for code,(folder,*_) in SOURCES.items():
        path=OUT.parent/folder
        level=parse(gzip.decompress((path/'level.dat').read_bytes()))['Data'][1]
        audit=js(E/'Sources'/code/'audit.json')
        actual={p.name:digest(p.read_bytes()) for p in sorted((path/REG).glob('*.mca'))}
        previous=next((v for k,v in audit.items() if isinstance(v,dict) and 'r.0.0.mca' in v),{})
        data[code]={'path':folder,'LevelName':level.get('LevelName',(0,''))[1], 'regions':actual,'matching_W01_hashes':actual==previous,'archive_hash_field':list(previous)[:1]}
    editor=next((OUT.parent/'바람마을').rglob('*.world'))
    try:
        with gzip.open(editor,'rb') as stream:
            while stream.read(262144): pass
        editor_status='gzip OK'
    except (OSError,EOFError) as exc: editor_status=str(exc)
    objects=np.load(E/'objects.npy'); op=js(E/'object_palette.json')
    obmap=js(E/'object_map.json'); road=field('road'); own=field('owner'); height=field('height')
    facilities=[]
    for feature in js(E/'new_features.json'):
        if feature.get('type')!='small exploration ruin' and not ('size' in feature and feature['center'][0] in (2210,2280,3700,1240,4180,3240)): continue
        x,y,z=feature['center']; w,d,_=feature['size']
        sel=objects[(abs(objects[:,0]-x)<=w//2)&(abs(objects[:,2]-z)<=d//2)]
        expect={(int(tx),int(yy),int(tz)):obmap[k] for tx,yy,tz,k in sel if yy>y}
        chunks={}; hits=0; solids=0
        for (tx,yy,tz),pid in expect.items():
            cc=(tx//16,tz//16)
            if cc not in chunks:chunks[cc]=one_chunk(OLD,tx,tz)
            if pid and chunks[cc][yy+64,tz%16,tx%16]==pid: hits+=1
            if pid:solids+=1
        win=450; z0,z1=z-win,z+win+1; x0,x1=x-win,x+win+1
        dist,ind=distance_transform_edt(road[z0:z1,x0:x1]<-32000,return_indices=True)
        zz,xx=np.array([z0,x0])+ind[:,win,win]
        facilities.append({**feature,'W01_saved_above_floor_expected':solids,'matched':hits,'owner_at_center':int(own[z,x]),'nearest_existing_route':[int(xx),int(zz)],'route_distance':float(dist[win,win]),'actual_ground_y':int(before('ground')[z,x])})
    refs=[{'file':p.name,'format':Image.open(p).format,'dimensions':Image.open(p).size} for p in sorted((OUT.parent/'여백 공간 채우기').iterdir())]
    save(QA/'input_survey.json',{'sources':data,'B3_WorldPainter':editor_status,'reference_images':refs,'existing_sites':facilities})
    print([(code,d['LevelName'],d['matching_W01_hashes']) for code,d in data.items()]); print('B3:',editor_status)
    for f in facilities:print(f)
    for z in (1770,2050,2480,2760,3000,3250,3520,3800,4100,4230):
        wet=np.where((np.arange(6000)>3500)&(np.arange(6000)<4400)&(field('water')[z]>=62)&(own[z]==0))[0]
        nativeX=np.where((np.arange(6000)>3650)&(np.arange(6000)<4350)&(own[z]!=0))[0]
        print(z,'wet',[(s[0],s[-1]) for s in np.split(wet,np.where(np.diff(wet)>1)[0]+1) if len(s)],'owner',[(s[0],s[-1]) for s in np.split(nativeX,np.where(np.diff(nativeX)>1)[0]+1) if len(s)])
if __name__=='__main__': main()
