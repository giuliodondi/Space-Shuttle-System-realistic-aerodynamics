# adds the pitching moment to the model source: gen3.py nasa/cm.txt final.json export2.csv in.cs out.cs
import sys,csv,math,json,re,numpy as np
cmf,fj,ex,src,out=sys.argv[1:6]
F=json.load(open(fj));M,A=F['M'],F['A'];c=12.058
rows=[l.split() for l in open(cmf)];cm=[float(x) for x in rows[0][1:]];ca=[float(r[0]) for r in rows[1:]]
import high
full=A;A=[a for a in A if a<=high.BASE]
assert ca==A and cm==M[:len(cm)],(ca,A,cm,M)
T=[[None if rows[j+1][min(i,len(cm)-1)+1]=='.' else int(rows[j+1][min(i,len(cm)-1)+1])/1e5 for j in range(len(A))] for i in range(len(M))]
i3,i4=M.index(3),M.index(4)
for i in(i3,i4):T[i][-1]=2*T[i][-2]-T[i][-3]
miss=0
for i in range(len(M)):
    last=max(j for j in range(len(A)) if T[i][j] is not None)
    for j in range(last+1,len(A)):
        t=(A[j]-A[last])/(A[-1]-A[last]);T[i][j]=T[i][last]+(T[i3][-1]-T[i][last])*t;miss+=1
A=full;T=high.moment(M,A,T,F['cl'],F['cd'])
# geometry in the part's frame: y to the nose, z to the belly
W=(-9.168,);b,tr,sw=23.79,.185,45
wy=1.9-b/3*(1+2*tr)/(1+tr)*math.tan(math.radians(sw));wz=0
P=(-5.79,.575)
R=[{k:float(v) for k,v in q.items()} for q in csv.DictReader(l for l in open(ex) if l[0]!='#')]
def nx(l,d,a):a=math.radians(a);return l*math.cos(a)+d*math.sin(a),d*math.cos(a)-l*math.sin(a)
Q=[];y=[]
for q in R:Q.append(nx(q['nobody_cl']-q['rest_cl'],q['nobody_cd']-q['rest_cd'],q['aoa']));y.append(q['nobody_cm']-q['rest_cm'])
s=np.linalg.lstsq(np.array(Q),np.array(y),rcond=None)[0]*c
C=(wy-s[0],wz+s[1])   # only right for exports 1 and 2, where the module acted at the wing centroid
for l in open(ex):      # later exports state the centre of mass
    if 'centre of mass' in l:C=tuple(float(v) for v in l.split('m:')[1].split(';')[0].split()[1:3]);print('centroid',(wy,wz),'CoM y,z',C,'station X%.0f'%((21.56-C[0])/.0254))
def toP(cmC,n,x):return cmC+(n*(C[0]-P[0])-x*(C[1]-P[1]))/c
D={(q['mach'],q['aoa']):-toP(q['rest_cm'],*nx(q['rest_cl'],q['rest_cd'],q['aoa'])) for q in R}
D=high.held(D,M,A)
dt=[[D[m,a] for a in A] for m in M]
# arm the module needs: |Cm| c / |force coefficient|
arm=[]
cl,cd,dl,dd=(np.array(F[k]) for k in('cl','cd','dl','dd'))
if cl.shape!=(len(M),len(A)):cl,cd,dl,dd=cl.T,cd.T,dl.T,dd.T
for i in range(len(M)):
    for j in range(len(A)):
        f=math.hypot(cl[i,j]+dl[i,j],cd[i,j]+dd[i,j]);arm.append((abs(T[i][j]+dt[i][j])*c/f,M[i],A[j],round(T[i][j]+dt[i][j],3),round(f,3)))
print('cells estimated',miss,'longest arms m',sorted(arm)[-6:])
for m in(.25,.9,2,5,10,20):i=M.index(m);print('M',m,'NASA',[round(T[i][A.index(a)],3) for a in(0,10,20,30,40,50)],'module',[round(T[i][A.index(a)]+dt[i][A.index(a)],3) for a in(0,10,20,30,40,50)])
tab=lambda t:'\n'.join('            { '+', '.join('%.5f'%v for v in r)+' },   // Mach %g'%m for r,m in zip(t,M))
s=open(src,encoding='utf-8-sig').read().replace('\r\n','\n')
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
rep('''        /// <summary> Set by the exporter only''','''        // Pitching moment, positive nose up, about FS 1076.7 in, WL 375 in, on the mean aerodynamic chord of 39.56 ft.
        // Figures 4.1.1.3-1 to -5, whole orbiter as above. Where the source stops (same angles as above) it is an
        // estimate: a straight line from the last value to Mach 3's at 50 deg. Above 50 deg the centre of pressure moves
        // aft by 1.1 % of the chord up to 60 deg, as in NASA/CR-2001-211267 at Mach 10, and stays there.
        private static readonly double[,] shuttleCmTable =
        {
'''+tab(T)+'''
        };

        // Minus what FAR gives for everything but the Orbiter part, about the same point
        private static readonly double[,] shuttleDeltaCmTable =
        {
'''+tab(dt)+'''
        };

        /// <summary> The data book's mean aerodynamic chord in m </summary>
        internal const double ReferenceChord = 12.058;

        /// <summary>
        ///     The data book's moment reference point in the part's own frame (y to the nose, z to the belly), in m.
        ///     Found from the cargo bay bulkheads, elevon and body flap hinges and OMS gimbals of the model:
        ///     y = 21.56 - fuselage station, z = 10.10 - waterline.
        /// </summary>
        internal static readonly Vector3d MomentReference = new Vector3d(0, -5.79, 0.575);

        /// <summary> Set by the exporter only''')
