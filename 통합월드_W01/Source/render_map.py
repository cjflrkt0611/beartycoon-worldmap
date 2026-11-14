from common import *
from inspect_maps import color
from PIL import Image,ImageDraw,ImageFont
def main():
 e=D/'Editing';step=4;h=np.load(e/'height.npy',mmap_mode='r')[::step,::step].astype(float);o=np.load(e/'owner.npy',mmap_mode='r')[::step,::step];sx=np.load(e/'source_x.npy',mmap_mode='r')[::step,::step];sz=np.load(e/'source_z.npy',mmap_mode='r')[::step,::step];mat=np.load(e/'material.npy',mmap_mode='r')[::step,::step];water=np.load(e/'water.npy',mmap_mode='r')[::step,::step]
 rgb=np.asarray([(111,151,74),(133,137,128),(214,196,138),(142,139,122),(80,105,56),(80,99,76),(229,237,238),(72,70,69),(179,116,72),(182,143,89)],float)[mat]
 rgb[water>h]=(34,124,167);ht=np.maximum(h,water)
 for t in json.loads((e/'transforms.json').read_text(encoding='utf8')):
  p=e/'Sources'/t['code'];a=np.load(p/'surface.npz');pal=json.loads((p/'palette.json').read_text(encoding='utf8'));m=o==t['id'];co=np.asarray([color(s['Name']) for s in pal],float);rgb[m]=co[a['topid'][sz[m],sx[m]]];ht[m]=62+(a['height'][sz[m],sx[m]]-62)*t['sy']
  if t['code']=='T':
   bm=a['biome'][sz[m]//4,sx[m]//4];vals=rgb[m];leaf=vals[:,1]==99
   autumn=np.asarray([(100,140,75),(95,123,63),(167,88,39),(207,97,32),(145,65,34),(226,159,43),(127,132,55),(130,110,65)])
   vals[leaf]=autumn[bm[leaf]];rgb[m]=vals
 dz,dx=np.gradient(ht);shade=np.clip(.91-dx*.055-dz*.075,.35,1.3);rgb*=shade[:,:,None]
 im=Image.fromarray(np.uint8(rgb.clip(0,255)));canvas=Image.new('RGB',(1660,1680),(16,30,41));canvas.paste(im,(80,90));d=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',21);sm=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',17)
 d.text((80,28),'BearTycoon W01 | 6,000 × 6,000 | 실제 제작 데이터',font=font,fill='white')
 for v in range(0,6001,500):
  pos=80+v/4;d.line((pos,90,pos,1590),fill=(255,255,255,40),width=1) if False else None
  d.line((pos,1590,pos,1598),fill='white');d.text((pos-20,1604),str(v),font=sm,fill='white')
  q=90+v/4;d.line((72,q,80,q),fill='white');d.text((6,q-10),str(v),font=sm,fill='white')
 labels=[('화산',(1000,1000)),('황혼의 숲',(2800,1440)),('툰드라 · 성채',(4330,600)),('바람마을',(5060,1750)),('엘프 · 고목',(1010,2880)),('로비',(3250,3170)),('사막',(4990,3420)),('쌍둥이산',(1840,3790)),('늪지대 · 학원',(1700,4790)),('포니',(5310,4600)),('멜레멜레',(5550,5220)),('아칼라',(4810,5570)),('버려진 섬',(3950,5430))]
 for name,(x,z) in labels:
  x=80+x/4;z=90+z/4;b=d.textbbox((x,z),name,font=sm);d.rectangle((b[0]-5,b[1]-3,b[2]+5,b[3]+3),fill=(16,34,44));d.text((x,z),name,font=sm,fill='white')
 if (e/'routes.json').exists():
  for r in json.loads((e/'routes.json').read_text(encoding='utf8')):
   d.line([(80+x/4,90+z/4) for x,z in r['points_xz']],fill=(244,200,111),width=2)
 d.polygon([(112,125),(102,158),(112,151),(122,158)],fill='white');d.text((101,100),'N',font=sm,fill='white')
 d.line((105,1540,230,1540),fill='white',width=4);d.text((110,1508),'500 블록',font=sm,fill='white');d.text((80,1640),'북쪽 = −Z  |  왼쪽·아래 축 = 전역 Z / X  |  개념 이미지·게임 화면 아님',font=sm,fill='white')
 canvas.save(D/'Preview/W01_Design_Plan.png')
if __name__=='__main__':main()
