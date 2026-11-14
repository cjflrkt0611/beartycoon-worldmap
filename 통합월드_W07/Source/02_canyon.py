from terrain_io import *
from math import hypot,sin,cos
import importlib
tile=importlib.import_module('02_runes').tile
actual=ROOT/'통합월드_W05/QA/actual'
g=np.load(actual/'ground.npy',mmap_mode='r')
f=np.load(actual/'fluid.npy',mmap_mode='r')
def profile(z):
    ref=np.interp(z,[3500,3650,3700,3840,3960,4040],[1785,1800,1796,1772,1781,1775])
    xx=np.arange(int(ref)-40,int(ref)+41)
    return np.average(xx,weights=np.exp(-.5*(g[z,xx]-g[z,xx].min()))*np.exp(-((xx-ref)/25)**2))
zs=np.arange(3550,4041)
axis=np.array([profile(z) for z in zs])
axis=np.convolve(np.pad(axis,(6,6),mode='edge'),np.ones(13)/13,mode='valid')
def bank(x,z,old,col):
    if not 3550<=z<=4040:return
    p=z-3550;c=axis[p];dx=x-c
    bend=np.exp(-((z-3800)/18)**2)
    c=c*(1-bend)+1785*bend
    dx=x-c
    road=6.7+5*bend+sin(z*.077)*.45
    edge=3.65+.38*sin(z*.062)
    rad=hypot(x-1785,z-3800)
    water=rad<=10.7 and tile(x-1785,z-3800)=='moat'
    channel=abs(dx+1.8)<3.1+.75*sin(z*.054)
    # The northern approach follows the existing dry thalweg until it meets water.
    y=max(66,int(round(np.median(g[z,max(0,round(c)-2):round(c)+3]))))
    if 3697<=z<=3980:y=66
    if rad<7.53:
        col[64+64:67+64]=getid('stone');col[67+64]=getid(tile(x-1785,z-3800));col[68+64:]=0
        if (x-1785)**2+(z-3800+5)**2<=2:col[68+64]=getid('mossy_stone_bricks')
        return
    if water or (channel and y==66):
        col[64+64]=getid('gravel');col[65+64:67+64]=getid('water');col[67+64:]=0
        if water and x==1785 or water and abs(x-1785)<=2 and abs(z-3800)>=7:
            col[67+64]=getid('stone_bricks')
        return
    if abs(dx-road)<=edge or rad<=12:
        floor=y
        col[min(old,floor)+64:floor+64]=getid('stone');col[floor+64]=getid('dirt_path' if abs(dx-road)<=edge else 'gravel')
        col[floor+65:]=0
        return
    if 10<rad<17 and z<3798 and old>75:
        floor=round(68+(rad-11)*2.4); floor=min(old,max(floor,68))
        col[floor+65:]=0;col[floor+64]=getid('mossy_stone_bricks' if x<1784 else 'stone_bricks')
        if 14<rad<15.5:col[floor+64]=getid('chiseled_stone_bricks')
        if (x,z) in [(1774,3794),(1796,3794),(1793,3790)]:col[floor+65:floor+67]=getid('cracked_stone_bricks')
box=(1742,3550,1828,4040)
if __name__=='__main__':
    a,b=edit_area('협곡',box,bank);plot('협곡',a,b,box,3800)
