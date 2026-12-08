import json, collections
W=r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2'
for f in ['구역칠/plan_구역칠_10.json','흔적틈/plan_흔적틈_8.json','구역칠/바이옴_구역칠_10_틈8.json']:
    d=json.load(open(W+'/'+f,encoding='utf8'))
    print('==',f,type(d), list(d.keys()) if isinstance(d,dict) else len(d))
    c=d['칸'] if isinstance(d,dict) else d
    print(len(c), c[0], c[-1])
    ks=collections.Counter(tuple(sorted(x.keys())) for x in c); print(ks)
    for k in d if isinstance(d,dict) else []:
        if k!='칸': print(k, str(d[k])[:600])
    if '바닥' in str(ks):
        b=[x for x in c if '바닥' in x]; print('바닥칸',len(b), b[:5])
        print(collections.Counter((x['전'],x['후']) for x in b))
    print(collections.Counter(x.get('후') for x in c).most_common(25))
d=json.load(open(W+'/흔적틈/자리_8.json',encoding='utf8')); print(json.dumps(d,ensure_ascii=False)[:3000])
