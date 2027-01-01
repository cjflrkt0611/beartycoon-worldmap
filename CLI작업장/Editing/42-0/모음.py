"""블록 그림 여러 장을 한 장으로: 모음.py 나올이름 그림..."""
import sys
from PIL import Image
P='../../Preview/42-0/'; I=[Image.open(P+f'블록_{k}.png') for k in sys.argv[2:]]; h=max(i.height for i in I); o=Image.new('RGB',(sum(i.width+8 for i in I),h)); x=0
for i in I: o.paste(i,(x,0)); x+=i.width+8
o.thumbnail((2000,2000)); o.save(P+sys.argv[1]+'.png')
