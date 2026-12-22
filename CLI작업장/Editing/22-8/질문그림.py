"""질문 문서에 넣을 모음 그림(모음_*.png 칸을 잘라 다시 묶음)."""
import importlib.util; from pathlib import Path; from PIL import Image
D=Path(__file__).parent
src=(D/'모아그림.py').read_text(encoding='utf8'); VIL=eval(src[src.index('VIL = ')+6:src.index('\nE = G.log')])
def cell(i):
    for v,ids in VIL.items():
        if i in ids:
            k=ids.index(i); im=Image.open(D/f'모음_{v}.png'); return im.crop((k%5*380,k//5*365,k%5*380+380,k//5*365+365))
def sheet(name,ids,n=4):
    s=Image.new('RGB',(380*n,365*((len(ids)+n-1)//n)),'white')
    for j,i in enumerate(ids): s.paste(cell(i),(j%n*380,j//n*365))
    s.save(D/f'질문_{name}.png')
sheet('반복',[24,121,122,123,134,135,21,22,26,128,142,143,125,126,130,140])
sheet('바람반복',[101,109,110,103,90,119,107,108,112,116,111,113])
sheet('밋밋한건물',[83,133,136,124,131,132,79,53])
sheet('사다리',[5,4,142,55,49,9,133,127])
im=Image.open(D/'피라미드_1층.png').crop((230,370,650,640)); im.resize((im.width*2,im.height*2),0).save(D/'질문_미로.png')
