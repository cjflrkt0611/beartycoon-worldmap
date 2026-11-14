from shared import *
import engine
def samples():
    pts=[]; groups={}
    def add(name,rows):
        rows=list(rows);groups[name]=len(rows);pts.extend(rows)
    for r in js(Q/'routes.json'):
        add(r['name'],[(x+.5,z+.5,y+1.) for x,y,z in r['xyz']])
    for k in 'AB':
        add('B3 하부 계곡 '+k,[(x+.5,z+.5,y+1.) for x,y,z in js(QA/('B3_valley_'+k+'.json'))])
    src=ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter/collision_samples.csv'
    add('B3 원본 내부 계단·다리',[(float(x)+4104,float(z)+1054,float(y)) for x,z,y,key in (row.split(',') for row in src.read_text().splitlines())])
    add('상하좌우 연속 보행 좌표',[tuple(map(float,row.split(','))) for row in (Q/'cardinal.csv').read_text().splitlines()])
    qsave('collision_groups.json',groups);(Q/'collision_w02.csv').write_text(''.join(f'{x},{z},{y}\n' for x,z,y in pts))
def main():
    engine.sample_points=samples;engine.NEW=W04;engine.QA=Q
    try:engine.main()
    finally:
        log=(Q/'engine_26_2.log').read_text(encoding='utf8',errors='replace')
        qsave('engine.json',{'save':'W04','version':'26.2','world_load':'WORLD_LOAD_PASS' in log,'collision':next((l.split('COLLISION_SHAPE_CHECK ')[-1] for l in log.splitlines() if 'COLLISION_SHAPE_CHECK' in l),None),'client_walk':False,'live_fluid_ticks':False})
if __name__=='__main__':main()
