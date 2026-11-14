import sys,json; sys.path.insert(0,'/home/claude/r2/scripts')
from walk import walk
from canyon_track import track
E='/mnt/user-data/uploads/베어타이쿤 월드맵/통합월드_W07/Editing/'
L='/home/claude/r2/log/'
R={}
def run(name,t,pad=5):
    r=walk(t,pad); R[name]={k:v for k,v in r.items() if k!='path'}; print(name,R[name],flush=True)
    return r
S=json.load(open(E+'02_서봉_최종경로.json')); D=json.load(open(E+'02_동봉_최종경로.json'))
run('서봉1',S[0]); run('서봉2',S[1]); run('서봉3',S[2]); run('동봉1',D[0]); run('동봉2(재경로)',json.load(open(L+'동봉2_전체경로.json'))); run('동봉3',D[2])
run('협곡(북측통로→제단 북다리→바닥→남다리→늪측)',track('n'),6)
can=json.load(open(E+'02_협곡_연결경로.json',encoding='utf8'))
for k,t in can.items(): run(k,t)
t=json.load(open(L+'track_연결고원.json'))+[[x,1854,217] for x in range(4277,4328)]+json.load(open(L+'track_W고원상부.json'))
run('툰드라→연결고원→W다리→W고원 도로',t,4)
run('S고원 지그재그(도로 끝→고원 도로)',json.load(open(L+'track_바람S.json')),4)
P=json.load(open(L+'track_포니.json'))
run('포니 주길(선착장→마을→남해안→관문협곡·아치→대협곡→제단 터)',P['R1'],4)
run('포니 해변 연결(협곡 합류점→서쪽 해변)',P['R2'],4)
run('포니 동서 숲길(해변→고원 경사로→숲길→다리→전망→평원 하강→평원 길)',json.load(open(L+'track_포니_숲길전체.json')),6)
json.dump(R,open(L+'final_walk.json','w'),ensure_ascii=False,indent=1)
