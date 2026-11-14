from revision import *
import atlas
from PIL import ImageEnhance
def draw():
 folder=HERE/'Preview';folder.mkdir(exist_ok=True)
 topo=mmap(WORK/'final_top.npy');Y=mmap(WORK/'final_y.npy');bio=mmap(WORK/'final_bio.npy')
 colors={'water':(56,127,164),'lava':(233,109,44),'grass_block':(126,155,87),'dirt_path':(194,159,94),'terracotta':(175,113,80),'brown_terracotta':(123,83,64),'light_gray_terracotta':(155,128,113),'sand':(223,204,144),'gravel':(153,146,139),'pale_oak_leaves':(168,179,161),'polished_andesite':(163,165,162),'tuff_bricks':(120,132,115)}
 lut=np.array([colors.get(n,atlas.color('minecraft:'+n)) for n in names],float)
 def tile(box,step=1,old=False):
  x,z,X,Z=box;s=np.s_[z:Z:step,x:X:step];m=(top if old else topo)[s];h=(hh if old else Y)[s].astype(float);dz,dx=np.gradient(h);shade=np.clip((dx*.56+dz*.73)/max(step,.8)*.09+.95,.55,1.25)
  return Image.fromarray((lut[m]*shade[:,:,None]).clip(0,255).astype('u1'))
 box=(0,0,6000,6000);base=tile(box,4);im=Image.new('RGB',(1560,1640),atlas.BG);im.paste(base,(30,70));d=ImageDraw.Draw(im);atlas.label(d,(30,12),'베어타이쿤   |   고원과 두 갈래 강',34,atlas.INK,True)
 for n,x,z in [('화산',1020,1050),('황혼의 숲',2710,1430),('툰드라',4290,865),('바람 고원',5010,1940),('엘프숲',1010,2830),('로비',3020,3080),('사막',5070,3420),('늪지대',1750,4570),('포니',4100,4390),('버려진 섬',3350,4375),('아칼라',3420,4945),('멜레멜레',3975,4895)]:atlas.stamp(d,30+x/4,70+z/4,n,17)
 for line in js(ED/'lanes.json')['after']:d.line([(30+x/4,70+z/4) for x,z in line],fill=(139,245,243),width=3)
 atlas.north(d,76,108);atlas.scale(d,90,1530,125,500,17);atlas.label(d,(30,1582),'6000 × 6000 블록   ·   북쪽 −Z   ·   최종 청크의 지표와 수면',20,atlas.MUT);im.save(folder/'전체지도.png')
 for nm,bb in [('엘프숲 두 갈래 강',(1095,2960,1570,3620)),('아칼라 물길',(3270,4825,3570,5100)),('포니 원형 복원',(3770,4100,4380,4630)),('화산 접경',(1560,1760,1980,2230))]:
  x,z,X,Z=bb;w=504;h=round(w*(Z-z)/(X-x));im=Image.new('RGB',(1056,h+126),atlas.BG);d=ImageDraw.Draw(im);atlas.label(d,(16,10),nm,26,atlas.INK,True)
  for k,old in enumerate([True,False]):
   ax=16+k*520;atlas.label(d,(ax,52),'직전 개선본' if old else '이번 수정본',18,atlas.MUT);im.paste(tile(bb,1,old).resize((w,h),Image.Resampling.LANCZOS),(ax,84))
  im.save(folder/(nm+'_전후.png'))
 # Biome map at stored 4-block resolution with one color per actual registry ID.
 palette=np.array([(139,177,95),(66,123,62),(82,123,114),(159,186,181),(219,228,226),(132,146,124),(218,180,104),(83,117,93),(224,204,151),(59,117,157),(167,179,163),(169,115,62),(193,111,54),(141,79,57),(204,146,72),(123,133,62),(102,114,124),(194,207,218),(160,202,220),(80,165,175),(119,160,94),(202,151,181)],'u1')
 im=Image.new('RGB',(1260,775),atlas.BG);d=ImageDraw.Draw(im);atlas.label(d,(20,12),'바이옴 경계 전후',30,atlas.INK,True)
 for i,a in enumerate([bi,bio]):
  atlas.label(d,(20+i*624,62),['직전 개선본','이번 수정본'][i],18,atlas.MUT);im.paste(Image.fromarray(palette[a[2::4,2::4]]).resize((600,600),Image.Resampling.NEAREST),(20+i*624,98))
 atlas.label(d,(20,718),'4블록 바이옴 셀의 동일 고도(Y64) 단면  ·  화산 회복림, 눈밭, 사막 전이와 독립 수계를 구분',18,atlas.MUT);im.save(folder/'바이옴_전후.png')
if __name__=='__main__':draw()

