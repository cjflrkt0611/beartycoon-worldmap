s = open('M11.py', encoding='utf8').read()
s = s.replace("    n2 = fbm((H, W), 85, P['seed']+2, 3)\n    F *= 1-P['amp']*np.clip((n2-0.35)/0.45, 0, 1)", "    n2 = fbm((H, W), 120, P['seed']+2, 2); q = np.clip((n2-0.28)/0.6, 0, 1)\n    F *= 1-P['amp']*q*q*(3-2*q)")
s = s.replace("        print(json.dumps(o, ensure_ascii=False))", """        print(json.dumps(o, ensure_ascii=False))
        ch = D['Hn'] != D['G']
        for ax in (0, 1):
            m = ch if ax == 0 else ch.T; e = m[1:] != m[:-1]; pad = np.zeros((e.shape[0], e.shape[1]+2), np.int8); pad[:, 1:-1] = e; dd = np.diff(pad, axis=1)
            rs, cs = np.nonzero(dd == 1); L = np.nonzero(dd == -1)[1]-cs
            for i in np.argsort(-L)[:4]: print('  곧은', 'z' if ax == 0 else 'x', int(rs[i]+1+(z0 if ax == 0 else x0)), '시작', int(cs[i]+(x0 if ax == 0 else z0)), '길이', int(L[i]))""")
open('M11.py', 'w', encoding='utf8').write(s)
