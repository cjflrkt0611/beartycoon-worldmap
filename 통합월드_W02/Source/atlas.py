"""Survey plates from the paired MCA readback. No reference art is used as a terrain texture."""
from quality import actual
from base import *
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter, maximum_filter
from inspect_maps import color
import math
BG=(19,34,36); INK=(239,235,215); MUT=(175,197,185); GOLD=(232,190,106)
def font(n,b=False):
    return ImageFont.truetype('C:/Windows/Fonts/malgun'+('bd' if b else '')+'.ttf',n)
def label(d,xy,s,n=24,fill=INK,b=False,**kw):d.text(xy,s,font=font(n,b),fill=fill,**kw)
def read_img(box,step,epoch,emph=False):
    x0,z0,x1,z1=box;s=np.s_[z0:z1:step,x0:x1:step]
    src=actual if epoch=='W02' else before
    h=src('height')[s].astype('f4');g=src('ground')[s].astype('f4');ids=src('topid')[s];bi=src('biome')[s]
    table=np.array([color(p['Name']) for p in pal],dtype='f4')
    specials={'andesite':(140,147,139),'stone':(138,145,133),'fern':(80,123,63),'short_grass':(115,155,76),'short_dry_grass':(168,153,90),'podzol':(117,111,71),'mud':(108,107,77),'coarse_dirt':(150,123,84),'sulfur':(190,175,81),'snow_block':(227,238,240),'sunflower':(246,194,53),'gravel':(160,152,132),'dirt_path':(209,176,117),'grass_block':(124,161,82),'terracotta':(174,114,75),'orange_terracotta':(191,106,57),'sand':(225,200,145),'sugar_cane':(120,150,74),'mossy_stone_bricks':(118,128,107),'seagrass':(64,131,115)}
    for i,name in enumerate(names):
        if name in specials:table[i]=specials[name]
    rgb=table[ids];leaf=np.array(['leaves' in n for n in names])[ids]
    for j,c in {2:(51,99,75),3:(63,107,91),7:(76,103,63),11:(181,103,52),12:(207,92,42),13:(153,80,46),14:(219,157,62),15:(149,148,69)}.items():rgb[leaf&(bi==j)]=c
    grass=np.array([n in ('grass_block','short_grass') for n in names])[ids]
    rgb[grass&(bi==6)]=(165,161,96);rgb[grass&(bi==7)]=(110,139,78);rgb[grass&(bi==3)]=(112,145,108)
    liquid=np.array([n=='water' for n in names])[ids];depth=1-np.exp(-np.maximum(h-g,0)/18.)
    for i,(lo,hi) in enumerate([(70,24),(166,84),(170,117)]):rgb[:,:,i][liquid]=(lo+(hi-lo)*depth)[liquid]
    dz,dx=np.gradient(gaussian_filter(h,.72));shade=np.clip(.99-.17*dx/step-.21*dz/step,.49,1.25)
    slope_z,slope_x=np.gradient(gaussian_filter(g,max(1,6/step)))
    shade*=np.clip(1-.12*slope_x/step-.17*slope_z/step,.78,1.15)
    rgb*=shade[:,:,None]
    if emph:
        roads=maximum_filter(np.array([n=='dirt_path' for n in names])[ids],size=2)
        rgb[roads]=(229,185,111)
    return h,Image.fromarray(rgb.clip(0,255).astype('u1'))
