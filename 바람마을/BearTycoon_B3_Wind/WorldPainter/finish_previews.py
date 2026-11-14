from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;O=D.parent/'Preview';font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
labels={'B3_Overview':'B3 WIND VILLAGE | Two independent entrances; X/Z bridges','B3_South_Wrap':'ENTRANCE A | SOUTH cliff shelves, no added hill','B3_SE_Gallery':'ENTRANCE B | Independent SE cliff ascent','B3_BR01':'BR01 | X/Z aligned deck with shallow sag'}
for name,label in labels.items():
 p=O/(name+'.png');im=Image.open(p).convert('RGB');rgb=np.asarray(im);mask=(rgb.min(2)<175)&(np.indices(rgb.shape[:2])[0]>110);yy,xx=np.where(mask);bbox=(max(0,int(xx.min())-22),max(0,int(yy.min())-22),min(im.width,int(xx.max())+23),min(im.height,int(yy.max())+23));scene=im.crop(bbox)
 out=Image.new('RGB',(scene.width,scene.height+87),'#e8eff1');out.paste(scene,(0,55));dr=ImageDraw.Draw(out);dr.text((18,16),label,font=ImageFont.truetype(font,19),fill='#18323f');dr.text((18,out.height-24),'Built terrain data render | Not an in-game screenshot | Detail views are cropped',font=ImageFont.truetype(font,13),fill='#4d626b');out.save(p);Image.open(p).load()
# Three details in one compact sheet, so the real entrance can be reviewed together.
panels=[]
for name in ['B3_South_Wrap','B3_SE_Gallery','B3_BR01']:
 im=Image.open(O/(name+'.png')).convert('RGB');im.thumbnail((1000,750));panels.append(im)
board=Image.new('RGB',(2000,1500),'#e8eff1');board.paste(panels[0],((1000-panels[0].width)//2,30));board.paste(panels[1],(1000+(1000-panels[1].width)//2,30));board.paste(panels[2],((2000-panels[2].width)//2,800));board.save(O/'B3_Entrance_and_Bridge_Details.png')
