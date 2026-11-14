from terrain_io import *
import importlib,math
C=importlib.import_module('02_canyon')
def soften(x,z,g,col):
    if not 3550<=z<=4040:return
    d=math.exp(-((z-3800)/18)**2);center=C.axis[z-3550]*(1-d)+1785*d;road=6.7+5*d+math.sin(z*.077)*.45
    edge=road+3.65+.38*math.sin(z*.062)
    offset=x-center-edge
    # Local cross sections broaden at the foot and steepen back into intact bedrock.
    if not 0<offset<24:return
    if col[g+64]==getid('dirt_path') or abs(x-1785)<=12 and abs(z-3800)<=17:return
    floor=max(66,int(round(np.median(C.g[z,round(center)-2:round(center)+3]))))
    if 3697<=z<=3980:floor=66
    y=round(floor+1+(.85+.19*math.cos(z/24))*offset**1.66)
    if y>=g:return
    col[y+65:]=0;col[y+64]=getid('moss_block' if offset<4 and math.sin(z/17)>.42 else 'andesite' if math.cos(z/27+offset/13)>.36 else 'stone')
if __name__=='__main__':
    edit_area('협곡벽산록',(1750,3550,1855,4040),soften)
