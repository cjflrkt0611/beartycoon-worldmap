from pathlib import Path
def rep(f, a, b):
    t = Path(f).read_text(encoding='utf8'); assert t.count(a) == 1, (f, t.count(a), a[:50]); Path(f).write_text(t.replace(a, b), encoding='utf8')
f = '던전7호_설계.py'
rep(f, "for z in EZ:\n    for y in (81, 82): S(2961", "for x in range(2957, 2961):                                                      # 뚜껑문 사이 하늘이 트이게\n    for z in EZ:\n        for y in (82, 83, 84):\n            if curn(x, y, z) not in AIRS and (x, y, z) not in D: S(x, y, z, 'air', '입구 구멍 위')\nfor z in EZ:\n    for y in (81, 82): S(2961")
rep(f, "S(x, 65, 4428, 'stone_bricks', f'{n} 통 윗벽')", "S(x, 65, 4428, c + '_concrete', f'{n} 통 색'); S(x, 61, 4427, c + '_concrete', f'{n} 통 앞바닥 색')")
