"""대사 검수용 워드 파일(Claude Docs에 통째로 넣을 것): 대사 한 줄에 한 행, 옆에 빈 '고칠 말' 칸. python 검수문서.py <나갈 파일.docx>"""
import sys,json,zipfile; from xml.sax.saxutils import escape; from 마을표 import 마을
G=json.load(open('../../../output/37-1_시범NPC/시범NPC.json',encoding='utf8')); W='xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
def run(t,b=0): return f'<w:r>{"<w:rPr><w:b/></w:rPr>" if b else ""}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'
def p(*r,style=None): return '<w:p>'+(f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else '')+''.join(run(*(x if isinstance(x,tuple) else (x,))) for x in r)+'</w:p>'
WD=(1700,4900,2760)
def table(R):
    o='<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblBorders>'+''.join(f'<w:{s} w:val="single" w:sz="4" w:color="BBBBBB"/>' for s in ('top','left','bottom','right','insideH','insideV'))+'</w:tblBorders></w:tblPr><w:tblGrid>'+''.join(f'<w:gridCol w:w="{w}"/>' for w in WD)+'</w:tblGrid>'
    for i,r in enumerate(R): o+='<w:tr>'+('<w:trPr><w:tblHeader/></w:trPr>' if i==0 else '')+''.join(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{p((c,i==0)) if c else "<w:p/>"}</w:tc>' for w,c in zip(WD,r))+'</w:tr>'
    return o+'</w:tbl>'
nm=[m['이름'] for m in 마을]; info={m['이름']:m for m in 마을}; out=sorted({g['마을'] for g in G}-set(nm),key=lambda v:min(g['번호'] for g in G if g['마을']==v))
n=sum(len(g['사람']) for g in G); lines=0
def spots(v):
    global lines; o=''
    for g in (g for g in G if g['마을']==v):
        two=len(g['사람'])>1; f=lambda a,t:(a+': ' if two else '')+t; R=[('언제','대사','고칠 말')]
        for b in g['말']:
            for i,(a,t) in enumerate(b['줄']): R.append((b['때'] if i==0 else '',f(a,t),''))
            if b.get('선물'): R.append(('선물',f"{b['선물'][1]} {b['선물'][2]}개",''))
        for i,q in enumerate(g['혼잣말']):
            for j,(a,t) in enumerate(q): R.append((('혼잣말' if len(q)==1 else '둘이 주고받는 혼잣말') if j==0 and (i==0 or len(q)>1) else '',f(a,t),''))
        lines+=len(R)-1; o+=p(f"{g['번호']}. {g['자리']}",style='Heading3')+p(*[x for i,h in enumerate(g['사람']) for x in ((', ' if i else ''),(h['이름'],1),f" — {h['누구']}")][1:])+table(R)+'<w:p/>'
    return o
B=p('베어타이쿤 NPC 대사 검수',style='Heading1')+p(f'NPC {n}명, 자리 {len(G)}곳의 대사 초안입니다. 고칠 줄만 오른쪽 "고칠 말" 칸에 적어 주세요. 빈칸은 그대로 쓴다는 뜻입니다.')
B+=p('검수하는 법',style='Heading2')+''.join(p(a,b) for a,b in ((('바꾸기: ',1),'새 대사를 그대로 적거나 "더 짧게"처럼 방향만 적습니다.'),(('빼기: ',1),'"삭제"라고 적습니다.'),(('사람 전체: ',1),'이름이나 성격을 바꾸려면 그 사람의 첫 줄 칸에 적습니다.'),(('게임에서 보기: ',1),'제목 앞 번호로 갑니다. 35번이면 /function bt_npc:go/35 입니다.'),(('언제: ',1),'"처음"은 처음 말을 걸 때, "다시"는 그 뒤에 또 걸 때, "혼잣말"은 가까이 가면 저절로 나오는 말입니다.')))
for v in nm: m=info[v]; B+=p(v,style='Heading2')+p(('컨셉: ',1),f"{m['컨셉']}. 임시 인원 {m['인원']}명.")+p(('문화: ',1),m['문화'])+p(('숨긴 비유: ',1),m['비유'])+spots(v)
B+=p('마을 밖 지역',style='Heading2')
for v in out: B+=spots(v).replace('<w:pStyle w:val="Heading3"/></w:pPr><w:r><w:t xml:space="preserve">',f'<w:pStyle w:val="Heading3"/></w:pPr><w:r><w:t xml:space="preserve">{escape(v)} · ')
S=f'<w:styles {W}>'+''.join(f'<w:style w:type="paragraph" w:styleId="Heading{i}"><w:name w:val="heading {i}"/><w:pPr><w:outlineLvl w:val="{i-1}"/></w:pPr><w:rPr><w:b/><w:sz w:val="{s}"/></w:rPr></w:style>' for i,s in ((1,36),(2,28),(3,24)))+'</w:styles>'
H='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'; T='application/vnd.openxmlformats-officedocument.wordprocessingml.'; R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'; PR='http://schemas.openxmlformats.org/package/2006/relationships'
with zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml',H+f'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="{T}document.main+xml"/><Override PartName="/word/styles.xml" ContentType="{T}styles+xml"/></Types>')
    z.writestr('_rels/.rels',H+f'<Relationships xmlns="{PR}"><Relationship Id="r1" Type="{R}/officeDocument" Target="word/document.xml"/></Relationships>')
    z.writestr('word/_rels/document.xml.rels',H+f'<Relationships xmlns="{PR}"><Relationship Id="r1" Type="{R}/styles" Target="styles.xml"/></Relationships>')
    z.writestr('word/styles.xml',H+S); z.writestr('word/document.xml',H+f'<w:document {W}><w:body>{B}<w:sectPr/></w:body></w:document>')
import xml.dom.minidom; xml.dom.minidom.parseString(f'<a {W}>{B}</a>'); print('사람',n,'자리',len(G),'줄(선물 포함)',lines)
