# Shuttle Orbiter aerodynamics: status and handover

Status on 31 December 2026.

## Where things stand

- The mod no longer needs the custom Ferram (FAR) fork. Its own DLL overrides stock FAR 0.17.0.0 through Harmony.
- In the KSP editor, the assembled orbiter matches NASA's lift, drag and pitching moment at all 475 table points, with neutral surfaces and the speed brake closed.
- **One entry flown, on 29 December 2026,** down to 79 km and Mach 26. It showed three things the editor cannot show: a stock lifting module on the Orbiter part (removed the same day, not yet flown without it), more drag than the tables in thin air, and no real sideslip behaviour (see Known limits). Nothing below Mach 26 had been flown then.
- **Second entry, 30 December 2026,** down to Mach 2.4, without the lifting module: lift and drag within about 3 % of the tables from 77 km to Mach 4, 6 % near Mach 3. More drag than the tables remains above 77 km.
- **Third entry, 30 December 2026,** down to Mach 2.5, with NASA's sideslip moments and rudder and brake forces: yaw from sideslip above Mach 10 -0.0014 to -0.0018 per degree (table -0.0015), roll up to about 25 % weaker than the table. Rudder yaw close to the table at Mach 3 to 3.6, about a third weaker at Mach 2.6, brake closed (less certain). Brake drag 1.04 times NASA's between Mach 2.5 and 5, once the drag of the elevons and flap trimming it is taken out; trimmed, opening the brake adds about twice its own drag. Drag above 80 km is still too high.
- **Ten flights below Mach 2.5, 30 and 31 December 2026,** by ShuttleDps (`docs/aero-findings.md` there): five losses of control, all from FAR's stall of the elevons. Speed brake pitching moment as in the data book, body flap about a quarter weaker, rudder yaw about half of the table.
- **31 December 2026:** elevons and body flap no longer stall, and the landing gear has NASA's drag, lift and pitching moment. Tables regenerated from `export6.csv`; `export7.csv` matches NASA to 0.00001 at all 475 points. In both installs.
- **Flown three times the same day,** Mach 3 to the ground (ShuttleDps records `entry-20261231-140935`, `-142048`, `-144244`), no loss of control. In the last one alpha plus elevon was above FAR's old stall for 5.6 s near Mach 0.78, up to 17.4°, with the full lift; before the change control was lost there at 15.7°. Gear drag 0.019 in two landings (NASA 0.020), against four landings before the change and one with the gear up. Not tried: sums above 17.4°, or above the old limit near Mach 0.94.
- **1 January 2027, installed in both installs, not flown yet:** elevons, body flap and ailerons with NASA's forces (`ShuttleElevonAerodynamicModel.cs`), and the Orbiter's tables extended from 50 to 90° (`calibration/high.py`), from `export8.csv`. ShuttleDps flew the surface tables in its simulator: no gain had to change.
- Merged to `master` on 31 December 2026 as four commits; the branch `stock-far-nasa-aero` keeps the single steps.
- **Development install, from 27 December 2026:** `D:\Steam\steamapps\common\Kerbal Space Program - 1.12.5 - principia`. Test there; the DPS mod is built against it too.
- **Deploy every change to both installs**, that one and `D:\Steam\steamapps\common\Kerbal Space Program - 1.12.5`. On 27 December 2026 the mod files in both were the committed ones.

## Next steps

1. **Rudder, left for later:** its yaw in flight is about half of NASA's table, 0.44 to 0.54 in eight Mach bands from 0.3 to 2.4, so probably one fixed cause.
   - Known: KSP's `ModuleControlSurface` multiplies the yaw input by the cosine of the hinge's lean (34.83°), so the panels turn 0.82 of what ShuttleDps asks for. Another 0.6 is not explained.
   - First test: hold a rudder step in flight and compare ShuttleDps's `rudder` with "Rudder, trailing edge left" in the part menu of the tail. That one is in the horizontal plane, a further 0.82 with the brake closed and about 0.9 at 65 %. About half: the panels turn too little. 0.7 to 0.8: look at the forces, or at the fit.
   - ShuttleDps is tuned to the present rudder: a correction raises its yaw gain.
