# gen5.py source.cs shuttle_sideslip.csv out.cs : NASA's yaw and roll from sideslip above Mach 5 (after gen4). The export must come from a build without them.
import csv,sys,re,json,numpy as np
sys.path.insert(0,'nasa');import sideslip as N
s=open(sys.argv[1],encoding='utf-8-sig').read().replace('\r\n','\n')
assert 'SideslipTorque' not in s,'already in'
def rep(p,q):
    global s
    assert s.count(p)==1,(s.count(p),p);s=s.replace(p,q)
R={(float(q['mach']),float(q['aoa'])):q for q in csv.DictReader(l for l in open(sys.argv[2]) if l[0]!='#')}
AA=sorted({a for _,a in R});MM=[m for m in sorted({m for m,_ in R}) if m>=5]
def nasa(T,m,a):
    v={k:np.interp(a,N.A,T[k][0])/2 for k in T};return np.interp(m,[5,8,10],[v[5],v[8],v[10]])
def diff(T,k):return [[nasa(T,m,a)-float(R[m,a]['full_'+k])*1e5 for a in AA] for m in MM]
dn,dl=diff(N.CN,'cn'),diff(N.CL,'cl')
json.dump(dict(M=MM,A=AA,dn=dn,dl=dl),open('sideslip.json','w'))
tab=lambda t:'\n'.join('            { '+', '.join('%.5f'%(v/1e5) for v in r)+' },   // Mach %g'%m for r,m in zip(t,MM))
if 'ReferenceSpan' not in s:
    rep('        internal const double ReferenceChord = 12.058;\n','''        internal const double ReferenceChord = 12.058;
        /// <summary> The data book's wing span in m, for yawing and rolling moments </summary>
        internal const double ReferenceSpan = 23.791;
''')
rep('        /// <summary> Set by the exporter only','''        /*
        What the Orbiter part adds per degree of sideslip (positive: wind from the right) so that the whole orbiter has
        the data book's yawing (nose right) and rolling (right wing down) moment, body axes, about MomentReference.
        Figures 4.2.1.2-18 to -27 and 4.2.1.3-18 to -27, minus the full_cn and full_cl ShuttleCoefficientExporter measures
        in shuttle_sideslip.csv without this: to be measured again if the parts, their configs or FAR's wing model change.
        */
        private const double SideslipFromMach = 5;
        private const double SideslipFullMach = 10;
        private const double MaxSideslip = 10;

        private static readonly double[] sideslipMachArr = { %s };

        private static readonly double[,] sideslipYawTable =
        {
%s
        };

        private static readonly double[,] sideslipRollTable =
        {
%s
        };

        [KSPField(isPersistant = true, guiActive = true, guiName = "NASA sideslip above Mach 5")]
        [UI_Toggle(scene = UI_Scene.Flight, enabledText = "On", disabledText = "Off")]
        public bool nasaSideslip = true;

        /// <summary>
        ///     Torque in kN m, in the part's own frame, for a velocity through the air in the same frame. Fades in with Mach,
        ///     is held beyond 10 deg of sideslip and fades out within 10 deg past the table's angles of attack.
        /// </summary>
        internal static Vector3d SideslipTorque(Vector3d velocity, double mach, double dynamicPressure, double area)
        {
            double weight = Math.Min((mach - SideslipFromMach) / (SideslipFullMach - SideslipFromMach), 1);
            double speed = velocity.magnitude;
            // written so that NaN is outside too
            if (!(weight > 0 && speed > 0.1))
                return Vector3d.zero;

            const double degree = 180 / Math.PI;
            double aoa = Math.Atan2(velocity.z, velocity.y) * degree;
            double beta = Math.Asin(Math.Min(Math.Max(velocity.x / speed, -1), 1)) * degree;
            beta = Math.Min(Math.Max(beta, -MaxSideslip), MaxSideslip);

            double held = Math.Min(Math.Max(aoa, shuttleAoAArr[0]), shuttleAoAArr[shuttleAoAArr.Length - 1]);
            weight *= Math.Max(1 - Math.Abs(aoa - held) / 10, 0);
            mach = Math.Min(mach, sideslipMachArr[sideslipMachArr.Length - 1]);
            if (!Locate(sideslipMachArr, mach, out int m, out double fm) || !Locate(shuttleAoAArr, held, out int a, out double fa))
                return Vector3d.zero;

            double scale = weight * beta * dynamicPressure * area * ReferenceSpan;
            double yaw = Interpolate(sideslipYawTable, m, fm, a, fa) * scale;
            double roll = Interpolate(sideslipRollTable, m, fm, a, fa) * scale;
            // Unity's axes are left-handed: about the nose a positive torque lowers the left wing, about the belly it
            // turns the nose left
            return new Vector3d(0, -roll, -yaw);
        }

        public override void FixedUpdate()
        {
            base.FixedUpdate();
            if (!nasaSideslip || !withoutTank || !HighLogic.LoadedSceneIsFlight || !FlightGlobals.ready || GetShielded())
                return;

            Rigidbody body = part.Rigidbody;
            if (!body || !vessel || vessel.packed || !(part.atmDensity > 0) || vessel.mach <= SideslipFromMach)
                return;

            // at the centre of mass, so that turning is not taken for sideslip
            Vector3d velocity = body.GetPointVelocity(vessel.CurrentCoM) + Krakensbane.GetFrameVelocity() -
                                FARAtmosphere.GetWind(FlightGlobals.currentMainBody, part, body.position);
            Vector3d torque = SideslipTorque(part.transform.InverseTransformDirection(velocity), vessel.mach,
                                             part.atmDensity * velocity.sqrMagnitude * 0.0005, S);
            if (torque.sqrMagnitude > 0)
                part.AddTorque(part.transform.TransformDirection(torque));
        }

        /// <summary> Set by the exporter only'''%(', '.join('%g'%m for m in MM),tab(dn),tab(dl)))
open(sys.argv[3],'w',encoding='utf-8-sig',newline='\r\n').write(s)
for m in MM:print('Mach %g add yaw/roll at 20 30 40:'%m,[(round(dn[MM.index(m)][AA.index(a)]),round(dl[MM.index(m)][AA.index(a)])) for a in(20,30,40)])
