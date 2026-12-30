using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using ferram4;
using FerramAerospaceResearch;
using FerramAerospaceResearch.FARGUI.FAREditorGUI;
using HarmonyLib;
using UnityEngine;

namespace FARShuttleAerodynamicModel
{
    /// <summary>
    ///     Ctrl+Alt+E in the editor: runs FAR's own editor solver over every Mach and angle of attack of the shuttle's
    ///     tables and the points halfway between, and writes the coefficients to a CSV file. All of them are on the Orbiter module's area.
    ///     rest_*  : what FAR gives for everything but the Orbiter part (module muted, its body forces cancelled).
    ///               NASA table - rest = what the Orbiter part has to give (-rest are its delta tables).
    ///     nobody_*: whole craft, Orbiter module on, the Orbiter's body forces cancelled
    ///     nasa_cm : the data book's pitching moment, moved to the craft's centre of mass like all the others here
    ///     full_*  : whole craft as FAR flies it (the Orbiter's body forces only with an external tank on it)
    ///     A second file has the change of side force, yawing and rolling moment per degree of sideslip, see SideslipRow.
    /// </summary>
    [KSPAddon(KSPAddon.Startup.EditorAny, false)]
    public class ShuttleCoefficientExporter : MonoBehaviour
    {
        private const BindingFlags Members = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;

        private bool running;
        private Part orbiterPart;
        private Func<Part, Vector3, Vector3> previousModifier;

        private object sim;
        private MethodInfo solve;
        private Type inputType;
        private Type outputType;
        private List<FARWingAerodynamicModel> wings;

        private void Update()
        {
            if (running || !Input.GetKeyDown(KeyCode.E))
                return;
            bool ctrl = Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl);
            bool alt = Input.GetKey(KeyCode.LeftAlt) || Input.GetKey(KeyCode.RightAlt);
            if (ctrl && alt)
                StartCoroutine(Export());
        }

        private void OnDestroy()
        {
            Restore();
        }

        private IEnumerator Export()
        {
            string problem;
            FARSpaceShuttleAerodynamicModel module = null;
            try
            {
                problem = Prepare(out module);
            }
            catch (Exception ex)
            {
                Debug.LogException(ex);
                problem = "FAR's solver was not found, see KSP.log";
            }

            if (problem != null)
            {
                Say("Shuttle export: " + problem);
                yield break;
            }

            running = true;
            orbiterPart = module.part;
            previousModifier = FARAPI.GetPartAeroForceModifier(orbiterPart);

            double[] machs = WithMidpoints(FARSpaceShuttleAerodynamicModel.MachPoints);
            double[] angles = WithMidpoints(FARSpaceShuttleAerodynamicModel.AoAPoints);
            var lines = new List<string>
            {
                "mach,aoa,nasa_cl,nasa_cd,rest_cl,rest_cd,rest_cm,rest_wing_cl,rest_wing_cd,rest_body_cl,rest_body_cd," +
                "nobody_cl,nobody_cd,nobody_cm,full_cl,full_cd,full_cm,nasa_cm"
            };

            var sideslip = new List<string> { "mach,aoa,full_cy,full_cn,full_cl,rest_cy,rest_cn,rest_cl" };

            // the yield is outside the try blocks: C# does not allow it inside one that has a catch
            for (int m = 0; m < machs.Length; m++)
            {
                try
                {
                    foreach (double aoa in angles)
                        lines.Add(Row(module, machs[m], aoa));
                    // the table's own points only, to save time
                    if (m % 2 == 0)
                        foreach (double aoa in FARSpaceShuttleAerodynamicModel.AoAPoints)
                            sideslip.Add(SideslipRow(module, machs[m], aoa));
                }
                catch (Exception ex)
                {
                    Debug.LogException(ex);
                    problem = "failed, see KSP.log";
                }
                finally
                {
                    // nothing stays muted or cancelled between two frames
                    Restore();
                }

                if (problem != null)
                    break;
                Say($"Shuttle export: {m + 1}/{machs.Length}", 1);
                yield return null;
            }

            if (problem == null)
            {
                try
                {
                    problem = "written to " + Save(module, "shuttle_coefficients.csv", lines);
                    Save(module, "shuttle_sideslip.csv", sideslip);
                }
                catch (Exception ex)
                {
                    Debug.LogException(ex);
                    problem = "could not write the file, see KSP.log";
                }
            }

            running = false;
            Say("Shuttle export: " + problem);
        }

