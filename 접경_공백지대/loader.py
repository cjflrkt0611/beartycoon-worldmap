from build import *
from common import plain
s=(D/'loader05.py').read_text(encoding='utf-8-sig');s=s[s.index('def main():'):]
a=s.index(' rows=set()');b=s.index(' home=Path.home()',a)
s=s[:a]+""" rows=[]
 mid=mmap(folder/'center.npy')
 for j in range(1,11):
  zs,xs=np.where(mid==j)
  for x,z in zip(xs[::max(1,len(xs)//500)],zs[::max(1,len(zs)//500)]):
   v,_=volumes(rootat(dest,int(x)//16,int(z)//16));col=v[:,int(z)%16,int(x)%16];h=np.where(col!=0)[0][-1]
   if names[col[h]] in ('grass_block','gravel','andesite','podzol','basalt','snow_block','sand','terracotta','mud'):rows.append(f'{x+.5},{z+.5},{h-63}')
 (folder/'walk.csv').write_text('\\n'.join(rows));save(folder/'palette.json',[plain(k) for k in states])
"""+s[b:]
s=s.replace("src=D/'ValidateRiverbend.java'","src=folder/'ValidateRiverbend.java'").replace('shutil.copytree(DST,mirror)','shutil.copytree(dest,mirror)').replace("D/'walk.csv'","folder/'walk.csv'").replace("E/'palette.json'","folder/'palette.json'").replace("(D/('loader_'","(folder/('loader_'")
import subprocess,zipfile,tempfile
exec(s)

