import json,sys,csv,math
cj,ex,tm,out=sys.argv[1:5]
d=json.load(open(cj));M,A=d['M'],d['A'];nm,na=len(M),len(A)
cl=[[d['cl'][j][i] for j in range(na)] for i in range(nm)];cd=[[d['cd'][j][i] for j in range(na)] for i in range(nm)]
T=[math.radians(a) for a in A];N=[[None]*na for _ in M];X=[[None]*na for _ in M];miss=[]
for i in range(nm):
    for j in range(na):
        l,c=cl[i][j],cd[i][j]
        if l is None or c is None:miss.append((i,j));continue
        N[i][j]=l*math.cos(T[j])+c*math.sin(T[j]);X[i][j]=c*math.cos(T[j])-l*math.sin(T[j])
def ref(m):   # Mach whose measured growth is used
    return M.index(5) if m>=3 else M.index(3)
def w(m): return 1 if m>=2 else .25 if m<=.6 else .25+.75*(m-.6)/1.4
for i in sorted({i for i,_ in miss},reverse=True):
    last=max(j for j in range(na) if N[i][j] is not None);r=ref(M[i])
    for j in range(last+1,na):
        N[i][j]=N[i][last]+w(M[i])*(N[r][j]-N[r][last]);X[i][j]=X[i][last]
        cl[i][j]=N[i][j]*math.cos(T[j])-X[i][j]*math.sin(T[j]);cd[i][j]=N[i][j]*math.sin(T[j])+X[i][j]*math.cos(T[j])
import high
A,cl,cd=high.forces(M,A,cl,cd);na=len(A)
R={(float(r['mach']),float(r['aoa'])):r for r in csv.DictReader(l for l in open(ex,encoding='utf-8-sig') if l[0]!='#')}
R=high.held(R,M,A)
dl=[[-float(R[m,a]['rest_cl']) for a in A] for m in M];dd=[[-float(R[m,a]['rest_cd']) for a in A] for m in M]
tot=sorted((cd[i][j]+dd[i][j],M[i],A[j]) for i in range(nm) for j in range(na));print('lowest Orbiter Cd',[tuple(round(v,3) for v in t) for t in tot[:4]])
for m in(.25,.9,1.5,2,2.5,3,4,5):
    i=M.index(m);print('M%-5g'%m,' '.join('%g:%.2f/%.2f'%(A[j],cl[i][j],cd[i][j]) for j in range(13,na)))
print('extended cells',len(miss))
tab=lambda t:'\n'.join('            { '+', '.join('%.5f'%v for v in r)+' },   // Mach %g'%m for r,m in zip(t,M))
arr=lambda x:', '.join('%g'%v for v in x)
s=open(tm,encoding='utf-8').read()
for k,v in(('@AOA@',arr(A)),('@MACH@',arr(M)),('@CL@',tab(cl)),('@CD@',tab(cd)),('@DCL@',tab(dl)),('@DCD@',tab(dd))):s=s.replace(k,v)
open(out,'w',encoding='utf-8-sig',newline='\r\n').write(s)
json.dump({'M':M,'A':A,'cl':cl,'cd':cd,'dl':dl,'dd':dd,'miss':[(M[i],A[j]) for i,j in miss]},open(cj.replace('clean','final'),'w'))
