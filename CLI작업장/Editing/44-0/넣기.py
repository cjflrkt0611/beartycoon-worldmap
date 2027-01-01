"""꾸밈.json 을 정본에 바뀐 칸만 얹음(잠금·백업·게임 꺼짐 확인은 15-1_고침). python 넣기.py <plan|write> [이름…](이름을 주면 그것들을 모아 44-0_들판세곳, 화산 것이면 45-0_화산세곳 으로). 47-0 은 지역 이름으로: python 넣기.py plan 47-0_들판"""
import sys,json,importlib.util,pathlib
m=sys.argv[1]; NS=sys.argv[2:]; sys.argv=sys.argv[:1]; H=pathlib.Path(__file__).resolve().parent; sp=importlib.util.spec_from_file_location('고침',H.parents[1]/'Source/15-1_고침.py'); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
묶={'47-0_들판':'들밀밭 바람언덕 비버못 주막터 꽃바위 옛목장','47-0_설원':'눈녹은못 고사리숲 얼음못 눈솔숲','47-0_화산':'온천단 꺼진굴 등대터','47-0_노을숲':'호박밭 개울목 금빛나무 나무꾼','47-0_숲과산':'안개숲 이끼문 돌탑골','47-0_늪':'반딧불못 나룻배못 버섯둔덕','47-0_사막':'마른못 묻힌기둥 바람돌 골짜기샘 개미탑들 물마시는곳'}; 묶음={q:k for k,v in 묶.items() for q in v.split()}
if NS and NS[0] in 묶: NS=묶[NS[0]].split()   # 지역 이름 하나를 주면 그 지역 전부(지역마다 백업 따로)
print('게임 켜짐',T.game_on()); r=T.apply(sum([json.load(open(H/f'본/{n}.json',encoding='utf8')) for n in NS or ['꾸밈']],[]),(묶음[NS[0]] if NS[0] in 묶음 else '45-0_화산세곳' if {'불탄숲','묻힌집','돌기둥'}&set(NS) else '44-0_들판세곳') if NS else '44-0_들판꾸밈',m); print({k:v for k,v in r.items() if k!='다름'},'다름',len(r['다름']),r['다름'][:3])
