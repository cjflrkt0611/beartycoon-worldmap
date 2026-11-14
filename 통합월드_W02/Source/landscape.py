"""Design on W01 global block columns. All native owner columns, footprints and through-roads are locked."""
from base import *
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import PchipInterpolator
import csv

# Nonrectangular planning envelopes in global X/Z. Some overlap on purpose.
ZONES = [
 ('화산–엘프 회복림',1150,2055,970,420),('화산–황혼 완충 골짜기',1965,1380,560,890),
 ('황혼–툰드라 설림 계곡',3450,1040,720,790),('툰드라–바람 공통 능선·고개',4300,1460,810,510),
 ('로비 서쪽 열린 분지',2070,2790,740,910),('황혼 남쪽 산록·공터',2710,2145,1130,510),
 ('중앙 저지강·사막 서벽',4035,2950,575,1510),('바람 남쪽 건조 구릉',4910,2630,980,410),
 ('엘프 남쪽 습한 산록',1230,3760,850,630),('서남 우각호·하안단구',1060,4460,690,780),
 ('남서 감조 하구',1700,5200,1250,730),('남부 해안·내해 조망',3180,4220,1040,670)]
WHY=['재와 낙석 아래 어린 숲을 놓고 골짜기 쪽으로 시야를 연다','재가 쌓인 사면에서 황혼 쪽 단풍 군락으로 이어진다','그늘진 사면에 눈이 더 낮게 내려오고 계곡은 걸어서 통과한다','낮은 암반 능선과 낙석이 고원 외벽 아래에서 끝난다','로비 서문 앞 시야와 엘프 쪽의 수목 밀도를 분리한다','예배당 곁길을 구릉 안부와 단풍 군락 사이에 둔다','본류의 바깥 둑과 안쪽 퇴적지를 다르게 하고 기존 석교를 통과한다','두 지역 사이의 낮은 암릉과 마른 골짜기가 기존 사막 진입로를 예고한다','산록 아래의 습한 숲을 기존 산·늪의 독립 수면 밖에서 연결한다','옛 물길과 마른 둔덕을 두고 실제 제분소 터에 하안을 접근시킨다','직선 분기수로를 굽은 조수 수로와 갯벌 둔덕으로 재편한다','초원 곶과 작은 만, 자갈 해변과 짧은 절벽이 내해를 향한다']
def ease(a):
    a=np.clip(a,0,1);return a*a*(3-2*a)
def ga(x,z,cx,cz,wx,wz):
    return np.exp(-((x-cx)/wx)**2-((z-cz)/wz)**2)
def noise(x,z,width,seed):
    """Interpolated soil variability, coherent across region edges."""
    gx=np.floor(x/width).astype('int32');gz=np.floor(z/width).astype('int32')
    fx=ease(x/width-gx);fz=ease(z/width-gz)
    def corners(a,b):
        v=(a.astype('int64')*73856093)^(b.astype('int64')*19349663)^seed
        v=(v^(v>>13))*1274126177
        return ((v^(v>>16))&65535)/65535.
    return ((1-fz)*((1-fx)*corners(gx,gz)+fx*corners(gx+1,gz))+
            fz*((1-fx)*corners(gx,gz+1)+fx*corners(gx+1,gz+1)))
def curve(coords):
    z,x=zip(*coords);return PchipInterpolator(z,x,extrapolate=False)
central=curve([(1665,3744),(1770,3750),(1885,3844),(2050,3832),(2200,3945),(2330,3930),(2470,4033),(2590,4073),(2700,4014),(2760,4010),(2880,3962),(3030,4034),(3160,4078),(3310,4009),(3415,3960),(3540,3996),(3680,4098),(3815,4074),(3930,4158),(4010,4175),(4125,4106),(4280,4168),(4450,4235)])
west=curve([(3520,1155),(3628,1150),(3750,1094),(3855,1110),(3970,1012),(4050,965),(4130,1016),(4220,1142),(4280,1192),(4360,1138),(4480,1043),(4610,1090),(4760,1210),(4910,1160),(5040,1305),(5150,1378),(5290,1484),(5390,1640),(5510,1706),(5625,1824),(5750,1970),(5850,2014),(5980,2040)])
def bed(x,z,c,w):
    d=x-c; side=np.sign(d); phase=np.sin(z/137+.6);wide=w*(1+.23*side*phase)
    u=abs(d)/wide
    # At bends the outer bank is steeper. A sloping inner bar can emerge.
    slope=.14+.075*(1-side*phase)
    ground=np.where(u<1,54.5+6.9*u**(1.65+.65*side*phase),61.5+(abs(d)-wide)*slope)
    return ground,u