2. **Elevons beyond what was flown:** alpha plus elevon above 17.4°, and above FAR's old limit (about 23°) near Mach 0.94.
3. **The new elevon, flap and aileron forces**, and the tables above 50°, in a real flight; and **ground effect**: see Known limits.
4. **Archive the FAR fork.** The README names stock FAR 0.17 and Harmony now.
5. **Add a licence** to the repo. FAR's maintainers said the lack of one stops them using the parts in their tests.

## Decisions made

| Topic | Decision |
|---|---|
| FAR fork | Retired, not rebased |
| Rudder and speed brake | The two stock modules only turn the panels, with `deflectionLiftCoeff = 0`. The forces come from `FARShuttleRudderAerodynamicModel` on the same part |
| Sideslip | NASA's yaw and roll above Mach 10, the game's own below Mach 5, linear between. Side force stays the game's |
| Speed brake | Baseline is closed. NASA's basic tables are at 25°, and that made the glide too steep |
| Stall of elevons and body flap | None, also with the tank on (`ShuttleControlSurfaceStall.cs`). FAR's limit, 14 to 15° between surface and air at Mach 0.8, is not in NASA's tables |
| High-altitude L/D loss | Left out on purpose: the orbiter should over-perform rather than under-perform |
| Body forces with the external tank on | FAR's normal ones are kept, and the pitching moment fix is off |

## How the model works

FAR adds its own forces for the tail, elevons, body flap, OMS pods and engines. NASA's tables describe the whole vehicle, so the Orbiter part supplies the difference:

    Orbiter part = NASA table + change to closed brake - what FAR adds for the other parts

- **Lift and drag** replace FAR's wing coefficients, with no FAR stall or interference factors on top.
- **Neutral elevons and flap** are at 10% of the angle of attack, by `pitchaxisDueToAoA = 10`: +4° at 40°. The export had them there, so FAR's `ControlDeflection` minus that part is NASA's deflection. Keep the setting at 10, also in flight.
- **Pitching moment** is set by choosing where the force acts, about a fixed point on the part. It therefore stays right as the centre of mass moves.
- **FAR's body forces** on the Orbiter part are cancelled when no `ShuttleExtTank` or `ET` is on the vessel. This also removes the fuselage's side force, because FAR cannot separate it from lift.
- **Sideslip:** in flight without the tank, the Orbiter part adds a yaw and roll torque, NASA's minus what the game gives by itself (`shuttle_sideslip.csv` of the exporter). Moments are held beyond 10° of sideslip. FAR's editor graphs do not show it.
- **Rudder and speed brake:** the module reads the true panel angles; their mean is the rudder, their difference the brake opening. NASA's angles are in the horizontal plane: 87.2° between the panels, the end of the tables, is 98.6° about the hinge. The forces are put on the Orbiter part, about the moment reference. Everything is the change from brake closed, rudder neutral.
- **Landing gear:** `FARShuttleGearAerodynamicModel` on the Orbiter part, with the forces about the moment reference. It reads the legs' position from KSPWheel by name. Figures 4.1.1.1-94, 4.1.1.2-93 and 4.1.1.3-109; at 10° +0.020 axial force and -0.0046 pitching moment, fully down. The editor and the exports do not show it.
- **Generators:** `calibration/gen5.py` (sideslip, on a source without it) and `gen6.py` with `rudder.tmpl` (rudder and brake). NASA's values are in `calibration/nasa`.
- **Elevons and flap:** without the tank, FAR works them out as if neutral (`NeutralSurfacePatch`), so the delta tables stay valid, and NASA's change from neutral goes into the Orbiter part's lift, drag and pitching moment. FAR's predictions and editor see it. Aileron side force, yaw and roll are added in flight only. With the tank on, FAR's own forces as before. Values are held past the book's last angle of attack. Run `python gen7.py <orbiter.cs> <out.cs> <elevon.cs>` (with `elevon.tmpl`) after `gen5.py`; test with `test/el.ps1`.
- **Above 50°:** estimates, see the comment in `model2.tmpl` and `high.py`. Near 82° FAR folds the angle of the elevons, which stand 8° further: the kink is in the delta tables and in flight alike. The sideslip table holds its value at 80° above it. FAR cannot tell angles past 90° from those below.
- **Their tables:** `calibration/nasa/elevon*.csv`, `flap*.csv`, `aileron*.csv`, read from the scanned pages and checked against the archive's OCR. Flap axial force at Mach 0.8 and 0° is the book's drag value (-20, 140, 750): its axial force there contradicts it.
- **Exporter:** Ctrl+Alt+E in the editor writes `PluginData\shuttle_coefficients.csv` next to the DLL. `full_*` is the craft as flown, `nasa_*` is the target, and `rest_*` is what FAR adds around the Orbiter part.

