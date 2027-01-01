import csv,json,math,sys,numpy as np
# check_export.py new_export.csv previous_export.csv : compares an export with the tables of the last generate run
def L(f):return [{k:float(v) for k,v in q.items()} for q in csv.DictReader(l for l in open(f) if l[0]!='#')]
R=L(sys.argv[1]);O={(q['mach'],q['aoa']):q for q in L(sys.argv[2])};F=json.load(open('final.json'));B=json.load(open('brake.json'));C=json.load(open('cm_final.json'));M,A=F['M'],F['A']
h=[l for l in open(sys.argv[1]) if 'centre of mass' in l][0].split('m:')[1].split(';')[0].split();cy,cz=float(h[1]),float(h[2]);c=12.058
g=lambda k:np.array(F[k]) if len(F[k])==len(M) else np.array(F[k]).T
cl=g('cl')+np.array(B['bl']);cd=g('cd')+np.array(B['bd']);cm=np.array(C['cm'])+np.array(B['bm'])
def it(t,m,a):
    i=np.interp(m,M,range(len(M)));j=np.interp(a,A,range(len(A)));i0=min(int(i),len(M)-2);j0=min(int(j),len(A)-2);u,v=i-i0,j-j0
    return (t[i0,j0]*(1-u)+t[i0+1,j0]*u)*(1-v)+(t[i0,j0+1]*(1-u)+t[i0+1,j0+1]*u)*v
valid=lambda q:q['aoa']<=(25 if q['mach']<2 else 30 if q['mach']<3 else 45 if q['mach']<5 else 50)
E={'table':[],'mid with data':[],'mid estimated':[]}
for q in R:
    m,a=q['mach'],q['aoa'];l,d=it(cl,m,a),it(cd,m,a);r=math.radians(a);n,x=l*math.cos(r)+d*math.sin(r),d*math.cos(r)-l*math.sin(r)
    w=it(cm,m,a)+(n*(-5.79-cy)-x*(.575-cz))/c
    k='table' if m in M and a in A else 'mid with data' if valid(q) else 'mid estimated'
    E[k].append((abs(q['full_cl']-l),abs(q['full_cd']-d),abs(q['full_cm']-w),abs(q['nasa_cm']-w),m,a))
for k,e in E.items():
    e=np.array(e);print(k,len(e),'mean cl cd cm',e[:,:3].mean(0).round(5),'max',e[:,:3].max(0).round(5),'exporter nasa_cm col max diff %.6f'%e[:,3].max(),'worst cm at',e[e[:,2].argmax(),4:])
print('rows',len(R),'rest cl/cd change vs export3',[max(abs(q[k]-O[q['mach'],q['aoa']][k]) for q in R if (q['mach'],q['aoa']) in O) for k in('rest_cl','rest_cd')],'nan',any(v!=v for q in R for v in q.values()))
G={(q['mach'],q['aoa']):q for q in R}
for m in(.25,.6,.9,3,10,20):print(m,[(a,round(G[m,a]['full_cl']/G[m,a]['full_cd'],2),round(G[m,a]['full_cm'],3)) for a in(5,7.5,10,30,35,40)])
