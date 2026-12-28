from 자동 import *
c,b,a=chg('바람벽'); ea=(TT['air']|TT['plant'])[a]; eb=(TT['air']|TT['plant'])[b]; na,nb=names(a),names(b)
print('파냄',int((ea&~eb).sum()),'메움',int((~ea&eb).sum()),'재질만',int((~ea&~eb).sum()))
nat=['stone','air','cave_air','andesite','dirt','grass_block','cobblestone','mossy_cobblestone','tuff','gravel','snow_block','snow','short_grass','tall_grass','fern','large_fern','bush','moss_block','moss_carpet','coarse_dirt','water','diorite','granite','leaf_litter','podzol','calcite','deepslate','packed_ice','ice','sand']
r=~np.isin(nb,nat); print('자연 아닌 것 없앰/바꿈',cnt(nb[r],60)); 
u=collections.Counter(map(tuple,np.c_[c[r][:,[0,2]]//32*32,(nb[r]!='')].tolist())); print(sorted(u.items(),key=lambda t:-t[1])[:30])
w=np.char.find(nb,'path')>=0; print('흙길',int(w.sum()))
for t in('spruce_log','oak_log','coal_ore'): pass
for n in sorted(set(nb[r].tolist())):
    if not n.endswith(('_ore','_leaves')): q=c[r&(nb==n)]; print(n,len(q),q[:4].tolist(),'→',cnt(na[r&(nb==n)],3))
