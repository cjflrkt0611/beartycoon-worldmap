import os,hashlib,sys
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
W=B+r"\CLI작업장\월드\BearTycoon_W07_6000\dimensions\minecraft\overworld\region"
BK=B+r"\CLI작업장\백업\05-0B5"
O=B+r"\통합월드_W07\Minecraft\BearTycoon_W07_6000\dimensions\minecraft\overworld\region"
def load(p):
    d={}
    for l in open(p,encoding='utf-8-sig'):
        t=l.rstrip('\r\n').split('\t')
        if len(t)==3: d[t[0].replace('region/','')]=t[2]
    return d
H=load(B+r"\CLI작업장\QA\리전해시_작업장월드.txt"); HO=load(B+r"\CLI작업장\QA\리전해시_원본W07.txt")
h=lambda p: hashlib.sha256(open(p,'rb').read()).hexdigest()
lst=[x.strip() for x in open(B+r"\CLI작업장\산출물\05-0B5_변경리전.txt",encoding='utf-8-sig') if x.strip()]
diff=[f for f in sorted(os.listdir(W)) if f.endswith('.mca') and h(os.path.join(W,f))!=H.get(f)]
print('작업장 리전',len([f for f in os.listdir(W) if f.endswith('.mca')]),'목록과 다른 것',diff)
print('05-0B5 목록',len(lst),'diff-목록',set(diff)-set(lst),'목록-diff',set(lst)-set(diff))
bk=[f for f in os.listdir(BK) if f.endswith('.mca')]; print('백업=이전해시', sum(h(os.path.join(BK,f))==H[f] for f in bk),'/',len(bk), [f for f in bk if h(os.path.join(BK,f))!=H[f]])
od=[f for f in os.listdir(O) if f.endswith('.mca') and h(os.path.join(O,f))!=HO.get(f)]
print('원본W07',len([f for f in os.listdir(O) if f.endswith('.mca')]),'불일치',od)
