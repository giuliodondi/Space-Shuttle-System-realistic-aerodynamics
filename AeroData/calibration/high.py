# The Orbiter's tables from 50 to 90 deg of angle of attack: estimates, see model2.tmpl. Nothing up to 50 deg changes.
import math
BASE=50;EXT=[55.,60.,65.,70.,75.,80.,85.,90.]
# NASA/CR-2001-211267, Mach 10: normal force 1.660 at 50 deg, 2.051 at 60; pitching moment -0.079 and -0.119
GROWTH=1.723;AFT=.0106
# normal force at 90 deg below Mach 5: a flat plate's drag by Mach, on the area that gives Mach 10's 2.6
PLATE=[(.25,1.9),(.6,1.9),(.9,2.1),(1.2,2.4),(2,2.6)]
def nx(l,d,a):t=math.radians(a);return l*math.cos(t)+d*math.sin(t),d*math.cos(t)-l*math.sin(t)
def lin(x,P):
    if x<=P[0][0]:return P[0][1]
    for (a,u),(b,v) in zip(P,P[1:]):
        if x<=b:return u+(v-u)*(x-a)/(b-a)
    return P[-1][1]
def forces(M,A,cl,cd):
    assert A[-1]==BASE;s=math.sin(math.radians(BASE));L,D=[],[]
    n5=nx(cl[M.index(5)][-1],cd[M.index(5)][-1],BASE)[0]*s**-GROWTH
    for m,l,d in zip(M,cl,cd):
        n,x=nx(l[-1],d[-1],BASE)
        p=GROWTH if m>=5 else math.log(lin(m,PLATE+[(5,n5)])/n)/math.log(1/s)
        l,d=list(l),list(d)
        for a in EXT:
            t=math.radians(a);q=n*(math.sin(t)/s)**p;l.append(q*math.cos(t)-x*math.sin(t));d.append(q*math.sin(t)+x*math.cos(t))
        L.append(l);D.append(d)
        if m in(.25,.9,1.5,3,5,10):print('M%-4g power %.2f CN 50..90'%(m,p),[round(nx(u,v,a)[0],2) for u,v,a in zip(l[-9:],d[-9:],[BASE]+EXT)])
    return A+EXT,L,D
def moment(M,A,T,cl,cd):
    k=A.index(BASE);out=[]
    for i in range(len(M)):
        c=-T[i][k]/nx(cl[i][k],cd[i][k],BASE)[0]
        out.append(list(T[i][:k+1])+[-(c+AFT*min((a-BASE)/10,1))*nx(cl[i][j],cd[i][j],a)[0] for j,a in enumerate(A) if a>BASE])
    return out
def held(R,M,A):
    """an export made before the tables went past 50 deg: what it has at 50 is held, for a first build to export with"""
    miss=[(m,a) for m in M for a in A if (m,a) not in R]
    if miss:print('PROVISIONAL: export has no',len(miss),'points above',BASE,'deg')
    R=dict(R)
    for m,a in miss:
        assert a>BASE,(m,a);R[m,a]=R[m,BASE]
    return R
