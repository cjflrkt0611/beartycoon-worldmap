from terrain_io import *
import importlib,math
q=importlib.import_module('02_verify')
def wind(label,cx,cz):
    pts=list(dict.fromkeys(tuple(p) for p in json.loads((OUT/f'Editing/02_{label}_중심선.json').read_text())))
    hits=[];galleries=0
    for x,z,y in pts:
        col=q.col(x,z)
        if not np.any(col[y+69:]):continue
        a=math.atan2(z-cz,x-cx);outside=False
        for ang in (a,a-.35,a+.35):
            for r in range(1,24):
                u=x+round(math.cos(ang)*r);v=z+round(math.sin(ang)*r);line=q.col(u,v)
                if np.any(line[y+66:y+68]):break
                if not np.any(line[y+66:]):outside=True;break
            if outside:break
        if not outside:hits.append([x,z,y])
        else:galleries+=1
    return dict(samples=len(pts),enclosed=len(hits),gallery=galleries,ratio=round(len(hits)/len(pts),4)),hits
if __name__=='__main__':
    for lab,x,z in [('바람W',4489,1941),('바람S',5067,2214)]:print(lab,wind(lab,x,z)[0])
