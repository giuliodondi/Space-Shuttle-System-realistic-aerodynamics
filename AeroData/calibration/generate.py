"""generate.py export.csv out.cs : builds FARSpaceShuttleAerodynamicModel.cs from the NASA tables and a KSP export.
Uses only the export's rest_* columns (what FAR adds around the Orbiter part) and its centre of mass."""
import subprocess,sys,os
here=os.path.dirname(os.path.abspath(__file__));ex,out=map(os.path.abspath,sys.argv[1:3])
def run(*a):subprocess.run([sys.executable,*a],cwd=here,check=True)
run('gen2.py','clean.json',ex,'model2.tmpl','step1.cs')                      # lift and drag, high-angle estimates, deltas
run('gen3.py','nasa/cm.txt','final.json',ex,'step1.cs','step2.cs')           # pitching moment
run('gen4.py','step2.cs',out)                                                # speed brake closed
os.remove(os.path.join(here,'step1.cs'));os.remove(os.path.join(here,'step2.cs'))
