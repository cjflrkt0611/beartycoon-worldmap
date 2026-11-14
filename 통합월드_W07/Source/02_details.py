from terrain_io import *
import importlib
h=importlib.import_module('02_fluid')
def run():
    pillars={(1773,3791):3,(1774,3791):2,(1773,3792):1,(1774,3810):2,(1773,3810):1,(1776,3788):2}
    def relief(x,z,g,c):
        if (x,z) in pillars:
            yy=319-int(np.argmax((c!=0)[::-1]));k=pillars[x,z]
            if names[c[yy+64]]=='water':return
            c[yy+65:yy+65+k]=getid('mossy_stone_bricks');c[yy+64+k]=getid('chiseled_stone_bricks')
    edit_area('제단부조',(1770,3785,1779,3812),relief)
    # Make saved flowing states eligible for the engine's first scheduled fluid tick.
    import struct,zlib
    marks=json.loads((OUT/'Editing/02_온천_낙차.json').read_text(encoding='utf8'))
    by_region={}
    for flows in marks.values():
        for flow in flows:
            x,z=flow['from_xz'];u,w=flow['to_xz']
            for xx in range(min(x,u)-2,max(x,u)+3):
                for zz in range(min(z,w)-2,max(z,w)+3):
                    by_region.setdefault((xx//512,zz//512),{}).setdefault((zz//16%32)*32+xx//16%32,set()).add((xx,zz))
    for (rx,rz),sets in by_region.items():
        path=region_path(WORLD,rx,rz);raw=path.read_bytes();buf=bytearray(raw[:8192])
        for i in range(1024):
            rec=payload(raw,i)
            if rec is None:continue
            if i in sets:
                root=chunk(raw,i);v,_=volumes(root);ticks=root['fluid_ticks'][1][1]
                existing={(t['x'][1],t['y'][1],t['z'][1]) for t in ticks}
                for x,z in sets[i]:
                    for y in range(59,78):
                        if names[v[y+64,z%16,x%16]]=='water' and (x,y,z) not in existing:
                            ticks.append({k:(3,val) for k,val in [('x',x),('y',y),('z',z),('t',5),('p',0)]}|{'i':(8,'minecraft:water')})
                rec=zlib.compress(serialize(root),5)
            ent=struct.pack('>IB',len(rec)+1,2)+rec;ent+=bytes(-len(ent)%4096)
            buf[i*4:i*4+4]=struct.pack('>I',(len(buf)//4096<<8)+len(ent)//4096);buf.extend(ent)
        tmp=path.with_suffix('.stage02');tmp.write_bytes(buf)
        check=tmp.read_bytes()
        for i in sets:
            assert chunk(check,i)['fluid_ticks'][1][1]
            assert all(np.array_equal(a,b) for a,b in zip(volumes(chunk(check,i)),volumes(chunk(raw,i))))
        tmp.replace(path)
if __name__=='__main__':run()