        /// <summary> The table's points and those halfway between them, where the interpolation is at its worst </summary>
        private static double[] WithMidpoints(double[] points)
        {
            var all = new double[points.Length * 2 - 1];
            for (int i = 0; i < all.Length; i++)
                all[i] = i % 2 == 0 ? points[i / 2] : (points[i / 2] + points[i / 2 + 1]) / 2;
            return all;
        }

        /// <summary> Finds FAR's editor solver, which is internal to it. Returns what is wrong, or null. </summary>
        private string Prepare(out FARSpaceShuttleAerodynamicModel module)
        {
            module = null;
            if (EditorLogic.RootPart == null || EditorGUI.Instance == null)
                return "no craft loaded";

            sim = Field(typeof(EditorGUI), "_instantSim").GetValue(EditorGUI.Instance);
            Type simType = sim.GetType();
            solve = AccessTools.Method(simType, "GetClCdCmSteady") ?? throw new MissingMethodException(simType.Name, "GetClCdCmSteady");
            ParameterInfo[] parameters = solve.GetParameters();
            inputType = parameters[0].ParameterType;
            outputType = parameters[1].ParameterType.GetElementType();

            if (!(bool)simType.GetProperty("Ready", Members).GetValue(sim, null))
                return "FAR has not analysed the craft yet, try again in a few seconds";

            wings = (List<FARWingAerodynamicModel>)Field(simType, "_wingAerodynamicModel").GetValue(sim);
            foreach (FARWingAerodynamicModel wing in wings)
            {
                if (!wing || !wing.part)
                    return "the craft has changed, try again in a few seconds";
                if (!(wing is FARSpaceShuttleAerodynamicModel orbiter))
                    continue;
                if (module != null)
                    return "there is more than one Orbiter";
                module = orbiter;
            }

            if (module == null)
                return "no Orbiter with FARSpaceShuttleAerodynamicModel on the craft";

            FARAeroUtil.UpdateCurrentActiveBody(FlightGlobals.GetHomeBody());
            FARAeroUtil.ResetEditorParts();
            return null;
        }

        private static FieldInfo Field(Type type, string name)
        {
            return type.GetField(name, Members) ?? throw new MissingFieldException(type.Name, name);
        }

        private string Row(FARSpaceShuttleAerodynamicModel module, double mach, double aoa)
        {
            FARSpaceShuttleAerodynamicModel.TryGetCoefficients(mach, aoa, out double cl, out double cd, true);

            Result rest = Solve(module, mach, aoa, true, true);
            Result noBody = Solve(module, mach, aoa, false, true);
            Result full = Solve(module, mach, aoa, false, false);

            return Join(mach, aoa, cl, cd,
                        rest.Cl, rest.Cd, rest.Cm, rest.WingCl, rest.WingCd, rest.BodyCl, rest.BodyCd,
                        noBody.Cl, noBody.Cd, noBody.Cm,
                        full.Cl, full.Cd, full.Cm,
                        NasaMoment(mach, aoa, cl, cd));
        }

        private const double Sideslip = 2;

        /// <summary>
        ///     Per degree of sideslip (positive: wind from the right), in the data book's body axes and about its moment
        ///     reference: side force to the right, yaw nose right, roll right wing down, on its span and area.
        /// </summary>
        private string SideslipRow(FARSpaceShuttleAerodynamicModel module, double mach, double aoa)
        {
            Vector3d full = SideslipDerivatives(module, mach, aoa, false);
            Vector3d rest = SideslipDerivatives(module, mach, aoa, true);
            return Join(mach, aoa, full.x, full.y, full.z, rest.x, rest.y, rest.z);
        }

