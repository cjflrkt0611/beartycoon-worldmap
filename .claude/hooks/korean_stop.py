"""한국어 마무리 지킴이 (Stop). 10-0 팁 정리 2위(약 50회): 중간 진행 문장·대기 답이 영어로 나가 "한국말로 해."

턴의 마지막 답 글자가 대부분 영어면 한 번 막고 한국어로 다시 쓰게 한다(stop_hook_active 면 통과 = 무한 반복 없음).
코드·경로·명령은 백틱 안에 있으면 세지 않는다.
"""
import json, re, sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
if data.get('stop_hook_active'):
    sys.exit(0)
tp = data.get('transcript_path')
last = ''
try:
    with open(tp, encoding='utf-8') as f:
        for line in f:
            try:
                o = json.loads(line)
            except Exception:
                continue
            if o.get('type') != 'assistant':
                continue
            msg = o.get('message') or {}
            parts = [c.get('text', '') for c in (msg.get('content') or []) if isinstance(c, dict) and c.get('type') == 'text']
            if parts:
                last = '\n'.join(parts)
except Exception:
    sys.exit(0)
t = re.sub(r'```.*?```', ' ', last, flags=re.S)
t = re.sub(r'`[^`]*`', ' ', t)
t = re.sub(r'https?://\S+|[A-Za-z]:[\\/]\S+|\S+\.(py|md|json|txt|ps1|mca|schem)\b', ' ', t)
han = len(re.findall(r'[가-힣]', t))
lat = len(re.findall(r'[A-Za-z]', t))
if lat >= 40 and han < lat * 0.5:
    print(json.dumps({'decision': 'block',
                      'reason': '마지막 답이 영어로 쓰였습니다. 사용자에게 보이는 글(진행 한 줄·대기 답 포함)은 한국어로 다시 쓰세요.'},
                     ensure_ascii=False))
sys.exit(0)