MARKS=[('화산마을',1020,1040),('황혼의 숲',2730,1440),('툰드라 성채',4380,570),('바람 고원군',5035,1830),('엘프 숲',970,2850),('로비 고원',3060,3060),('사막마을',5000,3390),('쌍둥이산',1750,3700),('마술학원¹',1785,4410),('늪지대',1800,4770),('포니',5310,4600),('멜레멜레',5540,5230),('아칼라',4805,5560),('버려진 섬',3930,5430)]
def stamp(d,x,y,text,n):
    label(d,(x,y),text,n,b=True,anchor='mm',stroke_width=max(2,n//10),stroke_fill=(29,43,39))
def scale(d,x,y,length,units,n=19):
    d.line((x,y,x+length,y),fill=INK,width=3);d.line((x,y-6,x,y+5),fill=INK,width=3);d.line((x+length,y-6,x+length,y+5),fill=INK,width=3);label(d,(x+length/2,y-9),f'{units} 블록',n,anchor='mb',stroke_width=2,stroke_fill=BG)
def north(d,x,y):
    d.polygon([(x,y+18),(x-9,y+47),(x,y+40),(x+9,y+47)],fill=INK);label(d,(x,y+14),'N',19,b=True,anchor='mb')
def header(im,title,subtitle,kicker='BEAR TYCOON    /    WORLD ATLAS',size=44):
    d=ImageDraw.Draw(im);label(d,(54,28),kicker,17,GOLD,True);label(d,(52,55),title,size,INK,True);label(d,(55,123),subtitle,21,MUT)
    return d
def plan():
    step=2;_,terrain=read_img((0,0,6000,6000),step,'W02',True);w=terrain.width
    im=Image.new('RGB',(w+168,w+340),BG);left=104;top=183;im.paste(terrain,(left,top))
    d=header(im,'베어타이쿤 월드맵','통합 월드 W02   ·   저장 청크 실측 평면도   ·   6,000 × 6,000 블록')
    for t in range(0,6001,500):
        x=left+t/step;y=top+t/step
        d.line((x,top+w,x,top+w+9),fill=MUT,width=2);label(d,(x,top+w+12),str(t),19,MUT,anchor='mt')
        d.line((left-9,y,left,y),fill=MUT,width=2);label(d,(left-14,y),str(t),19,MUT,anchor='rm')
    for s,x,z in MARKS:stamp(d,left+x/step,top+z/step,s,28)
    north(d,left+56,top+28);scale(d,left+64,top+w-52,250,500,24)
    label(d,(55,top+w+65),'북쪽 −Z    ·    동쪽 +X    ·    황갈색은 길, 청록–남색은 얕은 물에서 깊은 물로 이어지는 수계',24)
    label(d,(55,top+w+108),'¹  기존 학원 건물 제안 배치   /   W02 · Java Edition 26.2',19,MUT)
    im.save(PREVIEW/'W02_Actual_Plan.png')
def overview():
    step=3;h,im=read_img((0,0,6000,6000),step,'W02',True)
    rgb=np.asarray(im);a=np.radians(48);sy=np.sin(a);cy=np.cos(a)
    # Orthographic view looking north. Occlusion is resolved by drawing southern rows last.
    pad=85; yy=np.rint(np.arange(len(h))[:,None]*sy-(h-62)*cy/step).astype('i4')+pad
    surface=np.zeros((int(len(h)*sy)+pad+35,h.shape[1],3),'u1');surface[:]=BG
    xx=np.arange(h.shape[1]);prev=yy[0]
    for z,y in enumerate(yy):
        delta=(y-prev);span=np.clip(delta,0,130)
        for offset in range(1,int(span.max())):
            m=span>offset;surface[y[m]-offset,xx[m]]=rgb[z,m]
        surface[y,xx]=rgb[z];prev=y
    w=surface.shape[1];plate=Image.new('RGB',(w+108,surface.shape[0]+220),BG);plate.paste(Image.fromarray(surface),(54,134));d=header(plate,'대륙과 네 섬','실제 블록 상면 정사영   ·   높이 1배   ·   남쪽에서 북쪽을 본 시점',size=40)
    for s,x,z in MARKS:stamp(d,54+x/step,134+int(yy[z//step,x//step]),s,19)
    north(d,96,195);scale(d,108,plate.height-70,500/step,500)
    label(d,(plate.width-52,plate.height-56),'W02   /   수평·수직 동일 축척   /   표본 간격 3블록',19,MUT,anchor='ra')
    plate.save(PREVIEW/'W02_Actual_Overview_1x.png')
CROPS=[
 ('01_화산–엘프','화산 산록과 엘프 숲',(620,1640,1770,2450),'재와 암반이 드러난 산록에서 골짜기를 따라 어린 숲으로 내려간다.'),
 ('02_화산–황혼','화산 동쪽의 회복림',(1530,1140,2530,1870),'회복림 사이의 낮은 안부를 따라 황혼 쪽 단풍 군락이 나타난다.'),
 ('03_황혼–툰드라','황혼의 숲과 설림 계곡',(2930,685,4040,1480),'운석호와 결빙 수계를 분리하고, 능선과 그늘에 따라 눈의 높이를 달리했다.'),
 ('04_툰드라–바람','북동부 암반 고개',(3580,975,4840,1835),'툰드라 남쪽 산록에서 바람 고원군 아래 계곡으로 이어지는 구간이다.'),
 ('05_로비_주변','로비 서문 앞 열린 분지',(1590,2200,2940,3190),'폐망루와 로비 고원 사이에는 시야를 열고 엘프 쪽에는 숲 군락을 두었다.'),
 ('06_초지–사막','중앙 저지강과 사막 서벽',(3600,2660,4540,3600),'기존 석교를 기준으로 강의 폭과 굽이를 다르게 하고 안쪽 둑에 퇴적지를 두었다.'),
 ('07_엘프–늪','남서 하천과 우각호',(510,3820,1490,4610),'옛 물길을 분리하고 제분소 가까이 다가오는 본류와 마른 둔덕을 배치했다.'),
 ('08_남부_해안','남부 내해와 상륙 해안',(2680,3840,3900,4690),'폐나루 창고터, 작은 만, 완만한 곶과 기존 잔교가 내해를 향한다.'),
 ('09_남서_하구','남서 감조 수로',(1100,4830,2300,5720),'직선으로 갈라지던 수로가 둔덕을 돌아 다시 만나는 하구로 이어진다.'),
 ('10_내해_군도','네 섬 사이의 대륙붕',(3400,4250,5950,5950),'섬의 원래 해안과 상륙로를 유지하고 항로 아래의 평평한 바닥을 긴 사면과 골로 이었다.')]
def compare(name,title,box,note,whole=False):
    x,z,X,Z=box;dim=920 if whole else 880;step=4 if whole else 1
    width=dim; height=round((Z-z)/(X-x)*width);margin=42;gap=22;top=196
    im=Image.new('RGB',(2*width+2*margin+gap,height+top+100),BG)
    d=header(im,title,f'X {x:,}–{X-1:,}   /   Z {z:,}–{Z-1:,}   ·   북쪽 −Z   ·   동일 범위·축척·색상',size=39)
    for idx,epoch in enumerate(['W01','W02']):
        _,tile=read_img(box,step,epoch);pos=margin+idx*(width+gap)
        im.paste(tile.resize((width,height),Image.Resampling.LANCZOS),(pos,top))
        label(d,(pos,top-34),epoch+'   /   '+('수정 전' if idx==0 else '수정 후'),20,INK,True)
        units=500 if whole else 100;scale(d,pos+28,top+height-23,width*units/(X-x),units,15)
    label(d,(margin,top+height+22),note,22)
    label(d,(margin,top+height+61),'실행 월드의 실제 블록 상면과 바이옴   /   Minecraft Java Edition 26.2',16,MUT)
    im.save(PREVIEW/(name+'.png'))
def sites():
    fs=js(QA/'input_survey.json')['existing_sites'];im=Image.new('RGB',(1590,1120),BG);d=header(im,'여섯 유적과 곁길','W02 실행본의 실제 블록 상면   ·   동일 축척   ·   북쪽 −Z',size=40)
    for i,f in enumerate(fs):
        x,y,z=f['center'];p=(x-86,z-96,x+86,z+55);_,tile=read_img(p,1,'W02');px=45+(i%3)*510;py=179+(i//3)*450
        im.paste(tile.resize((480,421),Image.Resampling.NEAREST),(px,py))
        d.rectangle((px,py+366,px+480,py+421),fill=BG);label(d,(px,py+375),f['name'],21,INK,True)
        label(d,(px,py+410),f'X {x}   Z {z}   ·   시설 기준 Y {y}',17,MUT)
    im.save(PREVIEW/'W02_유적_실측.png')
def main():
    PREVIEW.mkdir(exist_ok=True);plan();overview()
    compare('W01-W02_전체비교','전체 지형 비교',(0,0,6000,6000),'지역과 네 섬의 위치를 유지하고 접경, 중앙 본류, 남서 하구와 남부 해안을 수정했다.',True)
    for spec in CROPS:compare(*spec)
    sites()
if __name__=='__main__':main()
