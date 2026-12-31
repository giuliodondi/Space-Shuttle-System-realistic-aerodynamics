# gen6.py out.cs : the rudder and speed brake module, from nasa/rudder.py and nasa/sb_*.txt
import sys,os
sys.path.insert(0,'nasa');import rudder as R
src=open('nasa/sbchk.py').read().split("if __name__")[0];exec(src)
MM=sorted(R.T);AA=list(range(-10,51,5))
def rud(T,sign):   # alpha -10 and -5 as 0, the last angle held
    return [[[sign*(r[min(max((a-0)//5,0),len(r)-1)]) for a in AA] for r in T[m]] for m in MM]
def brake(f):      # change from closed, not from 25 deg; the last angle held
    D={m:r for m,p,r in load('nasa/'+f)};out=[]
    for m in MM:
        r=D[m][:2]+[[0]*len(D[m][0])]+D[m][2:]
        out.append([[ (row[min(j,len(row)-1)]-r[0][min(j,len(row)-1)]) for j in range(len(AA))] for row in r])
    return out
def tab(name,T):
    return '        private static readonly double[,,] %s =\n        {\n%s\n        };\n'%(name,'\n'.join('            {   // Mach %g\n%s\n            },'%(m,'\n'.join('                { '+', '.join('%d'%v for v in r)+' },' for r in t)) for m,t in zip(MM,T)))
body=open('rudder.tmpl',encoding='utf-8').read()
for k,v in {'@MACH@':', '.join('%g'%m for m in MM),'@AOA@':', '.join(map(str,AA)),'@RSB@':', '.join('%g'%v for v in R.SB),'@BSB@':', '.join('%g'%v for v in DS),
 '@TABLES@':'\n'.join([tab('rudderSide',rud(R.CY,1)),tab('rudderYaw',rud(R.T,-1)),tab('rudderRoll',rud(R.CL,1)),tab('brakeNormal',brake('sb_cn.txt')),tab('brakeAxial',brake('sb_ca.txt')),tab('brakePitch',brake('sb_cm.txt'))])}.items():
    assert body.count(k)==1,k;body=body.replace(k,v)
open(sys.argv[1],'w',encoding='utf-8-sig',newline='\r\n').write(body)
