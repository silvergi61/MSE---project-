import sys,subprocess,os
from pathlib import Path
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    for script in ['verify_base.py','ablations.py','audit_slides.py','diagnose_r2.py','plot_slide4.py']:
        subprocess.run([sys.executable,script],check=True)
