# all.py export.csv sideslip.csv folder : the whole run, generate + gen5 + gen7, writing the two sources into folder
import subprocess,sys,os
ex,ss,o=map(os.path.abspath,sys.argv[1:4]);os.chdir(os.path.dirname(os.path.abspath(__file__)))
def run(*a):subprocess.run([sys.executable,*a],check=True)
run('generate.py',ex,'tmpA.cs');run('gen5.py','tmpA.cs',ss,'tmpB.cs')
run('gen7.py','tmpB.cs',os.path.join(o,'FARSpaceShuttleAerodynamicModel.cs'),os.path.join(o,'ShuttleElevonAerodynamicModel.cs'))
os.remove('tmpA.cs');os.remove('tmpB.cs')
