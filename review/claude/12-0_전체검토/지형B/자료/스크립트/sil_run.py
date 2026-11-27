import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sil import *
G=load('ground',False); GN=load('gname',False); F=load('fluid',False)
lut0=blockcol()
def ours(x0,z0,x1,z1): s=(slice(z0,z1),slice(x0,x1)); return G[s],GN[s],F[s],lut0,x0,z0
def van(k):
    d=np.load(A/'van'/f'{k}.npz'); js=json.load(open(A/'van'/f'{k}.json',encoding='utf8'))
    o=d['origin']; return d['ground'],d['gname'],d['fluid'],lut_for(js['blocks']),int(o[0]),int(o[1])
jobs=json.load(open(A/(sys.argv[3] if len(sys.argv)>3 else 'sil_jobs.json'),encoding='utf8'))
tiles=[]
for j in jobs:
    src=ours(*j['box']) if j['src']=='ours' else van(j['src'])
    im,cam=view(*src,j['t'][0],j['t'][1],j['az'],j['dist'],j['up'])
    d=ImageDraw.Draw(im); d.rectangle([0,0,640,22],fill=(0,0,0)); d.text((4,3),f"{j['name']}  카메라({cam[0]},{cam[1]},{cam[2]})→({j['t'][0]},{j['t'][1]})",fill=(255,230,120) if j['src']!='ours' else (255,255,255),font=FN(13))
    tiles.append(im)
cols=2; rows=(len(tiles)+1)//2
S=Image.new('RGB',(cols*640,rows*300+36),(15,15,15)); dd=ImageDraw.Draw(S); dd.text((6,8),sys.argv[2] if len(sys.argv)>2 else '',fill=(255,255,255),font=FN(18))
for i,t in enumerate(tiles): S.paste(t,((i%cols)*640,36+(i//cols)*300))
S.save(FIG/sys.argv[1]); print('ok',S.size)
