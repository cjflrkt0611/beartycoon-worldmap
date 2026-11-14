from shared import *
from atlas3 import final
from atlas import label,BG,INK,GOLD,MUT
import subprocess,math
from concurrent.futures import ThreadPoolExecutor
from materials import write
CAMERAS=[
    ('01_로비_남사면','로비 남사면 · 32청크 시야',3068,3676,10,-9,100,32),
    ('02_군도_원경','같은 자리에서 본 군도 전체',3068,3676,24,-8,112,112),
    ('03_남부_잔교','잔교 끝에서 본 아칼라 북쪽 만',3450,3865,-11,-2,85,32),
    ('04_바람_강다리','내륙에서 바람마을로 건너는 다리',4007,2540,91,-3,83,32),
    ('05_바람_고개','바람 고원의 서쪽 접근로',4325,1720,46,6,82,32),
    ('06_학원_초지','석교에서 바라본 학원 터',1902,4430,-93,-3,80,24),
    ('07_해안길_군도','로비 남부 해안길에서 본 두 섬',2899,3755,23,-2,108,32),
    ('08_황혼_북해안','황혼의 숲 북쪽 만과 해안',2700,845,-110,-3,92,32)]
def shoot(cam):
    name,title,x,z,yaw,pitch,fov,rd=cam
    v=volumes(getroot(W04,x//16,z//16))[0][:,z%16,x%16]
    solid=np.array([n not in ('air','fern','short_grass','short_dry_grass','dandelion','poppy','large_fern') for n in names])
    vfloor=int(np.where(solid[v])[0][-1]-64);eye=vfloor+(0.9375 if names[v[vfloor+64]]=='dirt_path' else 1)+1.62
    cache=Q/'view_cache';f=P/(name+'.png')
    run=subprocess.run([str(Path('C:/Program Files/Java/jdk-21/bin/java.exe')),'-Xmx1400m','-cp',cache,'VoxelView',cache,str(x+.5),str(eye),str(z+.5),str(yaw),str(pitch),str(fov),str(rd),f],capture_output=True,check=True)
    vis={};miss=0
    for row in run.stdout.decode().splitlines():
        a=row.split()
        if a[0]=='missing':miss=int(a[1])
        else:vis[int(a[0])]={'visible_pixels':int(a[1]),'horizontal_pixel_span':int(a[3])-int(a[2])+1 if int(a[1]) else 0}
    return {'title':title,'image':f.name,'eye_xyz':[x+.5,eye,z+.5],'yaw_java':-yaw,'pitch_java':-pitch,'horizontal_fov':fov,'chunks':rd,'radius_blocks':rd*16,'visible':vis,'missing_cache_rays':miss}
def main():
    write()
    if '--one' in sys.argv:
        results=js(Q/'visibility.json');results[6]=shoot(CAMERAS[6])
    else:
        with ThreadPoolExecutor(3) as pool:results=list(pool.map(shoot,CAMERAS))
    qsave('visibility.json',results)
    w=1680;tw=788;th=443;pad=38;ax=32;ay=98
    im=Image.new('RGB',(w,ay+4*(th+80)+24),BG);d=ImageDraw.Draw(im)
    label(d,(ax,24),'W04   |   플레이어 눈높이에서 본 월드',36,b=True);label(d,(w-40,48),'저장 블록 렌더   /   8 지점·설정',17,GOLD,anchor='rm')
    for j,item in enumerate(results):
        x=ax+(j%2)*(tw+pad);y=ay+j//2*(th+80)
        im.paste(Image.open(P/item['image']).resize((tw,th),Image.Resampling.LANCZOS),(x,y))
        label(d,(x,y+th+5),item['title'],23,INK,True);xx,yy,zz=item['eye_xyz']
        label(d,(x,y+th+39),f'X {xx:.1f}    Y {yy:.2f}    Z {zz:.1f}     /     {item["chunks"]}청크',16,MUT)
    im.save(P/'W04_플레이어_시점.jpg',quality=91)
if __name__=='__main__':main()
