"""Rebuild from delivered canonical full-volume editing arrays. Originals not required."""
from common import *
import subprocess
def run(name):
 print('RUN',name,flush=True);subprocess.run([sys.executable,str(D/'Source'/name)],cwd=D,check=True)
if __name__=='__main__':
 if '--redesign' in sys.argv:
  for name in ['design.py','refine_landscape.py','routes_objects.py','final_access.py','static_fixes.py','prepare_export.py']:run(name)
 for name in ['export_world.py','verify_world.py','layout_checks.py','road_connectivity.py','check_chunk_faces.py','render_actual.py']:run(name)
 if '--engine' in sys.argv:run('engine_check.py')
 print('Rebuilt canonical Minecraft world. Graphical playtest and long fluid simulation remain separate.')
