# gen7.py orbiter.cs out.cs elevon_out.cs : NASA's elevons and body flap, from nasa/elevon_*.csv, flap_*.csv, aileron_*.csv
import sys,csv,collections
def load(f):
    T=collections.defaultdict(dict)
    for q in csv.DictReader(open('nasa/%s.csv'%f)):T[float(q['mach'])].setdefault(float(q['alpha']),{})[float(q['deflection'])]=int(q['value'])
    return T
def grid(f,MM,AA):
    """the last Mach and angle of attack of the source held; 13 deg is in the source's low pages only"""
    T=load(f);D=sorted(next(iter(next(iter(T.values())).values())));out=[]
    for m in MM:
        t=T[min(m,max(T))];al=sorted(t);rows=[]
        for d in D:
            r=[]
            for a in AA:
                a=min(a,al[-1])
                lo=max(x for x in al if x<=a);hi=min(x for x in al if x>=a)
                r.append(t[lo][d] if lo==hi else round(t[lo][d]+(t[hi][d]-t[lo][d])*(a-lo)/(hi-lo)))
            rows.append(r)
        out.append(rows)
    return D,out
def tab(name,MM,T):
    return '        private static readonly int[,,] %s =\n        {\n%s\n        };\n'%(name,'\n'.join('            {   // Mach %g\n%s\n            },'%(m,'\n'.join('                { '+', '.join('%d'%v for v in r)+' },' for r in t)) for m,t in zip(MM,T)))
MM=sorted(load('elevon_cn'));AA=list(range(-10,51,5));AM=sorted(load('aileron_cy'));AL=sorted(AA+[13]);out=[]
for nm,f in(('elevonNormal','elevon_cn'),('elevonAxial','elevon_ca'),('elevonPitch','elevon_cm'),('flapNormal','flap_cn'),('flapAxial','flap_ca'),('flapPitch','flap_cm')):
    D,T=grid(f,MM,AA);out.append(tab(nm,MM,T))
    if nm[0]=='e':DE=D
    else:DF=D
for nm,f in(('aileronSide','aileron_cy'),('aileronYaw','aileron_cn'),('aileronRoll','aileron_cl')):
    AD,T=grid(f,AM,AL);out.append(tab(nm,AM,T))
j=lambda v:', '.join('%g'%x for x in v)
body=open('elevon.tmpl',encoding='utf-8').read()
for k,v in {'@MACH@':j(MM),'@AOA@':j(AA),'@DE@':j(DE),'@DF@':j(DF),'@AMACH@':j(AM),'@AAOA@':j(AL),'@ADE@':j(AD),'@TABLES@':'\n'.join(out)}.items():
    assert body.count(k)==1,k;body=body.replace(k,v)
open(sys.argv[3],'w',encoding='utf-8-sig',newline='\r\n').write(body)
s=open(sys.argv[1],encoding='utf-8-sig').read().replace('\r\n','\n')
def rep(p,q):
    global s
    assert s.count(p)==1,(s.count(p),p);s=s.replace(p,q)
