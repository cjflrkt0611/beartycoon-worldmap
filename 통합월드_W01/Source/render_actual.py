"""Maps and orthographic relief rendered only from saved-world readback arrays."""
from common import *
from inspect_maps import color
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import maximum_filter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
Q=D/'QA';P=D/'Preview';E=D/'Editing'
font_manager.fontManager.addfont('C:/Windows/Fonts/malgun.ttf');plt.rcParams['font.family']='Malgun Gothic';plt.rcParams['axes.unicode_minus']=False
LABELS=[('화산마을 · D9',(1020,1100)),('황혼의 숲 · T08',(2810,1470)),('툰드라 · TN01',(4180,780)),('성채',(4440,590)),('바람마을 · B3',(5000,1790)),('엘프마을 · C17',(1040,2900)),('로비 · A v11',(3200,3160)),('사막마을 · E5',(4950,3520)),('쌍둥이산 · 04',(1800,3720)),('학원 제안 건물',(1770,4440)),('늪지대 · 04',(1780,4790)),('포니',(5310,4600)),('멜레멜레',(5550,5220)),('아칼라',(4810,5570)),('버려진 섬',(3950,5430))]
def rgb_field(step):
 h=np.load(Q/'actual_height.npy',mmap_mode='r')[::step,::step].astype(float);g=np.load(Q/'actual_ground.npy',mmap_mode='r')[::step,::step];ids=np.load(Q/'actual_topid.npy',mmap_mode='r')[::step,::step];bi=np.load(Q/'actual_biome.npy',mmap_mode='r')[::step,::step];pal=json.loads((E/'palette.json').read_text());bn=json.loads((E/'biomes.json').read_text());names=[p['Name'].split(':')[-1] for p in pal];rgb=np.asarray([color(p['Name']) for p in pal],np.float32)[ids]
 leaves=np.array(['leaves' in n for n in names])[ids];fall={'beartycoon:copper':(169,91,38),'beartycoon:maple':(203,87,24),'beartycoon:russet':(143,66,34),'beartycoon:amber':(227,161,47),'beartycoon:olive':(123,130,48)}
 for i,b in enumerate(bn):
  m=leaves&(bi==i)
  if b in fall:rgb[m]=fall[b]
  elif 'swamp' in b:rgb[m]=(77,101,43)
  elif 'taiga' in b:rgb[m]=(49,102,77)
 wat=np.array([n=='water' for n in names])[ids];depth=np.maximum(0,h-g);rgb[wat]=np.stack([32+np.maximum(0,9-depth),113+np.maximum(0,22-depth)*2,157+np.maximum(0,20-depth)*1.6],axis=-1)[wat]
 if step<=4:
  road=np.array([n=='dirt_path' for n in names])[ids];road=maximum_filter(road,size=2);rgb[road]=(197,160,100)
 dz,dx=np.gradient(h);shade=np.clip(.96-dx*.12/max(1,step/2)-dz*.15/max(1,step/2),.35,1.28);rgb*=shade[:,:,None];return h,np.uint8(rgb.clip(0,255))
def plan():
 step=2;h,rgb=rgb_field(step);im=Image.fromarray(rgb);margin=125;top=150;canvas=Image.new('RGB',(3300,3350),(15,29,40));canvas.paste(im,(margin,top));d=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',38);small=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',25);label=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',29)
 d.text((125,40),'BEAR TYCOON  |  W01',font=font,fill='white');d.text((125,95),'6,000 × 6,000 블록 · 저장 청크 전수 재판독 평면도',font=small,fill=(181,208,220))
 for v in range(0,6001,500):
  x=margin+v/step;z=top+v/step;d.line((x,top+3000,x,top+3012),fill='white',width=2);d.text((x-27,top+3020),str(v),font=small,fill='white');d.line((margin-12,z,margin,z),fill='white',width=2);d.text((22,z-17),str(v),font=small,fill='white')
 for name,(x,z) in LABELS:
  xx=margin+x/step;zz=top+z/step;bb=d.textbbox((0,0),name,font=label);tw=bb[2];xx-=tw/2;d.rounded_rectangle((xx-10,zz-7,xx+tw+10,zz+38),radius=6,fill=(18,36,46));d.text((xx,zz),name,font=label,fill='white')
 d.polygon([(185,205),(165,267),(185,251),(205,267)],fill='white');d.text((172,164),'N',font=label,fill='white');d.line((175,3070,425,3070),fill='white',width=6);d.line((175,3055,175,3080),fill='white',width=4);d.line((425,3055,425,3080),fill='white',width=4);d.text((210,3025),'500 블록',font=label,fill='white')
 d.text((125,3230),'전역 좌표: X → 동쪽 / Z → 남쪽     북쪽 = -Z     의도한 플레이 범위: X/Z 0~5999',font=small,fill='white');d.text((125,3280),'황갈색 = 실제 길  ·  파란색 = 실제 물  ·  단순 블록 색상 렌더  ·  게임 화면 / 생성형 개념 이미지 아님',font=small,fill=(181,208,220));canvas.save(P/'W01_Actual_Plan.png')
 # Full resolution unlabelled raster is useful for close inspection and later layout work.
 Image.fromarray(rgb).save(P/'W01_Actual_Terrain_3000.png')