def ellipse(x,z,cx,cz,wx,wz):
    u=(x-cx)/wx; v=(z-cz)/wz
    return ease((1-np.hypot(u+.07*np.sin(z/197),v+.055*np.sin(x/147)))/.26)
def plan():
    H=field('height'); O=field('owner'); W=field('water'); R=field('road'); oldmat=field('material')
    oldskin=np.array([getid(n) for n in ['grass_block','stone','sand','gravel','podzol','mud','snow_block','basalt','terracotta','dirt_path']],np.uint16)
    fixed=(O!=0)|(R>-32000)
    objs=np.load(E/'objects.npy'); fixed[objs[:,2],objs[:,0]]=True
    ruins=js(QA/'input_survey.json')['existing_sites']
    for f in ruins:
        cx,cy,cz=f['center'];w,d,_=f['size']
        fixed[cz-d//2-1:cz+d//2+1,cx-w//2-1:cx+w//2+1]=True
    shape=(6000,6000)
    native_distances={k:distance_transform_edt(O[::4,::4]!=k).astype('f4')*4 for k in [1,2,3,4,5,7,12]}
    A={n:stage(n,shape,dt) for n,dt in [('zone','u1'),('bed','i2'),('surface','u2'),('climate','u1'),('renew','u1'),('density','u1')]}
    anchors=[(2800,4445),(2900,4400),(3000,4453),(3100,4504),(3200,4471),(3300,4386),(3400,4343),(3500,4290),(3600,4175),(3700,4105),(3800,4032),(3900,4018),(4000,4060)]
    shore=curve(anchors)
    for z0 in range(0,6000,400):
      for x0 in range(0,6000,400):
        sel=np.s_[z0:z0+400,x0:x0+400]; z,x=np.mgrid[z0:z0+400,x0:x0+400].astype('f4')
        h=H[sel]; wet=W[sel]>h
        dd={j:src[(z.astype('i4')//4),(x.astype('i4')//4)] for j,src in native_distances.items()}
        # Distance to core, road or architecture ignores arbitrary file boundaries.
        a=max(0,z0-80);b=max(0,x0-80);apron=~fixed[a:z0+480,b:x0+480]
        dist=distance_transform_edt(apron)[z0-a:z0-a+400,x0-b:x0-b+400] if not apron.all() else np.full(h.shape,90)
        lock=ease(dist/37); noedit=fixed[sel]
        k=np.zeros(h.shape,'u1'); strength=np.zeros(h.shape,'f4');best=np.zeros_like(strength);weights=[]
        for j,(_,cx,cz,wx,wz) in enumerate(ZONES,1):
            weight=ellipse(x,z,cx,cz,wx,wz)
            proximity=np.maximum(0,1-np.hypot((x-cx)/wx,(z-cz)/wz))
            rank=weight*(.45+proximity)**2
            weights.append(rank)
            texture=.09*np.sin(x/(53+j)+z/(87-j)+j)+.035*np.cos(z/28+x/39+j)
            score=rank*(1+texture)
            take=score>best;k[take]=j;best=np.maximum(best,score);strength=np.maximum(strength,weight)
        mix=np.stack(weights);mix/=np.maximum(mix.sum(axis=0),1.e-6)
        rg=mix[0]+mix[1]; alpine=mix[2]+mix[3]; grass=mix[4]+mix[5]+mix[11]; arid=mix[6]+mix[7]; wetland=mix[8]+mix[9]+mix[10]
        strength*=lock
        rock=np.sin(x/57+z/93)+.64*np.cos(z/43-x/97)+.44*np.sin(x/27-z/38)
        grove=np.sin(x/113+z/147)+.74*np.cos(x/66-z/109)+.36*np.cos(z/34+x/76)
        micro=np.sin(x/19+.7*np.sin(z/29))+np.cos(z/31-x/39)
        grit=.45*noise(x,z,5,17)+.32*noise(x,z,13,53)+.23*noise(x,z,35,421)
        ground=h.astype('f4');skin=oldskin[oldmat[sel]].copy();bio=field('biome')[sel].astype('u1')
        density=np.full(h.shape,.004); damp=(k==9)|(k==10)|(k==11); cold=(k==3)|(k==4); ridge=(k==1)|(k==2)
        gentle=(k==5)|(k==6)|(k==12)
        # Connected undulating surfaces with irregular-sided troughs and deliberately open flats.
        ds=7*np.sin(x/220+z/347)+4*np.cos(z/113-x/189)+1.8*rock
        ground+=grass*ds*ease((h-62)/11)
        basin=ga(x,z,2310,2830,440,430)
        ground-=grass*basin*6*ease((h-64)/12)
        recovery=ga(x,z,1660,1990,610,250)+ga(x,z,1970,1390,260,690)
        ground+=rg*(8+8*recovery)*np.sin(x/230+z/290+.3*rock)*ease((h-63)/12)
        north_ridge=31*ga(x,z,4070,1370,550,160)+19*ga(x,z,3490,935,230,390)
        saddle=18*ga(x,z,3700,1515,230,170)+12*ga(x,z,3900,1470,140,190)
        ground+=alpine*(north_ridge-saddle+4*rock)*ease((h-62)/14)
        dry=(k==7)|(k==8);soil=(x-3860)/300+.46*rock+.25*micro
        ground+=arid*(ds*.8+9*np.maximum(0,np.sin(x/170+z/260))**2)*ease((h-63)/12)
        ground+=wetland*(3.7*np.sin(x/94-z/175)+2.8*np.cos(z/86+x/163)+2*rock)*ease((h-62)/7)
        skin[gentle|damp|dry|cold|ridge]=getid('grass_block')
        scree=grit+.12*rock+.08*np.sin(x/21-z/61)
        skin[(ridge|cold)&(scree>.74)]=getid('andesite')
        skin[ridge&(dd[1]<135)&(scree>.72)&(h>76)]=getid('basalt')
        skin[ridge&(dd[1]<170)&(grit<.27+.14*ease((165-dd[1])/125))]=getid('coarse_dirt')
        onfall=(k==2)|(k==6)
        bio=np.where(onfall&(grove>-.3),np.where(micro>0,14,11),bio)
        bio=np.where((k==5)|(k==12),0,bio);bio=np.where((k==5)&(x<2050)&(grove>0),1,bio)
        snowline=109+(z-1050)*.033+14*np.sin((x+z)/187)+7*np.cos(x/55-z/91)-19*ease((190-dd[4])/170)
        snow=cold&(ground>snowline)&(rock+grove>-.65)
        skin[snow]=getid('snow_block');bio=np.where(cold,np.where(snow,3,np.where((x<3430)&(grove>.1),13,2)),bio)
        # Actual distance to E5 and to the wind valley sets the moisture gradient.
        # Weathered rock appears on outcrops; fine-scale interleaving softens their margins.
        dryness=np.clip((305-dd[7]+17*rock)/295,0,1)*(.62+.38*ease(dd[5]/115))
        exposure=.53*grit+.23*noise(x,z,42,73)+.14*np.clip(rock,-1,1)
        soil=dryness*1.6
        skin[dry&(exposure>.56-.25*dryness)]=getid('coarse_dirt')
        skin[dry&(exposure>.66-.18*dryness)]=getid('gravel')
        skin[dry&(dryness>.65)&(exposure>.63-.11*dryness)]=getid('terracotta')
        skin[dry&(dryness>.78)&(exposure<.22+.07*dryness)]=getid('sand')
        bio=np.where(dry,np.where(dryness>.39+.15*grit,6,0),bio)
        bio=np.where(damp,np.where((ground<76)&(grove>-.6),7,1),bio)
        skin[damp&((grit+.10*grove)>.69)&(ground<69)]=getid('mud');skin[damp&((grit+.08*grove)>.65)&(ground>=69)]=getid('podzol')
        density=np.where(ridge,.007+.0025*grove,density);density=np.where(cold,.006+.002*grove,density)
        density=np.where((k==5)|(k==6),.0045+.003*grove,density);density=np.where(damp,.006+.0025*grove,density)
        density=np.where(dry,.0035*np.clip(1.35-soil,0,1.5),density)
        density*=np.where(ridge,.52+ease(dd[1]/150)*.55+ease((230-np.minimum(dd[2],dd[3]))/210)*.47,1)
        # Waterways use Y62 standing source water. Basin lakes and frozen headwaters remain independent.
        for central_case in [True,False]:
            c=central(np.clip(z,1665,4450)) if central_case else west(np.clip(z,3520,5980))
            w=(43+10*np.sin(z/202)+5*np.cos(z/71)+ease((z-3910)/330)*35 if central_case else 23+5*np.sin(z/121)+4*np.cos(z/69)+ease((z-5270)/430)*23)
            carved,u=bed(x,z,c,w)
            along=ease((z-(1655 if central_case else 3535))/(110 if central_case else 95))*ease(((4390 if central_case else 5970)-z)/110)
            influence=ease((235-abs(x-c))/82)*along
            if not central_case: influence=np.maximum(influence,ease((370-abs(x-c))/110)*along*ease((z-4800)/300))
            bankplain=(77+3.2*rock+2.1*np.cos(z/97-x/191)) if central_case else (67.7+2*rock+1.7*np.sin(x/101-z/118))
            target=np.minimum(carved,bankplain)
            if central_case: target=np.where(z>4000,np.minimum(target,62+(4230-z)*.105+3*rock),target)
            else: target=np.where(z>5670,np.minimum(target,62+(5820-z)*.075+2*rock),target)
            ground=ground*(1-influence)+target*influence
            sediment=(influence>.45)&(u<1.48)
            skin[sediment]=np.where((micro+.9*np.sin(z/116))[sediment]>0,getid('gravel'),getid('sand'))
            bio[sediment]=np.where(u[sediment]<1,9,np.where(central_case,0,7))
            density[sediment]=0
        # Reclaim the straight auxiliary channels of W01 into rolling tidal flats; keep a curved fork to the sea.
        flats=ease((x-1100)/160)*ease((2380-x)/180)*ease((z-4800)/160)*ease((5800-z)/200)
        cc=west(np.clip(z,3520,5980)); gap=(x-cc)
        lobe=160*np.sin(np.pi*np.clip((z-5070)/560,0,1))*(1+.2*np.sin(z/95))
        d1,u1=bed(x,z,cc,30+6*np.sin(z/88));d2,u2=bed(x,z,cc+lobe,13+4*np.cos(z/92))
        flatbed=np.minimum(67+2.3*rock+1.3*np.cos(x/77+z/120),np.minimum(d1,d2))
        ground=ground*(1-flats)+flatbed*flats
        skin[flats>.55]=np.where(flatbed[flats>.55]<64,getid('mud'),getid('grass_block'))
        # The old diagonal tidal spur hits the elevated 04 basin. Retire that
        # artificial cut into a damp hollow, with a crooked creek on its low side.
        swale=ellipse(x,z,1550,4680,570,390)*ease((x-west(np.clip(z,3520,5980))-66)/70)
        creek_z=4430+83*np.sin((x-1130)/136)+.21*(x-1190)
        offset=np.hypot(z-creek_z,np.maximum(x-1358,0)*1.3)
        marshbed=np.minimum(66.8+1.6*rock+.65*micro,58.8+offset*.21)
        ground=ground*(1-swale)+marshbed*swale
        skin[swale>.58]=np.where((marshbed[swale>.58]<65)&(grit[swale>.58]<.63),getid('mud'),getid('grass_block'))
        # A crescent with two disconnected tips and a damp swale, replacing the former angular oxbow at the same site.
        oxw=ellipse(x,z,759,4410,270,245)
        u=(x-755+.13*(z-4400))/152;v=(z-4400)/122
        ang=np.arctan2(v,u);ring=np.hypot(u,v)-.072*np.sin(3*ang-.4)-.043*np.cos(5*ang+1)
        cut=np.maximum(0,np.cos(ang+.65)-.53)*95
        oldbed=np.minimum(67+1.8*rock,57+np.hypot((ring-1)*120,cut)*.30)
        ground=ground*(1-oxw)+oldbed*oxw;skin[oxw>.45]=np.where(oldbed[oxw>.45]<65,getid('mud'),getid('grass_block'))
        # Signed shore profile, varied shelf and wave-cut short cliff. Ends merge back into original coast.
        coastline=shore(np.clip(x,2800,4000))+77*ga(x,z,3182,4380,78,580)-96*ga(x,z,3015,4430,91,580)-58*ga(x,z,3590,4210,80,560)+12*np.sin(x/41)
        inland=coastline-z; coastal=ease((x-2800)/140)*ease((3960-x)/100)*ease((315-abs(inland))/93)
        cliff=.07+.33*np.exp(-((x-3160)/80)**2)
        littoral=np.where(inland>=0,62+np.minimum(inland*cliff,10+3*rock)+np.maximum(inland-100,0)*.025,62+np.maximum(-31,inland*(.063+.03*(1+np.sin(x/183)))))
        ground=ground*(1-coastal)+littoral*coastal
        beach=coastal>.4;skin[beach&(inland<16)]=np.where(rock[beach&(inland<16)]>0,getid('gravel'),getid('sand'))
        skin[beach&(inland>=0)&(inland<35)&(cliff>.29)]=getid('andesite')
        density[beach&(inland<75)]=0
        # Only the explicitly designed channels/coast change water extent elsewhere.
        managed=(abs(x-central(np.clip(z,1665,4450)))<235)&(z>1655)&(z<4390)
        managed|=(abs(x-west(np.clip(z,3520,5980)))<370)&(z>3535)
        managed|=(flats>.02)|(oxw>.01)|(coastal>.01)|(swale>.01)
        ground=np.where(~managed,np.where(wet,np.minimum(ground,61),np.maximum(ground,63)),ground)
        ground=np.where((wet&~managed),h,ground)
        # Existing ruin masonry stays at original height; gently lift the approach apron toward each threshold.
        for f in ruins:
            fx,fy,fz=f['center'];ww,depth,_=f['size']
            u=np.hypot((x-fx)/(ww*.65+23),(z-fz)/(depth*.65+18))
            clear=ease((1.42-u)/.7)
            ground=ground*(1-clear)+(fy-1+.35*np.sin(x/10))*clear
            density*=1-clear;skin[(clear>.62)&(grove>.1)]=getid('coarse_dirt')
        target=np.rint(h+(ground-h)*strength).astype(np.int16)
        assert np.all(target[noedit]==h[noedit])
        active=(strength>.035)&~noedit
        renew=(strength>.32)&active
        # Soil can approach an existing path without drawing a lawn parallel to it.
        surface_mix=(strength>(.05+.34*grit)) | (dry&(strength>.65)&(dd[7]<220))
        near_road=(dist<30)&(dd[7]>25)&dry&(R[sel]<-32000)
        surface_mix|=near_road&(strength>.025)&(grit>.22)
        skin=np.where(surface_mix,skin,oldskin[oldmat[sel]])
        bio=np.where(renew,bio,field('biome')[sel]);density*=np.clip((grove+.63)*.9,0,1.5)
        density*=np.where(gentle&(basin>.45),.12,1)
        density=np.where(np.isin(skin,[getid('sand'),getid('terracotta'),getid('basalt'),getid('gravel')]),0,density)
        A['zone'][sel]=np.where(active,k,0);A['bed'][sel]=target;A['surface'][sel]=skin;A['climate'][sel]=bio
        A['renew'][sel]=renew;A['density'][sel]=np.where(renew&(target>=63)&(dist>11),np.clip(density*8000,0,255),0).astype('u1')
    save(EDIT/'zones.json',[{'id':i+1,'name':r[0],'envelope':list(r[1:]),'reason':why} for i,(r,why) in enumerate(zip(ZONES,WHY))])
    print('Planning fields ready',flush=True)
if __name__=='__main__':plan()
