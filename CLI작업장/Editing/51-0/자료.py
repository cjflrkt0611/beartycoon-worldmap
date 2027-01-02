import json,random,collections,sys; D=sys.argv[1]; J=json.load(open('자리표.json',encoding='utf8')); import glob,os
종=[os.path.basename(f).split('_')[1] for f in sorted(glob.glob('곰/*_서.png'))]; g=collections.Counter(v['지역'] for v in J.values()); N=list(J); random.seed(2); pts=[1,5,10,30,50,100,170]; T=3000; r=dict.fromkeys(pts,0); gp=0
for t in range(T):
    random.shuffle(N); c=collections.Counter(); k=0; L=0; G=0
    for i,n in enumerate(N,1):
        p=J[n]['지역']; c[p]+=1; a=(c[p]==1)+(c[p]==-(-g[p]//2) and c[p]>1)+(i==170); k+=a
        if a: G=max(G,i-L); L=i
        if i in r: r[i]+=k
    gp+=G
print('라',{k:round(v/T,1) for k,v in r.items()},gp/T)
json.dump([dict(no=int(n),key=f'bt-hide-{n}',advancement=f'bt_hide:s{n}',kind=종.index(v['곰'])+1,kindName=v['곰'],region=v['지역'],place=v.get('꾸민곳') or v['곳'] or None,puzzle=v['퍼즐'],stand=[float(a) if '.' in a else int(a) for a in v['자리'].split()],solve=v['법'],state='on') for n,v in sorted(J.items(),key=lambda a:int(a[0]))],open(D+'/data/허버리_170.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
# 나안(2027-01-02 사용자 선택): 찾은 수마다 정해진 선물 13. 모두 수첩에서 받음(같은 날 '큰형 없이 가자')
단=[(1,'첫 친구','칭호'),(5,'허버리 귀 머리띠','모자'),(12,'귀 밝은 여행자','칭호'),(20,'도토리 모자','모자'),(30,'등에 메는 봇짐','등 장식'),(40,'따라다니는 친구','따라다니는 친구'),(50,'수첩 표지 바꾸기','수첩 꾸밈'),(65,'곰 발자국','걸음 꾸밈'),(80,'따라다니는 친구 고르기','따라다니는 친구'),(100,'꼬마 방울','찾기 도우미'),(125,'방울 소리 세 가지','방울 꾸밈'),(150,'허버리들의 비밀 친구','칭호')]
비={40:'가장 먼저 만난 종류가 따라옴. 만나지 않은 종류를 보여 주지 않으려는 것',80:'그때까지 만난 종류 가운데서만 고름. 뒤에 만난 종류도 더해짐',100:'못 찾은 허버리가 가까우면 딸랑거림. 모두 찾으려는 사람을 돕는 것이라 초반에 주지 않음'}
G=[dict(key=f'hide-step-{n:03d}',when=dict(found=n),name=a,type=b,**({'note':비[n]} if n in 비 else {})) for n,a,b in 단]+[dict(key='hide-all',when=dict(allOn=True),name='허버리들의 춤',type='몸짓')]
import re; assert len(G)==13 and len({x['key'] for x in G})==13 and all(re.fullmatch('[a-z0-9_-]{1,48}',x['key']) for x in G); json.dump(dict(status='찾은 수마다 정해진 선물로 확정(2027-01-02). 받는 조건과 번호는 확정, 이름과 13가지 내용은 임시',cosmeticOnly=True,showBeforeUnlock='받는 수만. 이름·그림·갈래는 숨김',tradable=False,gifts=G),open(D+'/data/선물_13.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
U='00000000-0000-0000-0000-000000000001'
json.dump(dict(note='모두 지어낸 예시',player=dict(uuid=U,name='예시플레이어'),found=[dict(uuid=U,bear=140,at='2026-12-30T21:07:12+09:00',via='play',mapVersion='50-0',hidden=None),dict(uuid=U,bear=19,at='2027-01-01T20:02:00+09:00',via='play',mapVersion='50-0',hidden=dict(at='2027-01-01T20:02:40+09:00',by='운영자나',reason='시험하며 생긴 기록'))],gift=[dict(uuid=U,key='hide-step-005',state='blocked',tries=3,at='2027-01-02T14:31:00+09:00',next='2027-01-02T14:36:00+09:00',why='5번째 만남'),dict(uuid=U,key='hide-step-040',state='stored',tries=1,at='2027-01-02T13:20:00+09:00',next=None,why='40번째 만남')],audit=[dict(id=1042,at='2027-01-02T14:33:00+09:00',by='운영자가',area='found',target=f'{U}/140',before=None,after='added',reason='장부 저장 전에 서버가 꺼짐',undoOf=None)]),open(D+'/data/예시_기록.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
B=json.load(open(D+'/data/화면배치.json',encoding='utf8'))
for n,v in B['screens'].items():
    if n[0]!='3' and not any(a['text']=='닫기' for a in v): v.append(dict(box=[995,58,1025,88],text='닫기'))
B['note']='box = [왼쪽, 위, 오른쪽, 아래], 1080x696 기준. 시안 그림은 두 배(2160x1392). 쪽 넘김 글자는 따로 그려져 있어 빠져 있음'; json.dump(B,open(D+'/data/화면배치.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
