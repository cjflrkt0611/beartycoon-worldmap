from terrain_io import *
import importlib,math
q=importlib.import_module('02_verify');S=importlib.import_module('02_islands')
def run():
    dx,dz=S.shift[8];box=(4322+dx,4479+dz,4858+dx,4585+dz);rng=np.random.default_rng(702)
    tree={}
    for _ in range(150):
        x=int(rng.integers(box[0]+6,box[2]-5));u=x-dx;side=rng.choice([-1,1]);z=round(4530+19*math.sin(u/55)+dz+side*rng.integers(8,27))
        if S.dest[z,x]!=8:continue
        col=q.col(x,z);g=int(surface(col[:,None,None])[0,0])
        if g<66 or names[col[g+64]]!='grass_block':continue
        if any(math.hypot(x-a,z-b)<7 for a,b in tree):continue
        tree[x,z]=(g,int(rng.integers(5,9)),int(rng.integers(3,5)))
    vox={}
    for (x,z),(g,ht,r) in tree.items():
        for yy in range(-2,3):
            radius=r-abs(yy)//1
            for zz in range(-radius,radius+1):
                for xx in range(-radius,radius+1):
                    if xx*xx+zz*zz<=radius**2+1:vox.setdefault((x+xx,z+zz),{})[g+ht+yy]=getid('jungle_leaves')
        for yy in range(g+1,g+ht+1):vox.setdefault((x,z),{})[yy]=getid('jungle_log')
    foliage=[i for i,n in enumerate(names) if n.endswith(('_leaves','_log','_wood'))]
    def grow(x,z,g,c):
        if S.dest[z,x]!=8:return
        c[g+65:][np.isin(c[g+65:],foliage)]=0
        for y,k in vox.get((x,z),{}).items():
            if y>g:c[y+64]=k
    edit_area('포니숲길',box,grow)
if __name__=='__main__':run()
