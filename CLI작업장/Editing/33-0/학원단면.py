from 도구 import *; b=(1690,1910,4700,4940,-24,130); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); H,Z,X=V.shape
RK=['stone','andesite','granite','diorite','tuff','deepslate','cobbled_deepslate','copper_ore','iron_ore','coal_ore','gravel','dirt','grass_block','coarse_dirt','rooted_dirt','podzol','cobblestone','mossy_cobblestone','terracotta','brown_terracotta','orange_terracotta','light_gray_terracotta','cyan_terracotta','gray_terracotta','packed_mud','mud','clay','sand','calcite','dripstone_block','moss_block','smooth_stone','raw_iron_block','light_gray_concrete_powder','light_gray_concrete','light_gray_wool']
air=(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]
print(collections.Counter(n[~air].tolist()).most_common(45))
for q,ax in ((4740,'z'),(4790,'z'),(4840,'z'),(4890,'z'),(1740,'x'),(1800,'x'),(1850,'x')):
    print(ax,q)
    for y in range(100,-22,-4):
        s=''
        for u in range(*( (b[0],b[1],2) if ax=='z' else (b[2],b[3],2))):
            i=(y-O[1],q-O[2],u-O[0]) if ax=='z' else (y-O[1],u-O[2],q-O[0]); m=n[i]
            s+='~' if TT['fluid'][V[i]] else '.' if air[i] else 'g' if m in('grass_block','dirt','coarse_dirt') else 'o' if m in('copper_ore','granite','terracotta','brown_terracotta','orange_terracotta') else '#' if m in('stone','andesite','diorite','tuff','deepslate','cobblestone','gravel','iron_ore','light_gray_concrete_powder') else 'c' if m.startswith('light_gray') else 'A'
        print(f'{y:>4}',s)
