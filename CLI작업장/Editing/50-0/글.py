"""170곳 자리 표와 푸는 법 → review/claude/50-0_맵전체곰돌이_자리표.md. python 글.py"""
import sys,os; sys.path.append(os.path.dirname(os.path.abspath(__file__))+'/../51-0'); from 곰이름 import 이름 as 새이름
import json,os; H=os.path.dirname(os.path.abspath(__file__)); import sys; sys.path.insert(0,H+'/../40-1'); from 팩 import 자리읽기; os.chdir(H); A={i:{**v,'지역':'산들바람언덕' if int(i)<25 else '꾸민 곳' if int(i)<57 else v['지역']} for i,v in 자리읽기().items()}; O=list(dict.fromkeys(v['지역'] for v in A.values())); A=dict(sorted(A.items(),key=lambda q:(O.index(q[1]['지역']),int(q[0])))); r=lambda v:round(v,1)
이름={'톡':'숨은 곰 찾기','풍덩':'뛰어들기','찌':'찌 낚기','다른하나':'숨 쉬는 하나 찾기','꽃':'반짝이 따라가기','무늬':'무늬 맞추기','짚단':'짚단 섞기','맞춤':'겹쳐 보기','등불':'등불 켜기','따라':'소리 따라 치기','졸졸':'쫓아가기','변장':'숨은 곰 찾기','살금':'살금살금','돌':'돌 얹기','도토리':'도토리 굴리기','고리':'고리 지나기'}
것={'leaf':'낙엽 더미','lily':'연잎','weed':'해초 뭉치','sandp':'모래 더미','snowp':'눈 더미','ashp':'재 더미'}; 북={'shroom':'버섯','pot':'솥','chime':'울림돌'}
pt=lambda p:' '.join(str(int(v//1)) for v in p[:3])
언={c[1].strip():c[5].strip() for c in(l.split('|') for l in open(H+'/../../../review/claude/40-1_언덕곰돌이.md',encoding='utf8') if l.startswith('| ')) if len(c)>6 and c[1].strip().isdigit()}   # 언덕 것은 40-1 보고의 푸는 법
def 법(s):
    t=s['퍼즐']
    if s.get('보는쪽'): return s['보는쪽'].rstrip('.')+(f" (끝: {pt(s['꽃'][-1])})" if t=='꽃' else '')
    return {'톡':lambda:'숨은 곰을 찾아 누릅니다','풍덩':lambda:f"{pt(s['발판'])}에 올라가 물 위 고리 한가운데로 뛰어듭니다",'찌':lambda:f"{pt(s['앉는곳'])}에 서서, 물 위 찌가 쑥 들어간 1초 사이에 누릅니다",'다른하나':lambda:f"{것.get(s.get('모형'),'버섯')} 다섯 가운데 숨을 쉬듯 부풀었다 줄어드는 하나를 누릅니다",'꽃':lambda:'반짝이에 닿으면 다음 것이 나타납니다. 다섯을 따라가면 끝: '+pt(s['꽃'][-1]),'무늬':lambda:'민무늬 조각을 눌러 옆 무늬와 똑같이 만듭니다','짚단':lambda:'곰을 누르면 짚단에 숨고 짚단이 섞입니다. 곰이 든 짚단을 누릅니다','맞춤':lambda:f"{pt(s['서는자리'])}에 서서 고리 반쪽 둘이 겹친 곳을 1초쯤 바라봅니다",'등불':lambda:f"등불 넷을 {s.get('시간',300)//20}초 안에 모두 누릅니다",'따라':lambda:f"{북.get(s.get('모형'),'버섯')} 넷이 내는 소리의 차례대로 누릅니다",'졸졸':lambda:'달아나는 곰을 세 번 따라가 '+pt(s['길'][-1])+'에서 누릅니다','변장':lambda:'곰이 숨은 자리를 찾아 누릅니다','살금':lambda:'웅크리고(Shift) 다가가 누릅니다','돌':lambda:f"{pt(s['돌'])}의 돌을 들고 {pt(s['가운데'])}의 돌탑 위에 얹습니다",'도토리':lambda:'도토리를 바라보는 쪽으로 굴려 깃발 곁 구멍에 넣습니다','고리':lambda:f"그루터기 {pt(s['그루터기'])}를 밟고 {s.get('시간',200)//20}초 안에 고리 셋을 지납니다"}[t]()
L=['# 50-0 맵 전체 곰돌이 자리표와 푸는 법(170곳)','','`/tp` 자리는 퍼즐 앞에 서는 곳입니다. 번호는 `output/50-0_맵전체곰돌이/지도.jpg`와 같습니다.','']; 앞=None
for i,s in A.items():
    if s['지역']!=앞: 앞=s['지역']; n=sum(v['지역']==앞 for v in A.values()); L+=['',f'## {앞} ({n}곳)','','| 번호 | 곰(곳) | 퍼즐 | 서는 자리 | 푸는 법 |','|---|---|---|---|---|']
    L.append(f"| {i} | {새이름[s['곰']]}{'(' + s['곳'] + ')' if int(i)<57 else ''} | {이름[s['퍼즐']]} | `/tp @s {pt([s['보기'][0],-(-s['보기'][1]//1),s['보기'][2]])}` | {언[str(i)] if int(i)<25 else 법(s)} |")
open(H+'/../../../review/claude/50-0_맵전체곰돌이_자리표.md','w',encoding='utf8',newline='\n').write('\n'.join(L)+'\n'); print(len(A))
