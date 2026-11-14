from world_edit import *
from PIL import ImageDraw,ImageFont
N=json.loads((ROOT/'block_names_04.json').read_text());A=np.load(ROOT/'blocks_04.npy',mmap_mode='r');E=np.load(ROOT/'north_04.npy',mmap_mode='r') if (ROOT/'north_04.npy').exists() else None
C={'grass_block':(91,135,66),'mud':(88,79,72),'stone':(128,132,135),'andesite':(119,123,127),'water':(48,100,120),'oak_leaves':(46,89,43),'cherry_leaves':(224,150,182),'stone_bricks':(164,163,154),'mossy_stone_bricks':(115,132,101),'cracked_stone_bricks':(137,140,131),'mossy_cobblestone':(103,121,87),'cobblestone':(133,136,130),'dirt_path':(158,132,85),'oak_log':(98,75,48),'dark_oak_wood':(65,47,32),'spruce_planks':(134,103,65),'dark_oak_planks':(76,54,35),'glass':(150,201,198),'moss_block':(83,116,45),'dirt':(121,87,60),'clay':(143,153,165),'glowstone':(240,202,105),'hay_block':(180,150,45),'crafting_table':(138,91,49),'deepslate':(65,67,72),'bedrock':(70,70,70)}
colors=np.array([C.get(n.split(':')[1],(103,112,70)) for n in N],np.uint8)
out=ROOT/'exports';out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',16)
def mapimage(a):
 mask=~np.isin(a,[0]+[i for i,n in enumerate(N) if n.endswith(('short_grass','fern','pink_petals','lily_pad'))]);h=a.shape[0]-1-np.argmax(mask[::-1],axis=0)
 top=np.take_along_axis(a,h[None],axis=0)[0];rgb=colors[top]
 shade=np.clip(.9+(np.roll(h,1,0)-h)*.035+(np.roll(h,1,1)-h)*.04,.45,1.17)
 return Image.fromarray(np.uint8(np.clip(rgb*shade[:,:,None],0,255)))
im=mapimage(A)
if E is not None:
 combined=Image.new('RGB',(1024,1536));combined.paste(mapimage(E),(0,0));combined.paste(im,(0,256));im=combined
offset=256 if E is not None else 0
d=ImageDraw.Draw(im)
def label(x,z,text,color):
 y=z+offset;d.ellipse((x-5,y-5,x+5,y+5),fill=color,outline='white');box=d.textbbox((x+9,y-11),text,font=font);d.rectangle((box[0]-3,box[1]-3,box[2]+3,box[3]+3),fill=(23,30,30));d.text((x+9,y-11),text,font=font,fill=color)
label(426,815,'학원 터 · 20,858블록²',(245,222,146))
label(605,824,'석교',(235,223,206))
report=json.loads((ROOT/'changes_04.json').read_text())
for i,obj in enumerate([x for x in report['objects'] if x['type']=='hut']):label(obj['pos'][0],obj['pos'][2],f'오두막 {i+1}',(244,191,105))
for obj in report['objects']:
 if obj['type']=='hollow_log':
  x,y,z=obj['pos'];d.ellipse((x-4,z+offset-4,x+4,z+offset+4),outline=(238,197,139),width=2)
 if obj['type']=='ruin':
  x,y,z=obj['pos'];d.rectangle((x-4,z+offset-4,x+4,z+offset+4),outline=(223,223,205),width=2)
if E is not None:
 d.line((0,256,1024,256),fill=(213,211,140),width=1);label(70,-120,'북쪽 사면 연장 · 256블록',(234,229,174))
im.save(out/'04_검수지도.png')
def render(cx,cz,title,filename,r=25,ymin=61,ymax=102):
 x0=cx-r;z0=cz-r;arr=A[ymin+64:ymax+65,z0:cz+r+1,x0:cx+r+1];solid=arr!=0
 faces=[];scale=11
 def proj(x,y,z):return ((x-z)*scale,(x+z)*scale*.5-y*scale)
 for j,z,x in zip(*np.where(solid)):
  n=int(arr[j,z,x]);name=N[n].split(':')[1]
  if name in ['short_grass','fern','pink_petals','lily_pad']:continue
  color=colors[n];y=j
  if j==arr.shape[0]-1 or not solid[j+1,z,x]:faces.append((x+z+y+.5,[proj(x,y+1,z),proj(x+1,y+1,z),proj(x+1,y+1,z+1),proj(x,y+1,z+1)],color))
  if name=='water':continue
  if x==arr.shape[2]-1 or not solid[j,z,x+1]:faces.append((x+z+y+.4,[proj(x+1,y,z),proj(x+1,y,z+1),proj(x+1,y+1,z+1),proj(x+1,y+1,z)],color*.78))
  if z==arr.shape[1]-1 or not solid[j,z+1,x]:faces.append((x+z+y+.3,[proj(x,y,z+1),proj(x+1,y,z+1),proj(x+1,y+1,z+1),proj(x,y+1,z+1)],color*.59))
 coords=np.array([p for _,poly,_ in faces for p in poly]);mi=coords.min(axis=0);ma=coords.max(axis=0)
 pic=Image.new('RGB',(int(ma[0]-mi[0]+60),int(ma[1]-mi[1]+100)),(228,233,223));dr=ImageDraw.Draw(pic)
 for _,poly,col in sorted(faces,key=lambda t:t[0]):
  dr.polygon([(p[0]-mi[0]+30,p[1]-mi[1]+65) for p in poly],fill=tuple(np.uint8(col)),outline=tuple(np.uint8(col*.9)))
 dr.text((24,18),title,font=font,fill=(29,47,37));pic.save(out/filename)
render(196,988,'오두막 1 · 실제 블록 데이터', '04_오두막.png',23,62,88)
render(253,605,'속 빈 통나무 · 실제 블록 데이터', '04_통나무.png',20,62,82)
render(248,865,'무너진 석재 구조물 · 실제 블록 데이터', '04_석재폐허.png',20,62,86)
render(633,824,'학원 터 동쪽 석교 · 실제 블록 데이터','04_석교.png',39,63,86)
print('previews saved')
