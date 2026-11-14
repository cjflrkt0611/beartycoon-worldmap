from pathlib import Path
import subprocess,sys,json
S=Path(__file__).resolve().parent;P=S.parent
for name in ['revise_e5.py','clean_arch_tips.py']:subprocess.run([sys.executable,str(S/name)],check=True)
f=P/'QA/Feature_Validation.json';f.unlink(missing_ok=True);r=subprocess.run([sys.executable,str(S/'verify_e5.py')])
if r.returncode:
 assert f.exists(),'Arch/terrain check failed before navigation report'
 report=json.loads(f.read_text());assert report['invalid_cacti']and all(v['connected']for v in report['navigation']),'Unexpected geometry or navigation failure'
 subprocess.run([sys.executable,str(S/'fix_cactus_clearance_e5.py')],check=True)
 subprocess.run([sys.executable,str(S/'verify_e5.py')],check=True)
subprocess.run([sys.executable,str(S/'verify_fossils.py')],check=True)
subprocess.run([sys.executable,str(S/'write_world.py')],check=True)