### Reference values

| Item | Value |
|---|---|
| Reference area | 249.9 m² (2690 sq ft), as `MAC 10.505` × `b_2 23.79` |
| Moment chord | 12.058 m (39.56 ft) |
| Moment reference | Station X1076.7, waterline 375 in; part frame y = −5.79, z = +0.575 m |
| Station to part frame | y = 21.56 m − station; z = 10.10 m − waterline (y to the nose, z to the belly) |

The station mapping comes from the cargo bay bulkheads, elevon and body flap hinges and OMS engines, which agree within about 0.2 m. The main engine nodes are about 1.3 m off it and were not used.

## Results

L/D of the whole orbiter:

| Condition | Now | Reference |
|---|---|---|
| Mach 10 and 20, 30° | 1.45 | 1.42 (NASA trimmed prediction, Mach 8–12) |
| Mach 10 and 20, 35° | 1.26 | 1.23 (same) |
| Mach 10 and 20, 40° | 1.08 | 1.05 (same) |
| Mach 0.25, 10° (best) | 4.58 | about 4.65 predicted for STS-2 at Mach 0.42, brake nearly closed |

Average error between table points, where NASA has data: 0.002 in CL, 0.001 in CD, 0.0015 in Cm. The largest are 0.037, 0.025 and 0.032, outside normal flight angles.

### Centre of mass

The real aft limit is about X1109. Calculated for Discovery with a crew of five, from an export of 28 December 2026 that measured X1105 for the empty orbiter, before its centre of mass was moved to X1090. A later export confirmed the move: X1089 measured and X1089 calculated, empty with the Ku antenna, no crew and the old cabin air described below.

| Loading | Station |
|---|---|
| Full OMS tanks | about X1130: expect a pitch-up |
| Nearly empty OMS and RCS, with entry reserves | about X1095 |
| Same, with a 2 t docking adapter at the front of the bay | about X1083 |
| Empty | about X1090 |

Crafts saved before that day keep 1.86 t of cabin air until the orbiter part is replaced, which moves the empty orbiter to about X1087.

The mass does not touch the tables: they are coefficients, and the pitching moment is taken about a fixed point of the part. Stock FAR uses the mass of a part only to limit forces that are too large for one physics step, and takes the strength of wings from their area. The exports stay valid, because each states its own centre of mass. What changes is the flight: about 7% faster at the same angle of attack, and entry about 1 km lower at the same speed.

Fly entry with nearly empty OMS tanks.

## Known limits

