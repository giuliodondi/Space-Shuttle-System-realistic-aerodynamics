# Space Shuttle System with realistic aerodynamics

My personal fork of SpaceODY's Space-Shuttle-System-Expanded with my own modifications. Intended for Realism Overhaul. Tested in 1.12.5

## No longer requires the custom fork of Ferram

## All new releases should be considered craft- and save-breaking!

## Updated December 2026

|<img src="https://github.com/giuliodondi/Space-Shuttle-System-realistic-aerodynamics/blob/master/GameData/SPACE_SHUTTLE_SYSTEM/Screenshots/shuttle-system-plume.gif" width="400" /><br>Reworked Waterfall effects|<img src="https://github.com/giuliodondi/Space-Shuttle-System-realistic-aerodynamics/blob/master/GameData/SPACE_SHUTTLE_SYSTEM/Screenshots/shuttle-system-screen2.png" width="500" /><br>Texture overhaul and new liveries|
|:-:|:-:|

|<img src="https://github.com/giuliodondi/Space-Shuttle-System-realistic-aerodynamics/blob/master/GameData/SPACE_SHUTTLE_SYSTEM/Screenshots/shuttle-system-screen6.png" width="500" /><br>Reentry heating glow|<img src="https://github.com/giuliodondi/Space-Shuttle-System-realistic-aerodynamics/blob/master/GameData/SPACE_SHUTTLE_SYSTEM/Screenshots/shuttle-system-screen5.png" width="500" /><br>Custom aerodynamic model - working rudder airbrake|
|:-:|:-:|

|<img src="https://github.com/giuliodondi/Space-Shuttle-System-realistic-aerodynamics/blob/master/GameData/SPACE_SHUTTLE_SYSTEM/Screenshots/shuttle-system-screen7.png" width="500" /><br>Mirrored SRB decouplers|<img src="https://github.com/giuliodondi/Space-Shuttle-System-realistic-aerodynamics/blob/master/GameData/SPACE_SHUTTLE_SYSTEM/Screenshots/shuttle-system-srb-sep.gif" width="500" /><br>Fixed SRB separation motors|
|:-:|:-:|

|<img src="https://github.com/giuliodondi/Space-Shuttle-System-realistic-aerodynamics/blob/master/GameData/SPACE_SHUTTLE_SYSTEM/Screenshots/shuttle-system-screen3.png" width="500" /><br>Payload bay lighting|<img src="https://github.com/giuliodondi/Space-Shuttle-System-realistic-aerodynamics/blob/master/GameData/SPACE_SHUTTLE_SYSTEM/Screenshots/shuttle-system-screen8.png" width="500" /><br>Tailcone option|
|:-:|:-:|



<b>Special thanks to FlandreScarlet1 for the Module Occlusion Heat and modelling work on the cockpit and rudder</b>

