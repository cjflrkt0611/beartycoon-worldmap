import json, sys
L = [l for l in open(sys.argv[1], encoding='utf-8-sig') if '"type":"result"' in l and '"duration_api_ms"' in l]
j = json.loads(L[-1])
print(j.get('num_turns'), j['duration_ms'] // 60000, 'min', len(j['permission_denials']), 'denials')
print(j.get('result'))
