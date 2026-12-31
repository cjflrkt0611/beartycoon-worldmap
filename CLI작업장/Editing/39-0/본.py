"""39-0 새벽녘 위에서 본 지도 + 눈높이 견본(읽기만). python 본.py <저장 폴더>"""
import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../37-1'); sys.path[:0]=['.']; from 걷는땅 import *
if __name__=='__main__':
    o=Path(sys.argv[1]).resolve(); b=(2990,3330,3010,3330,60,150); V,nm=read(b); topmap(V,(b[0],b[4],b[2]),o/'town.png',scale=5,grid=20)
    I=Image.open(o/'town.png').convert('RGB'); I.crop((0,0,850,850)).save(o/'t1.png'); I.crop((850,0,1700,850)).save(o/'t2.png'); I.crop((0,800,850,1600)).save(o/'t3.png'); I.crop((850,800,1700,1600)).save(o/'t4.png'); print(I.size)
