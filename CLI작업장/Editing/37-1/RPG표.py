"""37-11 RPG팀에 줄 NPC 표(엑셀). 대사는 12/31 사용자 확정. python RPG표.py <openpyxl 폴더> <나갈 파일.xlsx>"""
import sys,json,collections; sys.path.insert(0,sys.argv[1])
from openpyxl import Workbook; from openpyxl.styles import Font,PatternFill,Alignment,Border,Side; from openpyxl.utils import get_column_letter as CL
from 카드 import G,M; from 마을표 import 마을; from 팩만들기 import WALK
nm=[m['이름'] for m in 마을]; order=nm+sorted({g['마을'] for g in G}-set(nm),key=lambda v:min(g['번호'] for g in G if g['마을']==v)); Q=[g for v in order for g in G if g['마을']==v]
방향=lambda y:['남','남서','서','북서','북','북동','동','남동'][round((y%360)/45)%8]; 기억={}
for g in G:
    for b in g['말']:
        if b['줌']: 기억[b['줌']]=(g['번호'],' · '.join(M[k]['이름'] for k in g['사람']),b['때'])
태그=lambda t:'bt_npc_'+t; F='맑은 고딕'; thin=Side(style='thin',color='D0D0D0'); wb=Workbook()
def sheet(name,head,rows,wd,wrap=(),ctr=()):
    ws=wb.create_sheet(name); ws.append(head); [ws.append(r) for r in rows]
    for c in ws[1]: c.font=Font(name=F,size=10,bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='3B5B4C'); c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
    ws.row_dimensions[1].height=30; prev=None; tone=False
    for r in ws.iter_rows(min_row=2):
        if r[0].value!=prev: tone=not tone; prev=r[0].value
        for c in r:
            c.font=Font(name=F,size=10); c.border=Border(bottom=thin); c.alignment=Alignment(vertical='center',wrap_text=head[c.column-1] in wrap,horizontal='center' if head[c.column-1] in ctr else None)
            if tone: c.fill=PatternFill('solid',fgColor='F3F7F4')
    for i,w in enumerate(wd,1): ws.column_dimensions[CL(i)].width=w
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    ws.page_setup.orientation='landscape'; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0; ws.sheet_properties.pageSetUpPr.fitToPage=True; ws.print_title_rows='1:1'; return ws
P=[[g['번호'],g['마을'],g['자리'],M[k]['이름'],M[k]['누구'],*p[:3],p[3],방향(p[3]),'앉음' if p[5] else '걸어 다님' if k in WALK else '서 있음',', '.join(f'{n}({d})' for n,_,_,d in g['가리킴']),k] for g in Q for k,p in g['사람'].items()]
R=[]
for g in Q:
    for b in sorted(g['말'],key=lambda b:{'처음':0,'다시':2}.get(b['때'],1)): R+=[[g['번호'],g['마을'],g['자리'],b['때'] if b['때'] in('처음','다시') else '조건',i,M[w]['이름'],t,'' if b['때'] in('처음','다시') else b['때']] for i,(w,t) in enumerate(b['줄'],1)]
    for j,q in enumerate(g['혼잣말'],1): R+=[[g['번호'],g['마을'],g['자리'],f'혼잣말 {j}',i,M[w]['이름'],t,'차례로 주고받음' if len(q)>1 else ''] for i,(w,t) in enumerate(q,1)]
K=[]
for g in Q:
    for b in g['말']:
        if b['때'] in('처음','다시') and not b.get('선물'): continue
        말=lambda t:f'{기억[t][0]}번 {기억[t][1]} "{기억[t][2]}" 대사를 들음'
        K.append([g['번호'],' · '.join(M[k]['이름'] for k in g['사람']),b['때'],'\n'.join(말(t) for t in b['있음']) or '처음 말을 걸면','\n'.join(태그(t) for t in b['있음']),'\n'.join(태그(t) for t in b['없음']),태그(b['줌']) if b['줌'] else '',f"{b['선물'][1]} {b['선물'][2]}개" if b.get('선물') else '',b['선물'][0] if b.get('선물') else ''])
