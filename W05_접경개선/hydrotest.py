from revision import *
from scipy.interpolate import PchipInterpolator
from shutil import copyfile
cols=set()
for spec in js(WORK/'hydrology.json')['channels'].values():
 points=np.array(spec['xz']);ds=np.r_[0,np.cumsum(np.hypot(*np.diff(points,axis=0).T))];xy=PchipInterpolator(ds,points,axis=0)(np.arange(ds[-1]+.1));r=16
 for x,z in xy.astype(int):
  cols.update((x+a,z+b) for a in range(-r,r+1) for b in range(-r,r+1) if a*a+b*b<=r*r)
(WORK/'waters.txt').write_text('\n'.join(f'{x} {z}' for x,z in sorted(cols)))
f=HERE/'client.py';s=f.read_text(encoding='utf-8-sig')
if 'Hydro8.java' not in s:s=s.replace("D/'Checks.java',","D/'Checks.java',D/'Hydro8.java',").replace("shutil.copyfile(D/'Editing/lanes.json'","shutil.copyfile(D/'Editing/waters.txt',work/'waters.txt');shutil.copyfile(D/'Editing/lanes.json'")
f.write_text(s,encoding='utf8')
f=HERE/'Checks.java';s=f.read_text(encoding='utf8')
if 'Hydro8.scan' not in s:s=s.replace('if(first){time','Hydro8.scan(l,first);if(first){time')
f.write_text(s,encoding='utf8')