        /// <summary> x: side force, y: yaw, z: roll </summary>
        private Vector3d SideslipDerivatives(FARSpaceShuttleAerodynamicModel module, double mach, double aoa, bool restOnly)
        {
            Result right = Solve(module, mach, aoa, restOnly, restOnly, Sideslip);
            Result left = Solve(module, mach, aoa, restOnly, restOnly, -Sideslip);
            double Slope(double r, double l) => (r - l) / (2 * Sideslip);
            const double radian = Math.PI / 180;
            double sin = Math.Sin(aoa * radian);
            double cos = Math.Cos(aoa * radian);

            // FAR gives them along and across the flow. With sideslip the flow has a part along the craft's right, which
            // brings drag into the side force and pitching moment into the roll.
            double side = Slope(right.Cy, left.Cy) - (right.Cd + left.Cd) / 2 * radian;
            double yawAcross = Slope(right.Cn, left.Cn);
            double rollAlong = Slope(right.Croll, left.Croll) -
                               (right.Cm + left.Cm) / 2 * ReferenceChord / FARSpaceShuttleAerodynamicModel.ReferenceSpan * radian;
            double yaw = yawAcross * cos + rollAlong * sin;
            double roll = rollAlong * cos - yawAcross * sin;

            // from the craft's centre of mass to the data book's reference
            Vector3d arm = CentreOfMass() - FARSpaceShuttleAerodynamicModel.MomentReference;
            yaw += arm.y * side / FARSpaceShuttleAerodynamicModel.ReferenceSpan;
            roll -= arm.z * side / FARSpaceShuttleAerodynamicModel.ReferenceSpan;
            return new Vector3d(side, yaw, roll);
        }

        /// <summary> NASA's pitching moment about the craft's centre of mass </summary>
        private double NasaMoment(double mach, double aoa, double cl, double cd)
        {
            FARSpaceShuttleAerodynamicModel.TryGetPitchingMoment(mach, aoa, out double cm, true);
            double angle = aoa * Math.PI / 180;
            double normal = cl * Math.Cos(angle) + cd * Math.Sin(angle);
            double axial = cd * Math.Cos(angle) - cl * Math.Sin(angle);
            Vector3d arm = FARSpaceShuttleAerodynamicModel.MomentReference - CentreOfMass();
            return cm + (normal * arm.y - axial * arm.z) / ReferenceChord;
        }

        /// <summary> In the Orbiter part's frame, worked out as FAR's editor solver does </summary>
        private Vector3d CentreOfMass()
        {
            Vector3d sum = Vector3d.zero;
            double mass = 0;
            foreach (Part p in EditorLogic.SortedShipList)
            {
                if (FARAeroUtil.IsNonphysical(p))
                    continue;
                double partMass = p.mass + (p.Resources.Count > 0 ? p.GetResourceMass() : 0);
                sum += partMass * (Vector3d)p.transform.TransformPoint(p.CoMOffset);
                mass += partMass;
            }

            return orbiterPart.transform.InverseTransformPoint(sum / mass);
        }