## DEPENDENCIES (install the latest compatible version):
- ASET Consolidated Avionics Pack (for the cockpit props)
- B9 Parts Switch
- KSPWheel
- Community Resource Pack
- Realism Overhaul and all the dependencies
- Textures Unlimited
- TAC Life Support or Kerbalism, both are supported (Kerbalism is WIP)
- Waterfall
- [Ferram Aerospace Research 0.17.0.0](https://github.com/KSPModStewards/Ferram-Aerospace-Research), the normal version: my own fork of it is no longer needed
- Harmony 2, for the custom aerodynamic model

## RECOMMENDED
- Firefly, I contributed with a custom enveope made specially for this Shuttle

## INSTALLATION

- Install all the requirements
- **Delete any exsting Space Shuttle RO config in the folder GameData/RealismOverhaul/RO_SuggestedMods/SpaceShuttleSystem**
- **Check if you already have a GameData/SPACE_SHUTTLE_SYSTEM folder, if so delete it**
- Copy the contents of **GameData** in your KSP GameData, overwriting if asked
- You can ignore the **FARShuttleAerodynamicModel** and **AeroData** folders, they hold the source code and data of the custom aerodynamic module
- Every time in the future that you update RO, the Shuttle configs will be overwritten. You must restore them manually of the mod will be broken

## Assembling the Shuttle stack

### If you just updated the mod you will need to re-assemble from scratch the Shuttle in the SPH/VAB and save it anew
This is because some part modules like control surfaces get stored as part of the craft file and, as such, do not inherit the part modifications.

- If you use a joystick, I strongly advise to go to the KSP Control settings and wire wheel stering to the same axis you use for yaw control, else you might have a hard time tracking the runway on landing
- The root part is the pre-assembled Orbiter, of which you have a variant with cockpit gauges and one without
- The mod comes with its own version of the RS-25 and AJ10-190 engines, if you use RO engines these will have been overwritten
- The Orbiter and OMS pods have toggleable RCS covers. They do not impede the actual RCS if you leave them on, but they can't be removed in flight
- The Shuttle control surfaces come pre-configured to be compatible with my reentry script, if you use other scripts you might want to re-configure them yourself.
- The External Tank has placement nodes to snap the SRB decouplers in the right place
- Likewise, the decouplers have snap nodes for the SRBs themselves
- Take care to place the left/right SRB aft separation motors on the correct side
- The SRB forward cones should be facing the Orbiter side and be rotated just a little bit towards the Orbiter for correct separation
- Do not place launch clamps on the side oppsite the Orbiter, the stack will translate in that direction at liftoff and you may have a collision
- The External Tank now has the higher fuel flow priority by default. In a craft saved before December 2026, replace the tank or set its priority yourself, or you may lose the propellants for the fuel cells

## Known Issues
- Cockpit internal pending rework
- Wings no longer have colliders - required by the aero model to work correctly

# History of changes

## Realistic aerodynamics

The Orbiter flies on the lift, drag and pitching moment of NASA's [Aerodynamic Design Data Book](https://archive.org/details/nasa_techdoc_19810067693) (1980), from Mach 0.25 to 30. The mod corrects for what FAR adds for the tail, elevons, flap and pods, so the **whole assembled orbiter** matches the book, not just one part.

<img src="AeroData/plots/max_lift_to_drag.png" width="600" />

*Scan of figure 4.1.2.3-1 of the data book, with the mod's values on top. The model is linear between NASA's table points, which is why Mach 0.7 falls a little below the curve.*

<img src="AeroData/plots/entry_flight.png" width="800" />

*Lift and drag measured in KSP on entries flown in December 2026, against NASA's tables: mostly within 5 %. Three flights joined, 77 km down to Mach 1. Below Mach 1 the elevons and flap that trim the orbiter add lift that these tables do not include.*

| Also from the data book | |
|---|---|
| Split rudder and speed brake | Forces follow the real angles of the panels |
| Yaw and roll from sideslip | Above Mach 10, fading to FAR's own at Mach 5 |
| Landing gear | Drag, lift and pitching moment as the legs extend |
| Elevons, ailerons and body flap | Lift, drag, pitch, side force, yaw and roll by Mach, angle of attack and deflection. With the External Tank attached they keep FAR's own forces |

### Elevons, ailerons and body flap

<img src="AeroData/plots/control_surfaces.png" width="900" />

*What the mod uses, each dot a value of the data book. Moments are about station X1076.7.*

- At 45° angle of attack, elevons fully down pitch the nose down three to four times harder than FAR's own forces did, which were too weak for steep aborts.
- At landing speed, elevons beyond about 20° up give no more pitch, and little roll.

### Angles of attack above 50°

<img src="AeroData/plots/high_angle.png" width="900" />

*Whole orbiter with neutral controls and the speed brake closed. Pitching moment about station X1076.7.*

The tables now reach 90°, for steep abort entries. They used to stop at 50°, where the forces jumped to FAR's own wing model. The data book has nothing above 50°, so **this part is an estimate**:

- From Mach 5 up, normal force and centre of pressure follow NASA/CR-2001-211267, which has values up to 60° at Mach 10.
- Below Mach 5, normal force grows towards the typical drag of a flat plate at 90°.
- Elevon and flap forces keep their value at the last angle the book has.

**Good to know**

- The Shuttle is slightly pitch-unstable when subsonic, as in section 4.1.1.3 of the book. Landing takes pitch trim and continuous, careful inputs.
- Opening the speed brake pitches the nose up, as on the real Shuttle. Trim it with elevons and body flap.
- Fly entry with nearly empty OMS tanks, or the centre of mass is too far aft.
- Rudder yaw below Mach 2.4 was only about half of NASA's in flight tests.
- Outside NASA's angles of attack (-10 to 25° at low speed, up to 50° at high speed) the forces are estimates, up to 90°.
- The main gear bogeys are two separate parts, to get the deploy animations right. The nose gear belongs to the Orbiter part.
- If the root part is a cargo bay, KSP may calculate drag for what is inside it.

Tables, scripts and technical notes are in [AeroData](AeroData/HANDOVER.md).

## Other changes, December 2026

**Cockpit**
- Seats are now separate props, so they can be moved without editing the model
- Seat 4 moved under the port overhead window; from the old place it only saw the ceiling
- Female kerbals see out of the windows from the same height as male ones, and the front seats sit slightly lower, closer to the HUD
- The three window views that did nothing on a double click now work

**Orbiter**
- Correct masses: the empty orbiter was about 10 t too light. Centre of mass moved to station X1090
- Real cabin volume for Kerbalism, 71.5 m³ instead of 1490
- Docking system fixed: docks with RO's APAS-89/95 ports, also with the ring extended
- OMS gimbal range doubled to 12°, so that a burn on one engine can point through the centre of mass
- Vernier RCS plumes are visible, and the nose verniers of the orbiter without gauges work

**Stack**
- TweakScale is kept off all parts: it shrank the SRB decouplers when they were attached to the External Tank
- The External Tank drains before the orbiter's own tanks, so the fuel cells keep their propellants

## Earlier changes

**Textures and part modifications:**
- complete part rework with model fixed all around
- heat shield glow emissive effect
- SRB separation motors fixed
- custom ET textures
- New SRB texture variants for booster and nosecone, added lighter Filament-Wound booster variant 
- Cabin texture reworked, ejection seat panels for Enterprise and old Columbia, custom tile patterns around the side hatch, unique tiles on the forward RCS block
- Cargo bay and engine mount texture reworked
- Fictional Enterprise orbital version and Moonraker
- Tail texture reworked for Challenger and Columbia SILTS pod
- New elevon variant with original Columbia tile pattern
- New normal maps for all part variants
- OMS pod variant without black tiles
- New "empty cockpit" variant with only the IVA shell and no gauges, lighter on the FPS as I like to land IVA but have no use for the gauges

**Waterfall**
- new effects for the SRBs, made a custom smoke-only Smokescreen config for the smoke column
- rework of the Waterfall OMS and SSME configs with minor tweaks

**RO configs**
- higher SRB decoupler force so that they will separate cleanly without the aft separation motors (broken)
- lower wheel braking force
- thermal configs taken from the updated configs in the main RO release, bit higher tolerance on the nose cabin
- Custom aerodynamics module
- Control surfaces come pre-configured for my Shuttle Entry script

---