C=collections.Counter(g['마을'] for g in G for _ in g['사람']); Z=collections.Counter(g['마을'] for g in G); mi={m['이름']:m for m in 마을}
V=[[v,'마을' if v in mi else '마을 밖',C[v],Z[v],mi[v]['컨셉'] if v in mi else '',mi[v]['문화'] if v in mi else '',mi[v]['환경'] if v in mi else ''] for v in order]
ws=wb.active; ws.title='안내'; ws.column_dimensions['A'].width=20; ws.column_dimensions['B'].width=100
A=[('베어타이쿤 월드맵 NPC 표',None),('기준','2026-12-31, 세계 BearTycoon_W07_건축배치, 데이터팩 bt_npc. 대사는 확정본이고, 37-12에 새로 쓴 50명분은 검수 전입니다.'),('수',f'NPC {len(P)}명, 자리 {len(G)}곳, 대사 {len(R):,}줄(혼잣말 포함)'),('범위','월드맵팀이 새로 만든 NPC만 있습니다. RPG팀·생활팀이 이미 넣은 NPC는 이 표에 없고, 손대지 않았습니다.'),
('시트',None),('NPC','한 사람에 한 줄. 번호는 사람마다 다릅니다. 곁에 서 있는 두 사람도 번호가 다르고 말도 따로 합니다.'),('대사','대사 한 줄에 한 줄. 번호 + 언제 + 순서대로 이어 읽으면 게임에 나오는 순서입니다.'),('조건과 선물',f'조건 대사 {sum(b["때"] not in("처음","다시") for g in G for b in g["말"])}개와 선물 {sum(bool(b.get("선물")) for g in G for b in g["말"])}개. 플레이어에게 붙는 표식 이름까지 적었습니다.'),('마을','마을마다 사람 수, 컨셉, 문화, 날씨. 새 대사를 쓸 때 참고하세요.'),
('읽는 법',None),('좌표','발 높이 기준. 앉은 사람은 앉는 면의 높이입니다. 바라봄 각도는 0 남, 90 서, 180 북, -90 동입니다.'),('좌표의 기준','2026-12-31 작업본에서 정한 자리입니다. 2026-12-29 판에서 설 수 있는 자리인지는 맞춰 보지 않았습니다.'),('언제: 처음','그 플레이어가 처음 말을 걸 때'),('언제: 다시','그 뒤에 또 말을 걸 때마다'),('언제: 조건','"조건과 선물" 시트의 조건이 맞으면 "다시" 대신 한 번만 나옵니다.'),('언제: 혼잣말','26칸 안에 플레이어가 있으면 저절로 나옵니다. 번호가 다른 혼잣말은 하나씩 무작위로 나옵니다.'),('걸어 다님','정해진 길을 오갑니다. 좌표는 출발 자리입니다.'),('내부 이름','데이터팩 안에서 그 사람을 부르는 이름. 몸에는 bt_npc_b_내부이름 표식이 붙어 있습니다.'),
('게임에서 보기',None),('먼저 알아 둘 것','NPC의 몸과 아래 명령은 데이터팩 bt_npc에 들어 있습니다. 팀에 배포한 2026-12-29 판과 12-30 추가분에는 아직 없어서, 그 판에서는 명령이 되지 않습니다.'),('/function bt_npc:go/번호','그 번호 자리로 갑니다. 예: /function bt_npc:go/39'),('/function bt_npc:next','마을 순서로 다음 자리로 갑니다.'),('/function bt_npc:reset','내가 모두 처음 만난 것으로 되돌립니다(조건 대사와 선물도 다시 나옴).'),('/function bt_npc:remove, on','NPC를 모두 치우기, 다시 켜기'),
('아직 정하지 않은 것',None),('사이드 퀘스트','설계 중이라 이 표에 넣지 않았습니다. 정해지면 관련된 사람의 대사가 더해집니다.'),('종족 이름','임시라서 표에서 뺐습니다.')]
for a,b in A:
    ws.append([a,b]); r=ws.max_row
    for c in ws[r]: c.font=Font(name=F,size=10,bold=c.column==1); c.alignment=Alignment(vertical='center',wrap_text=c.column==2)
    if b is None:
        for c in ws[r]: c.fill=PatternFill('solid',fgColor='E3EDE6')
        ws.cell(r,1).font=Font(name=F,size=11,bold=True); ws.row_dimensions[r].height=22
ws['A1'].font=Font(name=F,size=16,bold=True); ws.row_dimensions[1].height=32; ws.column_dimensions['A'].width=30; ws.sheet_view.showGridLines=False; ws.page_setup.orientation='landscape'; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0; ws.sheet_properties.pageSetUpPr.fitToPage=True
n=sheet('NPC',['번호','마을·지역','자리','이름','누구','X','Y','Z','바라봄(도)','방향','자세','말로 가리키는 곳','내부 이름'],P,(7,15,26,20,26,10,8,10,10,8,11,42,14),('자리','누구','말로 가리키는 곳'),('번호','바라봄(도)','방향','자세'))
for r in n.iter_rows(min_row=2,min_col=6,max_col=8):
    for c in r: c.number_format='0.0'
sheet('대사',['번호','마을·지역','자리','언제','순서','이름','대사','덧붙임'],R,(7,15,24,11,7,18,82,28),('자리','대사','덧붙임'),('번호','언제','순서'))
s=sheet('조건과 선물',['번호','이름','언제','조건','있어야 하는 표식','없어야 하는 표식','끝나면 붙는 표식','선물','아이템'],K,(7,20,28,48,24,22,22,26,26),('언제','조건','있어야 하는 표식','선물'),('번호',))
for r in range(2,s.max_row+1): s.row_dimensions[r].height=34
sheet('마을',['마을·지역','구분','NPC','자리','컨셉','문화','땅과 날씨'],V,(16,10,8,8,40,70,44),('컨셉','문화','땅과 날씨'),('구분','NPC','자리'))
wb.save(sys.argv[2]); print('사람',len(P),'자리',len(G),'대사',len(R),'조건·선물',len(K),'마을·지역',len(V))