- **Rudder** yaw in flight is about half of the table below Mach 2.4 (0.44 to 0.54 in eight Mach bands of the three flights of 31 December after 14:00). KSP turns the panels by only 0.82 of the angle ShuttleDps asks for, because the hinge leans; the rest is not explained. Test: a held rudder step against the angle in the part menu of the tail. The full brake adds 0.056 to the axial force coefficient at Mach 0.25, as in the data book. ShuttleDps limits the rudder to 18°; the real one goes to 27.1°.
- **Elevons and body flap** have FAR's own forces with the External Tank attached. Aileron side force, yaw and roll are not in FAR's predictions.
- **Ground effect** is not in our model; the data book has tables (figures 4.1.1.2-94 on, 4.1.1.3-110 on).
- **Sideslip:** below Mach 5 it is the game's own, not NASA's: at Mach 4 yaw +0.0013 to +0.0015 and roll -0.0007 per degree. Side force is the game's everywhere, about half of NASA's at Mach 10 to 25 and 30 to 40° angle of attack. NASA's change of the yaw and roll values above 91 km is left out: the air pressure there is too low to matter.
- **Drag in thin air** is too high, by about 0.3 in CD at 91 km. Part of it is known: in flight FAR raises friction with falling density and multiplies the other parts' body drag by KSP's `pseudoReDragMult`, 1.8 at 91 km; its editor solver does neither. Above about 88 km a part has no explanation yet.
- **High angles at low Mach** have no NASA data: above 25° below Mach 2, 30° below Mach 3 and 45° below Mach 5. Those cells are estimates.
- **Mach 25 and 30** repeat Mach 20, where the source stops.
- **High altitude:** real L/D at 40° falls from 1.08 to about 1.04 at 75 km and 0.98 at 85 km. The data to add this is in the `viscous` and `altitude` sheets.
- **Subsonic pitch** is slightly unstable, as on the real orbiter, so keep SAS or an autopilot on.

## When to recalibrate

Redo it if FAR's version or settings change, or if the tail, elevon, flap, OMS or engine parts or their FAR settings change. That includes FAR's newer "Recommended" options, and `pitchaxisDueToAoA`, which moves the elevons and flap with angle of attack.

Fuel load does not matter. For the export, keep the gear up, the payload bay closed and no external tank.

1. Load `shuttle orbiter` in the SPH, wait for FAR's analysis, and press Ctrl+Alt+E.
2. In `AeroData/calibration`, run `python all.py <export.csv> <shuttle_sideslip.csv> <source folder>` (needs numpy): `generate.py`, `gen5.py` and `gen7.py` in order.
3. **Code edits belong in `model2.tmpl`, `gen3.py`, `gen4.py`, `gen5.py`, `gen7.py`, `high.py` or `elevon.tmpl`** (rudder and brake: `rudder.tmpl` and `gen6.py`), or the next run will lose them.
4. Build the project with `msbuild /p:Configuration=Release /p:KSPRoot="<KSP folder>"`, and copy the DLL in with KSP closed.
5. Export again and run `python check_export.py <new.csv> <previous.csv>`. Errors at table points should be about 0.00001.

`generate.py` was checked against the committed source: same code, with numbers within 0.00001.

## Files

Paths are from the root of the repo.

| Path | Contents |
|---|---|
| `FARShuttleAerodynamicModel/` | Source of the DLL. `.vs` and `obj` in it are leftovers; do not commit them |
| `AeroData/orbiter_coefs.ods` | Original lift, drag and L/D spreadsheet, unmodified |
| `AeroData/orbiter_coefs_clean.ods` | Cleaned version, checked against the scans. This is the lift and drag source |
| `AeroData/orbiter_moment_speedbrake.ods` | Pitching moment, speed brake at all settings, viscous and altitude tables |
| `AeroData/calibration/` | Table generator, NASA inputs, the eight exports and offline test scripts |

Not in the repo: `E:\Documents\space_shuttle_system\backup_ksp_install\Fuselage.cfg`, the KSP install's file from before this work.

## Sources

- **Aerodynamic Design Data Book, Volume 1M, Orbiter STS-1** (November 1980): archive.org, `nasa_techdoc_19810067693`. Basic pitching moment is in figures 4.1.1.3-1 to -5. Speed brake increments start at figures 4.1.1.1-67, 4.1.1.2-66 and 4.1.1.3-73.
- **NASA CP-2283:** STS-4 flight results used for comparison.
- **FAR:** `KSPModStewards/Ferram-Aerospace-Research`, tag `v0.17.0.0_Maxwell`.

One data point is a best guess from a faint scan: CD at −10°, Mach 0.85 (0.18054). About 7% of the speed brake values did not match the scan's text layer. They were read by eye from the page images and could still hold small digit errors.
