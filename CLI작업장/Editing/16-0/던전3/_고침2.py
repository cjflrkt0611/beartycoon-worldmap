p='던전3_설계.py'; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("    if e and nm(s) == 'target' : return","    if e and '_wall[' in s and '=none' in s: e = jarchk.check(s.replace('=none', '=low'))      # 담 '없음'은 그림 파일에 안 나옴\n    if e and nm(s) == 'target': return")
r("def lights(st=None):","def lights(st=None, th=1):")
r("        if v == 0: out.append(p)","        if v < th: out.append(p)")
r("for _ in range(6):\n    dk, _lo = lights()","for _ in range(6):                                      # 글과 길이 보이게 빛 5 이상까지 채움\n    dk, _lo = lights(None, 5)")
r("        if yy - y >= 2: S(x, yy, z, LANT, '빛 채움 등')\n        elif WHY.get(top, '').endswith('벽') or top not in D: S(*top, 'sea_lantern', '빛 채움 천장 바다 등불')",
  "        if WHY.get(top, '').endswith('벽') or top not in D: S(*top, 'sea_lantern', '빛 채움 천장 바다 등불')\n        elif yy - y >= 2: S(x, yy, z, LANT, '빛 채움 등')")
open(p,'w',encoding='utf8').write(s)