def overview():
 step=16;h,rgb=rgb_field(step);z,x=np.mgrid[:6000:step,:6000:step]
 for exaggeration in [1,3]:
  fig=plt.figure(figsize=(17,15),facecolor='#10212c');ax=fig.add_subplot(111,projection='3d',computed_zorder=False);ax.set_facecolor('#10212c')
  ax.plot_surface(x,-z,h,rstride=1,cstride=1,facecolors=rgb/255,linewidth=0,antialiased=False,shade=False,rasterized=True);ax.set_proj_type('ortho');ax.view_init(elev=52,azim=-90);ax.set_xlim(0,6000);ax.set_ylim(-6000,0);ax.set_zlim(0,320);ax.set_box_aspect((6000,6000,320*exaggeration),zoom=1.42);ax.set_axis_off()
  for name,(xx,zz) in LABELS:
   yy=float(h[min(h.shape[0]-1,zz//step),min(h.shape[1]-1,xx//step)]);ax.text(xx,-zz,yy+28,name,color='white',fontsize=8,ha='center',zorder=1000,bbox={'facecolor':'#132a38','alpha':.85,'pad':2,'edgecolor':'none'})
  ax.plot([300,800],[-5700,-5700],[80,80],color='white',linewidth=3,zorder=1001);ax.text(550,-5650,82,'500 블록',color='white',ha='center',fontsize=10,zorder=1002);ax.text(300,-250,95,'N ↑',color='white',fontsize=17,zorder=1002)
  fig.text(.08,.94,f'BEAR TYCOON  |  실제 저장 데이터 조감도  |  높이 {exaggeration}배',color='white',fontsize=18);fig.text(.08,.91,'수평 범위 6,000 × 6,000 · 북쪽 -Z · 물 / 고목 / 성채 / 피라미드 / 길 포함',color='#bdd5df',fontsize=11);fig.text(.08,.07,'게임 화면이 아닌 실제 블록 상면의 정사영 렌더. 지하 동굴과 수중 구조물은 이 시점에서 보이지 않습니다.',color='#bdd5df',fontsize=10);fig.subplots_adjust(left=0,right=1,bottom=.08,top=.9);fig.savefig(P/f'W01_Actual_Overview_{exaggeration}x.png',dpi=180,facecolor=fig.get_facecolor());plt.close(fig)
def sections():
 h=np.load(Q/'actual_height.npy',mmap_mode='r');g=np.load(Q/'actual_ground.npy',mmap_mode='r');f=np.load(Q/'actual_fluid.npy',mmap_mode='r');fig,axs=plt.subplots(4,2,figsize=(18,12));spec=[('화산–황혼 E/W',900,100,3550,False),('황혼–툰드라 SW/NE',3100,200,2200,True),('툰드라–바람 N/S',4500,300,2800,True),('로비–사막 E/W',3150,2000,5800,False),('엘프–쌍둥이산 N/S',1550,2200,4800,True),('04 학원–석교 E/W',4430,1650,2200,False),('네 섬과 내해 E/W',5430,3000,5950,False),('포니–대륙 N/S',5310,3700,4950,True)]
 for ax,(name,c,a,b,vertical) in zip(axs.ravel(),spec):
  q=np.arange(a,b);top=h[a:b,c] if vertical else h[c,a:b];ground=g[a:b,c] if vertical else g[c,a:b];water=f[a:b,c] if vertical else f[c,a:b];ax.fill_between(q,0,ground,color='#64775b');ax.plot(q,top,color='#2c4437',lw=.6);ax.plot(q,np.where(water>-64,water,np.nan),color='#2d99bf',lw=1);ax.set_title(name);ax.set_xlabel('전역 Z' if vertical else '전역 X');ax.set_ylabel('Y');ax.set_ylim(30,320);ax.grid(alpha=.2)
 fig.suptitle('저장 블록의 다방향 단면 · 지반 / 상면 / 수면',fontsize=20);fig.tight_layout();fig.savefig(P/'W01_Actual_Sections.png',dpi=170);plt.close(fig)
def main():
 P.mkdir(exist_ok=True);plan();print('PLAN',flush=True);overview();print('OVERVIEWS',flush=True);sections();print('SECTIONS',flush=True)
if __name__=='__main__':main()
