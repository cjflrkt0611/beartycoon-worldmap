from terrain_io import *
import importlib
from math import hypot,sin,cos,exp
islands=importlib.import_module('02_islands')
G=islands.g;dx,dz=islands.shift[8]
def remodel(x,z,g,col):
    if islands.dest[z,x]!=8:return
    u,v=x-dx,z-dz
    if g<62:return
    # Northern canyon opens towards the western beach; both rims grow from the island.
    axis=4490+48*sin((v-4390)/49)+.51*(v-4390)
    river=u-axis
    coast=min(1,max(0,(g-62)/9)); edge=coast*coast*(3-2*coast)
    canyon=exp(-((v-4460)/112)**4)
    rim=exp(-((abs(river)-48-7*cos(v/26))/28)**2)
    plain=exp(-((u-4743)/92)**4-((v-4455)/75)**4)
    hills=78+10*sin(u/51+v/95)+9*cos(v/42-u/121)
    target=hills+(35+8*cos(v/30))*rim*canyon-14*canyon*exp(-(river/24)**4)
    target=target*(1-plain)+(69+3*cos(u/21)+2*sin(v/35))*plain
    beach=exp(-((u-4380)/63)**4-((v-4520)/105)**4);target=target*(1-.72*beach)+68*.72*beach
    port=exp(-((u-4422)/38)**4-((v-4636)/30)**4);target=target*(1-port)+70*port
    altar=exp(-((u-4494)/14)**4-((v-4394)/12)**4);target=target*(1-altar)+70*altar
    y=max(63,round(g+(target-g)*edge))
    archz=4450; archcenter=4490+48*sin((archz-4390)/49)+.51*(archz-4390)
    depth=abs(v-archz-4*sin((u-archcenter)/25))
    arch=abs(u-archcenter)<58 and depth<6+2*cos(u/17)
    westbeach=beach>.46
    black=v>4670+12*sin(u/45) and (g<80 or v>4740)
    road=abs(u-(4423+.36*(4640-v)+18*sin((v-4620)/46)))<3.7 and 4470<v<4670
    forest=abs(v-4530-19*sin(u/55))<3.6
    trail=plain>.12 and abs(u-4740-19*sin(v/29))<2.5
    green=(river/37)**2>1.4 or canyon<.3
    mat='basalt' if black else 'sand' if westbeach else 'gravel' if plain>.32 else 'grass_block' if green else 'terracotta'
    if road or forest or trail:mat='dirt_path'
    if port>.65:mat='grass_block'
    prev=col.copy();col[min(g,y)-2+64:y+64]=getid('stone');col[y+62:y+64]=getid('dirt' if mat in ('grass_block','dirt_path') else mat)
    col[y+64]=getid(mat);col[y+65:]=0
    if 4520<v<4560 and not forest and not road and abs(v-4530-19*sin(u/55))<23:
        above=prev[g+65:]
        if len(above) and np.any(above) and all(names[k] in ('air','oak_log','oak_leaves','jungle_log','jungle_leaves','short_grass','fern') for k in np.unique(above)):
            n=min(len(above),319-y);col[y+65:y+65+n]=above[:n]
    if arch:
        roof=round(97+9*cos((u-archcenter)/51)+(2*cos(depth*.35)))
        bottom=round(roof-6-13*(abs(u-archcenter)/58)**2)
        if abs(u-archcenter)>48:bottom=min(bottom,y)
        col[max(y,bottom)+64:roof+65]=getid('terracotta')
    if road and 4580<v<4618 and (v%15)<9 and u>4423+.36*(4640-v)+18*sin((v-4620)/46)+2:
        col[y+65]=getid('mossy_cobblestone')
if __name__=='__main__':
    box=(4320+dx,4342+dz,4861+dx,4794+dz)
    a,b=edit_area('포니',box,remodel);plot('포니',a,b,box,4450+dz)
