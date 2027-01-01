"""꾸밈.json 을 정본에 바뀐 칸만 얹음(잠금·백업·게임 꺼짐 확인은 15-1_고침). python 넣기.py <plan|write> [이름…](이름을 주면 그것들을 모아 44-0_들판세곳, 화산 것이면 45-0_화산세곳 으로)"""
import sys,json,importlib.util,pathlib
m=sys.argv[1]; NS=sys.argv[2:]; sys.argv=sys.argv[:1]; H=pathlib.Path(__file__).resolve().parent; sp=importlib.util.spec_from_file_location('고침',H.parents[1]/'Source/15-1_고침.py'); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
print('게임 켜짐',T.game_on()); r=T.apply(sum([json.load(open(H/f'본/{n}.json',encoding='utf8')) for n in NS or ['꾸밈']],[]),('45-0_화산세곳' if {'불탄숲','묻힌집','돌기둥'}&set(NS) else '44-0_들판세곳') if NS else '44-0_들판꾸밈',m); print({k:v for k,v in r.items() if k!='다름'},'다름',len(r['다름']),r['다름'][:3])
