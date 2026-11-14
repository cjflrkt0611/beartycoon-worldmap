from revision import *
import atlas
def render(label='photos'):
 folder=HERE/'Preview';folder.mkdir(exist_ok=True);cams=js(WORK/'cameras.json');lst=sorted((HERE/f'QA/client_after_{label}/screenshots').glob('*.png'))
 assert len(lst)==len(cams)
 im=Image.new('RGB',(1056,60+213*math.ceil(len(cams)/3)),'#152024');d=ImageDraw.Draw(im)
 for i,(cam,p) in enumerate(zip(cams,lst)):
  shutil.copyfile(p,folder/(cam[0]+'.png'));img=Image.open(p).crop((0,0,1000,475)).resize((338,160));x=12+i%3*348;y=48+i//3*213;im.paste(img,(x,y));atlas.label(d,(x,y+165),cam[0],17,atlas.INK)
 atlas.label(d,(12,8),'Minecraft Java 26.2  |  수정 구간의 게임 화면',24,atlas.INK,True);im.save(folder/'게임_검수.jpg',quality=92)
if __name__=='__main__':render(sys.argv[1] if len(sys.argv)>1 else 'photos')


