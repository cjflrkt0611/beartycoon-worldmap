import sys; from PIL import Image; from pathlib import Path
R=Path(__file__).resolve().parents[3]; n=sys.argv[1]=='이름없음'; im=Image.open(R/('output/35-2_월드맵/우르시온_월드맵'+('_이름없음' if n else '')+'.png'))
for i,a in enumerate(sys.argv[2:]): x,y,w,h=map(int,a.split(',')); s=1.5; im.crop((int(x*s),int(y*s),int((x+w)*s),int((y+h)*s))).resize((w*2,h*2),Image.LANCZOS).save(R/f'CLI작업장/Preview/35-2/_자름{i}.png')