rep('''        private static bool Locate(''','''        /// <summary> Pitching moment about MomentReference, as TryGetCoefficients gives lift and drag </summary>
        public static bool TryGetPitchingMoment(double mach, double aoaDeg, out double cm, bool wholeOrbiter = false)
        {
            cm = 0;
            mach = Math.Min(Math.Max(mach, shuttleMachArr[0]), shuttleMachArr[shuttleMachArr.Length - 1]);
            if (!Locate(shuttleMachArr, mach, out int m, out double fm) || !Locate(shuttleAoAArr, aoaDeg, out int a, out double fa))
                return false;

            cm = Interpolate(shuttleCmTable, m, fm, a, fa);
            if (!wholeOrbiter)
                cm += Interpolate(shuttleDeltaCmTable, m, fm, a, fa);
            return true;
        }

        /// <summary>
        ///     Where a force has to act, from the moment reference point, to have the pitching moment cm about it.
        ///     Coefficients on the same area; right is the part's x axis. The shortest such arm, square to the force.
        /// </summary>
        internal static Vector3d MomentArm(Vector3d force, Vector3d right, double cm)
        {
            double square = force.sqrMagnitude;
            if (square < 1e-8)
                return Vector3d.zero;
            Vector3d torque = right * (-cm * ReferenceChord);
            return Vector3d.Cross(force, torque) / square;
        }

        private static bool Locate(''')
rep('''        private Vessel checkedVessel;
''','''        // With the tank on, FAR's body forces bring their own moment: the table's is for the orbiter alone.
        // Read by FAR's solver threads.
        private volatile bool withoutTank;

        private Vessel checkedVessel;
''')
rep('''            Func<Part, Vector3, Vector3> current =''','''            withoutTank = !hasTank;
            Func<Part, Vector3, Vector3> current =''')
rep('''            private static void Postfix(FARWingAerodynamicModel __instance, double MachNumber, double AoA)
            {
                if (!(__instance is FARSpaceShuttleAerodynamicModel))
                    return;
''','''            private static readonly AccessTools.FieldRef<FARWingAerodynamicModel, Vector3d> LocalWingCentroid =
                AccessTools.FieldRefAccess<FARWingAerodynamicModel, Vector3d>("localWingCentroid");

            private static void Postfix(FARWingAerodynamicModel __instance, double MachNumber, double AoA)
            {
                if (!(__instance is FARSpaceShuttleAerodynamicModel orbiter))
                    return;
''')
rep('''                scratch.AerodynamicCenter = scratch.CurWingCentroid;
            }
''','''                scratch.AerodynamicCenter = scratch.CurWingCentroid;
                if (orbiter.withoutTank && TryGetPitchingMoment(MachNumber, AoA * 180 / Math.PI, out double cm))
                    scratch.AerodynamicCenter += ForcePoint(scratch, LocalWingCentroid(__instance), cl, cd, cm);
            }

            /// <summary> From the wing centroid to where the force gives the table's pitching moment (world axes) </summary>
            private static Vector3d ForcePoint(WingScratch scratch, Vector3d centroid, double cl, double cd, double cm)
            {
                // The part's axes from FAR's own vectors, as the solver threads cannot ask Unity for them
                Vector3d flow = scratch.ParallelInPlane;
                Vector3d across = scratch.perp;
                Vector3d local = scratch.ParallelInPlaneLocal;
                Vector3d right = flow * local.x - across * local.y;
                Vector3d up = flow * local.y + across * local.x;
                Vector3d forward = Vector3d.Cross(flow, across);

                Vector3d velocity = Vector3d.Cross(scratch.liftDirection, across);
                Vector3d force = scratch.liftDirection * cl - velocity * cd;
                Vector3d reference = MomentReference - centroid;
                return right * reference.x + up * reference.y + forward * reference.z + MomentArm(force, right, cm);
            }
''')
open(out,'w',encoding='utf-8-sig',newline='\r\n').write(s)
json.dump({'cm':T,'dm':dt,'C':C},open('cm_final.json','w'))
