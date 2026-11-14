"""Remove ChatGPT's 15x15 altar/moat/amphitheater north of the new basin; re-lay a plain canyon."""
import sys; sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
from basin_geo import *
ST,GR,WA,PA,AN=gid('stone'),gid('gravel'),gid('water'),gid('dirt_path'),gid('andesite')
nat=nat_ids()
def edit(x,z,gr,col):
    r,t=polar(x,z)
    if r<r_wall(t)+0.5: return                      # basin script owns this
    if math.hypot(x-1785,z-3800)>19 and not (1770<=x<=1800 and 3780<=z<=3812): return
    wl=round(np.interp(z,[3779,3806,3812],[1782,1778,1777]))
    if wl<=x<=wl+8:                                    # channel
        col[60+64:64+64]=ST; col[64+64]=GR; col[65+64:67+64]=WA; col[67+64:]=0; return
    if wl+9<=x<=1798:                                  # dry canyon floor: bank then path
        col[60+64:66+64]=ST; col[66+64]=PA if x>=1791 else GR; col[67+64:]=0; return
    if x<wl:
        c=w05col(x,z); gw=319-int(np.argmax(nat[c][::-1]))
        haswater=any(names[i]=='water' for i in c[60+64:90+64])
        if gw>=68 and not haswater:
            col[:]=c
        else:
            col[60+64:67+64]=AN; col[67+64]=gid('gravel'); col[68+64:]=0
        return
    # x>1798: leave natural east wall, but strip altar masonry if any sits on top
    for y in range(66,90):
        if names[col[y+64]] in ('stone_bricks','mossy_stone_bricks','chiseled_stone_bricks','smooth_stone','cracked_stone_bricks'):
            col[y+64]=0
if __name__=='__main__':
    a,b=edit_area('보스_구제단철거',(1764,3778,1802,3820),edit)
    np.savez('/home/claude/r2/log/보스_구제단철거.npz',a=a,b=b)
