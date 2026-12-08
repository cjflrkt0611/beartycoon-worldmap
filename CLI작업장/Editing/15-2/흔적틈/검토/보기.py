"""json 요약 보기(읽기만): python -I -X utf8 보기.py <json> [글자수]"""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf8')); n = int(sys.argv[2]) if len(sys.argv) > 2 else 600
def show(d, pre=''):
    for k, v in d.items():
        s = json.dumps(v, ensure_ascii=False, default=str)
        if isinstance(v, dict) and len(s) > n: print(pre + str(k) + ':'); show(v, pre + '  ')
        else: print(pre + str(k), s[:n])
show(d) if isinstance(d, dict) else print(json.dumps(d, ensure_ascii=False)[:n])