        private Result Solve(FARSpaceShuttleAerodynamicModel module, double mach, double aoa, bool mute, bool cancelBody, double beta = 0)
        {
            FARSpaceShuttleAerodynamicModel.Muted = mute;
            FARAPI.SetPartAeroForceModifier(orbiterPart, cancelBody ? (part, force) => Vector3.zero : previousModifier);

            object input = Activator.CreateInstance(inputType, true);
            Field(inputType, "alpha").SetValue(input, aoa);
            Field(inputType, "machNumber").SetValue(input, mach);
            Field(inputType, "beta").SetValue(input, beta);

            // The first run clears the previous point's stall, the second has every wing see its neighbours settled
            object output = null;
            for (int run = 0; run < 2; run++)
            {
                object[] arguments = { input, null, run == 0, run == 0 };
                solve.Invoke(sim, arguments);
                output = arguments[1];
            }

            // FAR divides by the area of all the wings together (and the moments by their mean chord or span): undo it
            double area = 0;
            double chord = 0;
            double span = 0;
            foreach (FARWingAerodynamicModel wing in wings)
            {
                if (!(wing is FARControllableSurface) && wing.GetShielded())
                    continue;
                area += wing.S;
                chord += wing.GetMAC() * wing.S;
                span += wing.Getb_2() * wing.S;
            }

            chord /= area;
            span /= area;
            double scale = area / module.S;
            double Get(string name) => (double)Field(outputType, name).GetValue(output);
            return new Result
            {
                Cl = Get("Cl") * scale,
                Cd = Get("Cd") * scale,
                Cm = Get("Cm") * scale * chord / ReferenceChord,
                Cy = Get("Cy") * scale,
                Cn = Get("Cn") * scale * span / FARSpaceShuttleAerodynamicModel.ReferenceSpan,
                Croll = Get("C_roll") * scale * span / FARSpaceShuttleAerodynamicModel.ReferenceSpan,
                WingCl = Get("WingCl") * scale,
                WingCd = Get("WingCd") * scale,
                BodyCl = Get("BodyCl") * scale,
                BodyCd = Get("BodyCd") * scale
            };
        }

        /// <summary> Moments are about the craft's centre of mass </summary>
        private const double ReferenceChord = FARSpaceShuttleAerodynamicModel.ReferenceChord;

        private void Restore()
        {
            FARSpaceShuttleAerodynamicModel.Muted = false;
            if (orbiterPart)
                FARAPI.SetPartAeroForceModifier(orbiterPart, previousModifier);
        }

        private string Save(FARSpaceShuttleAerodynamicModel module, string name, List<string> lines)
        {
            string folder = Path.Combine(KSPUtil.ApplicationRootPath, "GameData", "SPACE_SHUTTLE_SYSTEM", "FARShuttleAeroModel", "PluginData");
            Directory.CreateDirectory(folder);
            string file = Path.GetFullPath(Path.Combine(folder, name));

            var header = new List<string>
            {
                "# FAR " + typeof(FARAPI).Assembly.GetName().Version + ", " + EditorDriver.editorFacility +
                ", module area m2 " + module.S.ToString("F3", CultureInfo.InvariantCulture) +
                ", moment chord m " + ReferenceChord.ToString(CultureInfo.InvariantCulture) +
                ", span m " + FARSpaceShuttleAerodynamicModel.ReferenceSpan.ToString(CultureInfo.InvariantCulture)
            };
            Vector3d centre = CentreOfMass();
            header.Add(string.Format(CultureInfo.InvariantCulture,
                                     "# centre of mass, Orbiter frame m: {0:F4} {1:F4} {2:F4}; about fuselage station {3:F0}, waterline {4:F0} in",
                                     centre.x, centre.y, centre.z, (21.56 - centre.y) / 0.0254, (10.10 - centre.z) / 0.0254));
            foreach (Part part in EditorLogic.SortedShipList)
                header.Add("# part " + part.partInfo.name);
            header.AddRange(lines);
            File.WriteAllLines(file, header.ToArray());
            return file;
        }

        // always with a dot for the decimals, whatever the system's language
        private static string Join(params double[] values)
        {
            return string.Join(",", Array.ConvertAll(values, v => v.ToString("0.######", CultureInfo.InvariantCulture)));
        }

        private static void Say(string message, float seconds = 10)
        {
            Debug.Log("[FARShuttleAerodynamicModel] " + message);
            ScreenMessages.PostScreenMessage(message, seconds, ScreenMessageStyle.UPPER_CENTER);
        }

        private struct Result
        {
            public double Cl, Cd, Cm, Cy, Cn, Croll, WingCl, WingCd, BodyCl, BodyCd;
        }
    }
}
