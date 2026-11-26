"""09-4c 검사 스크립트를 09-3d용으로 복사(설계도 = Editing/09-3d/schem, QA·그림 = 09-3d)"""
from pathlib import Path
E = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing')
s = (E/'09-4c/check_schem.py').read_text(encoding='utf-8')
s = s.replace("SCH = K2.SCH;", "SCH = WS/'Editing/09-3d/schem';").replace("QA/09-4c", "QA/09-3d").replace("Preview/09-4c", "Preview/09-3d")
s = s.replace("spec.loader.exec_module(K2)", "_a = sys.argv; sys.argv = ['x', 'plan']; spec.loader.exec_module(K2); sys.argv = _a")
(E/'09-3d/check_schem.py').write_text(s, encoding='utf-8')
t = (E/'09-4c/extra.py').read_text(encoding='utf-8')
t = t.replace("QA/09-4b/설계도검사.json", "QA/09-4c/설계도검사.json")
(E/'09-3d/extra.py').write_text(t, encoding='utf-8')
print('ok', 'SCH' in s)
