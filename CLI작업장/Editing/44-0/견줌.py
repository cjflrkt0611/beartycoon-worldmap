import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44]; from 보기 import *; from PIL import ImageDraw,ImageFont
if __name__=='__main__':
    ks=sys.argv[2:]; F=ImageFont.truetype('malgunbd.ttf',26)
    with Pool(4) as p: R=p.map(one,[(k,h) for k in ks for h in('전','후')],chunksize=1)
    I=Image.new('RGB',(1806,563*len(ks)),(250,250,250))
    for i,o in enumerate(R): ImageDraw.Draw(o).text((12,8),'지금' if i%2==0 else '꾸민 뒤',font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(20,20,20)); I.paste(o,(i%2*906,i//2*563))
    I.save(sys.argv[1],quality=90)
