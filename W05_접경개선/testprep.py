from revision import *
import re
# Reuse the actual game survey harness on a temporary copy of this revision.
survey=(D/'SurveyWalk.java').read_text(encoding='utf8');(HERE/'SurveyWalk.java').write_text(survey,encoding='utf8')
checks=(D/'Checks.java').read_text(encoding='utf8').replace('{1841,64,1813}', '{1841,64,1813},{3438,82,4996},{3434,74,4928},{3385,66,4884},{1391,66,3234},{1253,65,3320},{1248,63,3559},{1948,64,820}')
(HERE/'Checks.java').write_text(checks,encoding='utf8')
for name in ['lanes.json']:shutil.copyfile(ED/name,WORK/name)
paths=js(WORK/'routes.json');save(WORK/'walk.json',[{'xyz':[[x,y/2,z] for x,y,z in path]} for path in paths])
def cam(n,x,z,y,tx,tz,ty):
 return [n,x,z,y,math.degrees(math.atan2(tx-x,tz-z)),math.degrees(math.atan2(ty-y-1.62,math.hypot(tx-x,tz-z)))]
save(WORK/'cameras.json',[cam('포니 협곡',4050,4395,int(G[4587,4562])+1,4000,4395,82),cam('마른 접경',1962,836,int(g[836,1962])+5,1948,820,66),cam('엘프숲 분류',1405,3245,int(g[3245,1405])+2,1384,3242,66),cam('아칼라 상단',3448,4993,85,3436,4996,79),cam('바람 남쪽 출구',4950,2239,209,4967,2200,206),cam('바람 남동 출구',5320,2164,225,5310,2120,222)])
s=(HERE/'client.py').read_text(encoding='utf-8-sig').replace("D.parent/'W05_부분개선/Editing/","D/'Editing/").replace("r['xyz'][::5]+[r['xyz'][-1]]","r['xyz']").replace("('gallery','clayphotos')","('gallery','clayphotos','photos')")
(HERE/'client.py').write_text(s,encoding='utf8')

