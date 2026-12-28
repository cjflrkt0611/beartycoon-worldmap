from 공 import *
b=(1690,1960,4470,4760,-35,175); V=rdw(*b); O=(b[0],b[4],b[2]); k=sys.argv[1]
if k=='후': put(V,O,sys.argv[2].split(','))
eyes(V,O,[('같은 자리 '+('지금' if k=='전' else '고친 뒤'),(1822.9,22.8,4508),(1822,8,4540),75)],f'_사용자_{k}.png',size=(1100,640),cols=1)
