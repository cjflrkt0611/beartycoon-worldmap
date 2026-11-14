"""Recreate W02 in the extracted kit. The optional survey needs the nine original project worlds."""
import argparse, os, sys, subprocess
from pathlib import Path
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--redesign',action='store_true',help='Regenerate all W02 edit fields from the fixed W01 baseline.')
    p.add_argument('--engine',action='store_true',help='Run the installed Java Edition 26.2 loader.')
    p.add_argument('--survey',action='store_true',help='Reinspect original project folders and reference images.')
    args=p.parse_args();src=Path(__file__).resolve().parent;out=src.parent
    for n in ['Editing','QA','Preview','Minecraft']:(out/n).mkdir(exist_ok=True)
    scripts=(['survey'] if args.survey else [])+(['landscape','ecology','seabed'] if args.redesign else [])+['export','readback','quality','details','atlas','fixtures']+(['engine'] if args.engine else [])
    for s in scripts:
        print(s,flush=True)
        subprocess.run([sys.executable,'-B',str(src/(s+'.py'))],check=True,env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'})
