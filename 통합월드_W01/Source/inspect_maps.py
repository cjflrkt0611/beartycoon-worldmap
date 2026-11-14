from common import *
from PIL import Image,ImageDraw,ImageFont
def color(n):
 n=n.split(':')[-1]
 if n=='water':return (37,143,185)
 if n=='lava':return (255,92,12)
 if n=='sunflower':return (246,198,43)
 if 'snow' in n or n=='white_wool':return (233,240,238)
 if 'ice' in n:return (138,201,218)
 if 'leaves' in n:return (40,99,54)
 if 'grass' in n or 'moss' in n:return (104,148,69)
 if 'sand' in n:return (215,192,128)
 if 'terracotta' in n:return (162,99,65)
 if 'path' in n:return (177,137,84)
 if 'log' in n or 'wood' in n or 'planks' in n:return (92,68,43)
 if 'dirt' in n or 'podzol' in n or 'mud' in n:return (118,99,68)
 if 'basalt' in n or 'blackstone' in n:return (64,64,65)
 if 'obsidian' in n:return (43,35,54)
 return (144,143,133)
def main():
 sheet=Image.new('RGB',(2000,2200),(16,26,34));draw=ImageDraw.Draw(sheet)
 for i,code in enumerate(SOURCES):
  p=D/'Editing/Sources'/code
  if not (p/'surface.npz').exists():continue
  a=np.load(p/'surface.npz');pal=json.loads((p/'palette.json').read_text(encoding='utf8'))
  h=a['height'].astype(float);dz,dx=np.gradient(h);shade=np.clip(.85-dx*.07-dz*.11,.35,1.35)
  rgb=np.asarray([color(s['Name']) for s in pal],float)[a['topid']]*shade[:,:,None]
  im=Image.fromarray(np.uint8(np.clip(rgb,0,255)));im.thumbnail((950,500));x=(i%2)*1000;y=(i//2)*550
  sheet.paste(im,(x,y+40));draw.text((x+20,y+10),code,fill='white',font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25))
  im.save(D/f'Preview/source_{code}.png')
 sheet.save(D/'Preview/source_inventory.png')
if __name__=='__main__':main()
