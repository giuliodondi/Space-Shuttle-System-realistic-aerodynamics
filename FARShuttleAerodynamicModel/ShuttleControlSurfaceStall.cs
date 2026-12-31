using System;
using System.Collections.Generic;
using ferram4;
using HarmonyLib;

namespace FARShuttleAerodynamicModel
{
    /// <summary>
    ///     Elevons and body flap of the orbiter do not stall. FAR stalls every surface at a lift coefficient of 1.6, which is
    ///     14 to 15 deg between the elevon and the air at Mach 0.8, and leaves a quarter of its lift. NASA's elevon tables
    ///     (figures 4.1.1.1-10, 4.1.1.3-10 and the ones after them) have no such break up to 20 deg of elevon at 25 deg of
    ///     angle of attack. The lift still levels off with the angle by itself, as sin * cos.
    ///     The Orbiter part's delta tables have to come from an export with this in place.
    /// </summary>
    [HarmonyPatch(typeof(FARWingAerodynamicModel), "DetermineStall")]
    internal static class ControlSurfaceStallPatch
    {
        // as KSP names the parts, with dots; the last three are those of the mod's older versions
        private static readonly HashSet<string> Parts = new HashSet<string>
        {
            "ShuttleElevonL", "ShuttleElevonR", "ShuttleBodyFlap",
            "EVELON.L.SHUTTLE", "EVELON.R.SHUTTLE", "BODY.FLAP.SPACE.SHUTTLE"
        };

        // FAR's working values, one set per solver thread (internal in FAR)
        private static readonly Func<FARWingAerodynamicModel, WingScratch> GetScratch =
            (Func<FARWingAerodynamicModel, WingScratch>)Delegate.CreateDelegate(
                typeof(Func<FARWingAerodynamicModel, WingScratch>),
                AccessTools.PropertyGetter(typeof(FARWingAerodynamicModel), "_scratch"));

        // ReSharper disable once InconsistentNaming
        private static bool Prefix(FARWingAerodynamicModel __instance)
        {
            // also called from FAR's solver threads: no Unity comparisons here
            if (!(__instance is FARControllableSurface))
                return true;
            string name = __instance.part?.partInfo?.name;
            if (name == null || !Parts.Contains(name))
                return true;

            GetScratch(__instance).stall = 0;
            return false;
        }
    }
}