if 'ShuttleControlSurfaces' not in s:
    rep('using FerramAerospaceResearch.FARAeroComponents;\n','using FerramAerospaceResearch.FARAeroComponents;\nusing FARShuttleAerodynamicModel;\n')
    rep(' || !(part.atmDensity > 0) || vessel.mach <= SideslipFromMach)',' || !(part.atmDensity > 0))')
    rep('''            Vector3d torque = SideslipTorque(part.transform.InverseTransformDirection(velocity), vessel.mach,
                                             part.atmDensity * velocity.sqrMagnitude * 0.0005, S);
            if (torque.sqrMagnitude > 0)
''','''            Vector3d local = part.transform.InverseTransformDirection(velocity);
            double pressure = part.atmDensity * velocity.sqrMagnitude * 0.0005;
            Vector3d torque = SideslipTorque(local, vessel.mach, pressure, S);

            ShuttleControlSurfaces surfaces = controlSurfaces;
            if (surfaces != null && velocity.sqrMagnitude > 0.01)
            {
                double aoa = Math.Atan2(local.z, local.y) * 180 / Math.PI;
                surfaces.GetDeflections(aoa, out double left, out double right, out double _);
                ShuttleControlSurfaces.GetAileron(vessel.mach, aoa, left, right, out double side, out double yaw, out double roll);
                double scale = pressure * S;
                if (Math.Abs(side * scale) > 0)
                    part.AddForceAtPosition(part.transform.TransformDirection(new Vector3d(side * scale, 0, 0)), part.transform.TransformPoint(MomentReference));
                // the signs as in SideslipTorque
                torque += new Vector3d(0, -roll, -yaw) * (scale * ReferenceSpan);
            }

            if (torque.sqrMagnitude > 0)
''')
    rep('''        private volatile bool withoutTank;
''','''        private volatile bool withoutTank;

        // Elevons and body flap whose forces come from NASA's tables; null with the tank on
        private volatile ShuttleControlSurfaces controlSurfaces;
''')
    rep('''            withoutTank = !hasTank;
''','''            withoutTank = !hasTank;
            SetControlSurfaces(hasTank ? null : new ShuttleControlSurfaces(parts, part.partTransform));
''')
    rep('''        // ReSharper disable InconsistentNaming
        [HarmonyPatch(typeof(FARWingAerodynamicModel), "CalculateCoefficients")]
''','''        private void SetControlSurfaces(ShuttleControlSurfaces surfaces)
        {
            NeutralSurfacePatch.Replace(controlSurfaces, surfaces);
            controlSurfaces = surfaces;
        }

        protected override void OnDestroy()
        {
            SetControlSurfaces(null);
            base.OnDestroy();
        }

        // ReSharper disable InconsistentNaming
        [HarmonyPatch(typeof(FARWingAerodynamicModel), "CalculateCoefficients")]
''')
    a=s.index("                if (!TryGetCoefficients(MachNumber, AoA * 180 / Math.PI, out double cl, out double cd))\n                    return;\n");b=s.index("        [HarmonyPatch(typeof(FARWingAerodynamicModel), \"CalculateAerodynamicCenter\")]")
    s=s[:a]+'''                double aoa = AoA * 180 / Math.PI;
                if (TryGetCoefficients(MachNumber, aoa, out double cl, out double cd))
                {
                    // Used as they are: the wind tunnel data has the stall and the wing-body interference in it already
                    scratch.Cl = cl;
                    scratch.Cd = cd;
                    scratch.AerodynamicCenter = scratch.CurWingCentroid;
                    if (orbiter.withoutTank && TryGetPitchingMoment(MachNumber, aoa, out double cm))
                    {
                        Frame frame = new Frame(scratch, LocalWingCentroid(__instance));
                        scratch.AerodynamicCenter = frame.Reference + MomentArm(frame.Force(cl, cd), frame.Right, cm);
                    }
                }

                ShuttleControlSurfaces surfaces = orbiter.controlSurfaces;
                if (surfaces == null)
                    return;
                surfaces.GetDeflections(aoa, out double left, out double right, out double flap);
                ShuttleControlSurfaces.GetIncrement(MachNumber, aoa, left, right, flap, out double normal, out double axial, out double pitch);
                if (normal != 0 || axial != 0 || pitch != 0)
                    AddAtReference(scratch, new Frame(scratch, LocalWingCentroid(__instance)), AoA, normal, axial, pitch);
            }

            /// <summary> Adds a force at MomentReference and a pitching moment to what the part has, moving the point it acts at </summary>
            private static void AddAtReference(WingScratch scratch, Frame frame, double angle, double normal, double axial, double pitch)
            {
                Vector3d torque = Vector3d.Cross(scratch.AerodynamicCenter - frame.Reference, frame.Force(scratch.Cl, scratch.Cd)) -
                                  frame.Right * (pitch * ReferenceChord);
                scratch.Cl += normal * Math.Cos(angle) - axial * Math.Sin(angle);
                scratch.Cd += normal * Math.Sin(angle) + axial * Math.Cos(angle);
                Vector3d force = frame.Force(scratch.Cl, scratch.Cd);
                // without a force there is nothing to carry the moment
                if (force.sqrMagnitude > 1e-8)
                    scratch.AerodynamicCenter = frame.Reference + Vector3d.Cross(force, torque) / force.sqrMagnitude;
            }

            /// <summary> The part's axes and moment reference in the world, from FAR's own vectors: its solver threads cannot ask Unity </summary>
            private struct Frame
            {
                public readonly Vector3d Right;
                public readonly Vector3d Reference;
                private readonly Vector3d lift;
                private readonly Vector3d velocity;

                public Frame(WingScratch scratch, Vector3d centroid)
                {
                    Vector3d flow = scratch.ParallelInPlane;
                    Vector3d across = scratch.perp;
                    Vector3d local = scratch.ParallelInPlaneLocal;
                    Right = flow * local.x - across * local.y;
                    Vector3d up = flow * local.y + across * local.x;
                    Vector3d forward = Vector3d.Cross(flow, across);
                    lift = scratch.liftDirection;
                    velocity = Vector3d.Cross(lift, across);
                    Vector3d arm = MomentReference - centroid;
                    Reference = scratch.CurWingCentroid + Right * arm.x + up * arm.y + forward * arm.z;
                }

                public Vector3d Force(double cl, double cd) => lift * cl - velocity * cd;
            }
        }

'''+s[b:]
open(sys.argv[2],'w',encoding='utf-8-sig',newline='\r\n').write(s)
