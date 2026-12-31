using System;
using System.Collections.Generic;
using System.Reflection;
using ferram4;
using FerramAerospaceResearch;
using UnityEngine;

namespace FARShuttleAerodynamicModel
{
    /// <summary>
    ///     Drag, lift and pitching moment of the landing gear from NASA's tables, on the Orbiter part. FAR gives none for it.
    ///     The gear belongs to KSPWheel, which this is not built against: its modules are found by name.
    /// </summary>
    public class FARShuttleGearAerodynamicModel : PartModule
    {
        /*
        "Aerodynamic design data book, Volume 1M: Orbiter vehicle STS-1", November 1980, NASA 19810067693. Change from gear
        up, by angle of attack, gear fully down: normal force figure 4.1.1.1-94, axial force 4.1.1.2-93, pitching moment
        4.1.1.3-109. No Mach number is given. In the tables every gear angle has the same part of these for all angles of
        attack and all three, within their rounding: extensionPart.
        */
        private static readonly double[] aoaArr = { -10, -5, 0, 5, 10, 15, 20, 25 };
        private static readonly double[] gearNormal = { 0.01232, 0.00884, 0.00589, 0.00375, 0.00221, 0.00076, -0.00046, 0.00012 };
        private static readonly double[] gearAxial = { 0.02988, 0.02687, 0.02300, 0.02075, 0.01992, 0.02050, 0.02039, 0.02017 };
        private static readonly double[] gearPitch = { -0.00459, -0.00425, -0.00403, -0.00419, -0.00460, -0.00477, -0.00354, -0.00132 };

        private const double FullyDown = 98;
        private static readonly double[] gearAngleArr = { 0, 1, 4, 10, 23, 53, 83, FullyDown };
        private static readonly double[] extensionPart = { 0, 0.0522, 0.1741, 0.2826, 0.4567, 0.6955, 0.8914, 1 };

        [KSPField(guiActive = true, guiName = "Landing gear drag", guiFormat = "P0")]
        public float gearDrag;

        private const BindingFlags Members = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;

        private readonly List<PartModule> legs = new List<PartModule>();
        private PropertyInfo legState;
        private FieldInfo legTime;
        private FARSpaceShuttleAerodynamicModel orbiter;
        private Vessel checkedVessel;
        private int checkedPartCount = -1;

        private void FixedUpdate()
        {
            if (!HighLogic.LoadedSceneIsFlight || !FlightGlobals.ready || !vessel || vessel.packed)
                return;

            if (vessel != checkedVessel || vessel.parts.Count != checkedPartCount)
            {
                checkedVessel = vessel;
                checkedPartCount = vessel.parts.Count;
                Find();
            }

            double extension = Extension();
            gearDrag = (float)extension;
            if (!(extension > 0) || !orbiter || !part.Rigidbody || part.ShieldedFromAirstream || !(part.atmDensity > 0))
                return;

            Rigidbody body = part.Rigidbody;
            Vector3d velocity = body.GetPointVelocity(vessel.CurrentCoM) + Krakensbane.GetFrameVelocity() -
                                FARAtmosphere.GetWind(FlightGlobals.currentMainBody, part, body.position);
            Transform frame = part.transform;
            if (!TryGetForces(frame.InverseTransformDirection(velocity), extension, out Vector3d force, out Vector3d torque))
                return;

            double scale = part.atmDensity * velocity.sqrMagnitude * 0.0005 * orbiter.S;
            force *= scale;
            torque *= scale;
            if (double.IsNaN(force.sqrMagnitude) || double.IsNaN(torque.sqrMagnitude))
                return;

            part.AddForceAtPosition(frame.TransformDirection(force), frame.TransformPoint(FARSpaceShuttleAerodynamicModel.MomentReference));
            part.AddTorque(frame.TransformDirection(torque));
        }

        private void Find()
        {
            orbiter = part.FindModuleImplementing<FARSpaceShuttleAerodynamicModel>();
            legs.Clear();
            foreach (Part p in vessel.parts)
            {
                // the nose gear is on the Orbiter part itself
                if (p != part && (p.partInfo == null || p.partInfo.name != "ShuttleMainGear"))
                    continue;
                foreach (PartModule module in p.Modules)
                    if (module.moduleName == "KSPWheelBase")
                        legs.Add(module);
            }

            legState = legs.Count > 0 ? legs[0].GetType().GetProperty("wheelState", Members) : null;
            legTime = legs.Count > 0 ? legs[0].GetType().GetField("deployAnimationTime", Members) : null;
            if (legs.Count > 0 && (legState == null || legTime == null))
                Debug.LogError("[FARShuttleAerodynamicModel] KSPWheel has changed: no landing gear drag");
        }

        /// <summary> Part of the fully extended gear's forces, 0 to 1: the mean of the legs </summary>
        private double Extension()
        {
            if (legs.Count == 0 || legState == null || legTime == null)
                return 0;
            double sum = 0;
            foreach (PartModule leg in legs)
            {
                if (!leg)
                    continue;
                switch (legState.GetValue(leg, null).ToString())
                {
                    case "RETRACTED":
                        break;
                    case "DEPLOYING":
                    case "RETRACTING":
                        sum += ExtensionPart((float)legTime.GetValue(leg));
                        break;
                    default: // down, or broken
                        sum += 1;
                        break;
                }
            }

            return sum / legs.Count;
        }

        /// <summary> Of a leg on its way, 0 (up) to 1 (down) </summary>
        internal static double ExtensionPart(double travel)
        {
            return Interpolate(gearAngleArr, extensionPart, travel * FullyDown);
        }

        /// <summary>
        ///     Per unit of dynamic pressure and area, in the Orbiter part's own frame, about its MomentReference, for a velocity
        ///     through the air in the same frame. False where there is nothing to add.
        /// </summary>
        internal static bool TryGetForces(Vector3d velocity, double extension, out Vector3d force, out Vector3d torque)
        {
            force = torque = Vector3d.zero;
            // written so that NaN is outside too
            if (!(velocity.sqrMagnitude > 0.01))
                return false;

            double aoa = Math.Atan2(velocity.z, velocity.y) * 180 / Math.PI;
            double held = Math.Min(Math.Max(aoa, aoaArr[0]), aoaArr[aoaArr.Length - 1]);
            // held for 30 deg past the tables, nothing 10 deg after that, as when flying backwards
            double weight = Math.Min(Math.Max((40 - Math.Abs(aoa - held)) / 10, 0), 1) * extension;
            if (!(weight > 0))
                return false;

            // x right, y to the nose, z to the belly. A positive torque about the right lowers the nose.
            force = new Vector3d(0, -Interpolate(aoaArr, gearAxial, held), -Interpolate(aoaArr, gearNormal, held)) * weight;
            torque = new Vector3d(-Interpolate(aoaArr, gearPitch, held) * FARSpaceShuttleAerodynamicModel.ReferenceChord * weight, 0, 0);
            return true;
        }

        private static double Interpolate(double[] points, double[] values, double at)
        {
            at = Math.Min(Math.Max(at, points[0]), points[points.Length - 1]);
            int i = 0;
            while (i < points.Length - 2 && points[i + 1] < at)
                i++;
            return values[i] + (values[i + 1] - values[i]) * (at - points[i]) / (points[i + 1] - points[i]);
        }
    }
}
