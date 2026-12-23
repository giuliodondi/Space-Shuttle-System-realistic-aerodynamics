import json,math,sys,numpy as np
exec(open('nasa/sbchk.py').read().split("if __name__")[0])
F=json.load(open('final.json'));M,A=F['M'],F['A']
g=lambda k:np.array(F[k]) if len(F[k])==len(M) else np.array(F[k]).T
cl,cd,dl,dd=map(g,('cl','cd','dl','dd'));cmj=json.load(open('cm_final.json'));cm=np.array(cmj['cm']);dm=np.array(cmj['dm'])
def row(f):
    D={m:r[0] for m,p,r in load('nasa/'+f)};D[.4]=D[.25];ms=sorted(D);G={m:np.interp(A,np.arange(len(D[m]))*5-10,D[m])/1e5 for m in ms}  # held past the last angle
    return np.array([[np.interp(m,ms,[G[k][j] for k in ms]) for j in range(len(A))] for m in M])
n,x,c=row('sb_cn.txt'),row('sb_ca.txt'),row('sb_cm.txt');a=np.radians(A)
bl,bd=n*np.cos(a)-x*np.sin(a),n*np.sin(a)+x*np.cos(a)
# Cd increments from CN sin + CA cos stay as they are: at high angle closing gives a little lift and drag
tot=cd+dd+bd;print('lowest Orbiter-part Cd',sorted((round(tot[i,j],4),M[i],A[j]) for i in range(len(M)) for j in range(len(A)))[:4])
for m in(.25,.6,.9,1.5,3,5,10,20):
    i=M.index(m);q=cl[i]/cd[i];w=(cl[i]+bl[i])/(cd[i]+bd[i]);print('M%-5g L/D open25 -> closed'%m,' '.join('%g:%.2f>%.2f'%(A[j],q[j],w[j]) for j in range(len(A)) if A[j] in(5,7.5,10,12.5,15,30,35,40)),'dCm %+.4f@10'%c[i,A.index(10)])
json.dump({'bl':bl.tolist(),'bd':bd.tolist(),'bm':c.tolist()},open('brake.json','w'))
s=open(sys.argv[1],encoding='utf-8-sig').read().replace('\r\n','\n')
def rep(p,q):
    global s
    assert s.count(p)==1,(s.count(p),p);s=s.replace(p,q)
tab=lambda t:'\n'.join('            { '+', '.join('%.5f'%v for v in r)+' },   // Mach %g'%m for r,m in zip(t,M))
T=lambda name,t:'''        private static readonly double[,] %s =
        {
%s
        };

'''%(name,tab(t))
rep('        /// <summary> The data book\'s mean aerodynamic chord in m </summary>','''        // Speed brake from 25 deg, as in the tables above, to closed. Figures 4.1.1.1-67 to -89 (normal force),
        // 4.1.1.2-66 to -90 (axial force), 4.1.1.3-73 to -96 (pitching moment), first row of each: the change in lift
        // and drag is worked out from the forces. The last value is held where the source stops.
        // What the brake does when open is up to the rudder panels' own modules.
'''+T('shuttleClosedBrakeClTable',bl)+T('shuttleClosedBrakeCdTable',bd)+T('shuttleClosedBrakeCmTable',c)+'''        /// <summary> The data book's mean aerodynamic chord in m </summary>''')
rep('''            cl = Interpolate(shuttleClTable, m, fm, a, fa);
            cd = Interpolate(shuttleCdTable, m, fm, a, fa);
''','''            cl = Interpolate(shuttleClTable, m, fm, a, fa) + Interpolate(shuttleClosedBrakeClTable, m, fm, a, fa);
            cd = Interpolate(shuttleCdTable, m, fm, a, fa) + Interpolate(shuttleClosedBrakeCdTable, m, fm, a, fa);
''')
rep('''            cm = Interpolate(shuttleCmTable, m, fm, a, fa);
''','''            cm = Interpolate(shuttleCmTable, m, fm, a, fa) + Interpolate(shuttleClosedBrakeCmTable, m, fm, a, fa);
''')
rep('''(or NASA's, for the whole orbiter), linear''','''(or NASA's, for the whole orbiter) with the speed brake closed, linear''')
open(sys.argv[2],'w',encoding='utf-8-sig',newline='\r\n').write(s)
