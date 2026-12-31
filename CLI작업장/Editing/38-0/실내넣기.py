"""실내목록.json·실내물건.json 을 세계에 씀(15-1_고침.py + 선반 물건·현수막). python 실내넣기.py <세계 폴더 또는 '정본'> <plan|write>"""
import sys,json,struct,importlib.util,pathlib
sys.argv,av=[sys.argv[0]],sys.argv; H=pathlib.Path(__file__).resolve().parent; sp=importlib.util.spec_from_file_location('고침',H.parents[1]/'Source/15-1_고침.py'); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
if av[1]!='정본': T.L.AR=pathlib.Path(av[1])/'dimensions/minecraft/overworld/region'; T.game_on=lambda:False; T.lock=lambda *a:None
I={(q[0],q[1],q[2]):q[3] for q in json.load(open(H/'실내물건.json',encoding='utf8'))}; old=T.be_new; i4=lambda n:(3,struct.pack('>i',int(n)))
def be_new(x):
    n=x['후'].split('[')[0].split(':')[-1]
    if n.endswith('_banner') or n.endswith('_shelf'):
        e={'id':(8,'minecraft:'+('shelf' if n.endswith('_shelf') else 'banner')),'x':i4(x['x']),'y':i4(x['y']),'z':i4(x['z']),'keepPacked':(1,b'\x00')}
        if n.endswith('_shelf'):
            it=I.get((x['x'],x['y'],x['z']),[]); e['Items']=(9,(10,[{'Slot':(1,struct.pack('>b',k)),'id':(8,'minecraft:'+t),'count':i4(1)} for k,t in enumerate(it) if t])); e['align_items_to_bottom']=(1,b'\x01')
        return e
    return old(x)
T.be_new=be_new
fix=json.load(open(H/'실내목록.json',encoding='utf8')); r=T.apply(fix,'38-0_새벽녘실내' if av[1]=='정본' else '38-0_시험',av[2]); print('다름',r['다름_수'],r['다름'][:3])
