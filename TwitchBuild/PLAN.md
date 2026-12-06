# Twitch: split build plan (5.77x, unmodified tread)

Draft, 2026-12-05. This replaces the 2.6x / 0.45-scale-tread version. The geometry was checked numerically (section 5), but **nothing at this scale has been printed**. Treat every fit, strength and rolling statement below as a prediction until a test print confirms it (section 6).

**What changed, and why.** The first treads were the "Tread Fidget Toy" shrunk to 0.45x, and they came apart when printed. The cause was not measured. The likely suspect is thin hinge pins after shrinking, but that is a guess. This version builds the robot at **5.77x**, the scale at which the old tread is as long as the toy's loop (75.56 mm). The tread is then the **toy at 1.0x with no modification** to the links, sprockets or frame, apart from the added mounting pegs.

**Three-hub layout: not in this folder** (it is built separately, see section 9). Twitch's original tread wrapped one big hub and two small ones. The request was to keep that layout with the toy's links. That needs a new frame with three axles, two new small sprockets, and about 19 links on the new path. Nothing in this folder does that: the tread still has the toy's two equal sprockets. See section 8 for what it involves and what I recommend.

**How the requests were read.**

1. The base pedestal is its own part, cut at the old pedestal's top surface. It re-attaches with two pegs on the base that drop into two sockets in the body's bottom (gravity only, no latch).
2. "Not interfere" means two things. The treads hang 3.3 mm below the body's flat bottom, so the detached robot stands on its treads. The base has a trench along each side, so the treads never touch it when it is attached.
3. Each tread has two rectangular pegs on its top face as printed. The tread is mounted turned over, so that face (the "new inner wall") goes against the body and the pegs go into two rectangular sockets in the body's side wall. The tread keeps its original print orientation. There are no glue pads.
4. All old tread parts are removed from the body, and the treads sit against the tower's own side face (13.3 mm from the centreline). That also took out the old tread housing beside the tower and the sloped sides of the nose ramp, so the nose is a plain bar joined to the tower by a narrow neck.

Each of these is a parameter in `py_files/twitch_split.py` (section 7). If the intent was different, say so and the parts can be regenerated.

## 1. What is in this folder

| File | Print | What it is |
|---|---|---|
| `Twitch_body.stl` | 1 | Robot without base and treads. Flat bottom with 2 round blind sockets, and 2 rectangular sockets in each side wall. |
| `Twitch_base.stl` | 1 | Pedestal. Two round pegs on top locate the body. A trench along each side keeps the treads clear. |
| `Twitch_tread.stl` | 2 | One tread: the "Tread Fidget Toy" at 1.0x with 2 rectangular pegs on its top face. Print-in-place: frame + 2 sprockets + 17 links (20 separate pieces). The same file serves both sides. |
| `Twitch_assembly.3mf` | none | Everything in its assembled position, for looking at. |
| `Twitch_assembly_preview.png`, `Twitch_parts_preview.png` | none | Quick renders. |
| `twitch_split_report.json` | none | The numbers behind section 5. |
| `Twitch.stl`, `Tread Fidget Toy Redesign v18.stl.stl`, `Ultimate_Tread_Roller_Fidget_Toy.3mf` | none | Inputs, unchanged. |

All printable STLs are already at final size. **Print at 100 %.** The tread's moving-part gaps and the peg fits are absolute millimetres, so rescaling in the slicer breaks them.

| Part | Size (mm) | Volume (mm3) |
|---|---|---|
| Body | 77.2 x 111.3 x 130.8 | 168,311 |
| Base | 119.0 x 131.1 x 30.1 (including the pegs) | 210,121 |
| Tread (each) | 75.6 long x 37.6 high x 26.7 deep (20.0 without the pegs) | 35,811 |
| Assembled | 119.0 x 131.1 x 152.0 | |

This is much bigger than the 2.6x version (about 2.2x in each direction, about 11x the volume). Check that the base (119 x 131 mm) fits your printer and budget filament and time accordingly. Volumes are solid volumes, not print estimates.

## 2. Printing

| Part | Orientation | Notes |
|---|---|---|
| Body | As exported: flat bottom on the bed, head up | Overhangs (binoculars, nose, cables) are likely to need supports. Not analysed, so check in your slicer. |
| Base | Flat bottom on the bed, pegs up | Pegs have a chamfered tip. No supports expected (not checked in a slicer). |
| Tread x2 | As exported: the flat foot face on the bed, the two rectangular pegs sticking up | Print-in-place: no supports or raft under the moving parts. The pegs print last and need no supports. |

Starting settings: the toy's own project file (`Ultimate_Tread_Roller_Fidget_Toy.3mf`, a Bambu P2S project) saves 0.2 mm layers, 0.4 mm nozzle, 2 walls, 15 % grid infill, PLA, no supports, auto brim, 220 C nozzle, 55 C bed. That is what the file contains. The tread is now the toy's own size, so these settings are the closest thing to a known starting point. They are still not validated for this file.

**Print one tread first.** If the links still come apart at 1.0x, the cause is not the scale, and the next step is to look at the printed hinge, not to change the scale again.

## 3. Assembly

You need: a hobby knife, fine sandpaper, and optionally tape, a drop of CA glue, or putty.

1. **Clean and free the treads.** Trim brim and first-layer squish from the foot face and out of the gaps. Flex each loop, turn each sprocket, swing each link. Everything must move freely before the tread goes on the robot. A tread that cannot be freed should be reprinted.
2. **Dry-fit body and base.** Set the body on the base with the pegs in the sockets. The bottom should seat flat on the pedestal top with a little sideways play (designed radial gap 0.25 mm). Too tight: sand the pegs. Too loose: pad the pegs with a layer of tape, or regenerate with `--peg-clearance`.
3. **Fit the treads.** Hold a tread by its frame (the long central rail, not the links) with the pegs pointing at the body's side wall. The pegs sit 1.8 mm off the loop's centre line, so the tread enters only one way up. Push the pegs into the sockets until they bottom out. That sets the gap to the wall (0.5 mm), the height (the loop's lowest run 3.3 mm below the body's bottom) and the front-to-back position. The sockets are 0.15 mm larger than the pegs on each side. Too tight: sand the pegs lightly. Too loose: a layer of tape on the pegs, a drop of glue on the peg sides only, or regenerate with `--tread-peg-clearance`. Keep glue away from the links and sprockets.
4. **Check on the base.** Lower the body onto the base pegs. It should seat flat, with the treads inside their trenches and touching nothing (about 0.3 mm of clearance, so test with a sheet of paper). Spin the treads by hand.

**Use.** Detach: lift the body straight up. Reattach: lower it onto the pegs. Only gravity and the pegs hold it. Detached, it stands on its treads, so its whole weight is carried by the 4 tread pegs (section 6).

## 4. How it is built

- **Split plane** at z = 3.46 in the source model's units (about 21.2 mm above the base's underside at this scale), the top of the old pedestal. Everything below is the base, everything above is the body. The usual 3.5 was avoided: the left belt's underside is a nearly flat terraced surface at 3.486 to 3.494, and a cut plane through it leaves non-manifold slivers (3.49 to 3.52 fail, 3.44 to 3.48 are clean).
- **Old treads and their housing** are cut off the body outside a flat side wall 13.3 mm from the centreline (2.3 in source units), from the split plane up to z = 10.0 (source units, above the old belt's top and the roof strips), starting 10.5 source units back from the front. That plane is the tower's own side face. The nose bar and the tower stay.
- **New treads** are mounted turned over: the top face as printed (frame and link outsides, level at the same height) goes toward the body, and the flat foot face with the round hubs faces outward. The left tread is the right tread turned 180 degrees about a vertical axis, so one file serves both sides.
- **Tread pegs and sockets:** each tread has two pegs, 8.88 mm along the loop x 6.66 mm across the frame x 6.66 mm tall, with a chamfered tip, rooted into the frame. They sit 13.59 mm either side of the tread's centre. The body has four matching sockets (9.18 x 6.96 mm, 6.16 mm deep, so the pegs bottom out with the loop 0.5 mm from the wall). The positions are the widest pair where the pegs stand on solid frame and solid body surrounds every socket. The pegs and sockets are the 2.6x design scaled by 2.22, except the fit clearance, which stays an absolute 0.15 mm per side.
- **Tread scale** is 1.0: the toy's own geometry. Its measured print-in-place gaps are 0.242 to 0.258 mm (link to frame 0.715 mm) and are kept as they are. The tread has no erosion or offset step any more.
- **Base pegs and sockets:** round pegs 11.1 mm diameter x 8.9 mm tall on the base, round sockets 11.6 mm diameter x 11.1 mm deep in the body (the 2.6x sizes scaled by 2.22; the 0.25 mm radial gap is absolute). Both sit on the centreline, 46.1 mm apart (y = -22.7 and +23.4 mm, front is -y).
- **Trenches** in the base are the tread's bounding box (without its pegs) plus 0.3 mm on every side.

## 5. Checks performed

Run on the generated meshes and again on the exported files after reloading them. Numbers are in `twitch_split_report.json`.

| Check | Result |
|---|---|
| Body, base | Each is a single closed shell (no open or non-manifold edges) |
| Tread | 20 closed shells (frame, 2 sprockets, 17 links), also with the pegs added |
| Tread moving-part gaps (exported file) | Frame to sprocket 0.242, sprocket to link 0.242, link to link 0.258 mm, frame to link 0.715 mm. These are the toy's own values |
| Treads vs body | No overlap. Nearest moving part 0.5 mm from the body. The pegs touch the socket floors, by design |
| Treads vs base | No overlap. Closest 0.30 mm |
| Body vs base (assembled) | No overlap. Round peg to socket gap 0.249 mm |
| Detached robot | Body bottom 3.3 mm above the table. Estimated centre of mass lies between the tread contact patches (19.2 mm margin at the front, 23.0 mm at the rear) |
| Rebuild | A cold run (no cache) reproduces the delivered body, base and tread STLs byte for byte |
| Variants | `--tread-drop 1.5`, `--tread-peg-clearance 0.1` and `--peg-clearance 0.15` at `--scale 5.77` all ran to completion with closed body and base shells and no overlaps |

The assembly 3MF stores the same meshes as the STLs plus a position for each, and loads as four valid solids.

The renders (`Twitch_assembly_preview.png`, `Twitch_parts_preview.png`) were looked at: both treads sit beside the tower, the base trenches are visible, and the body's rectangular and round sockets are visible from below. Renders are not a substitute for a slicer check.

## 6. Not verified, and risks

- **Nothing has been printed at this scale.** All clearances are measurements on the digital mesh. Real prints depend on printer calibration, filament and cooling.
- **Why the 0.45x links failed is not known.** The thin-hinge explanation is a diagnosis from the geometry, not a measurement of the broken parts. Printing at 1.0x removes the suspected cause, but it does not prove it.
- **Tread pegs carry the robot.** When the body is detached and the robot stands on its treads, its whole weight hangs on four 8.9 x 6.7 mm pegs, 6.2 mm deep. They have about 5 times the cross-section of the 2.6x pegs, but they are still printed standing up, so their layer lines run across the load, which is the weak direction for FDM. They may bend, crack or pull out, especially with the 0.15 mm slip fit. A drop of glue or more infill would help. None of this was tested or calculated, and the robot is now about 11 times heavier.
- **Peg retention.** With no glue, how well the treads stay on depends on the fit. 0.15 mm per side is a guess.
- **Rolling under load.** The treads are a hand-turned fidget mechanism and have no drive. Under the robot's weight the loop may drag or jam. Not tested.
- **Base peg retention.** No latch. The base pegs only locate, and the fit is untested. Add putty, tape or magnets if you want it to stay put.
- **Centre of mass** assumes uniform solid density. The real value depends on infill and supports.
- **Narrow tower foot.** The body is about 26.5 mm wide at the treads' zone, and each tread socket pair is cut into it from the side. Sockets were required to keep solid body material around them. That was checked on the model, not by any strength estimate.
- **Cut plane.** The side wall is a flat plane through the tower. It trims a few small bumps on the tower's sides. Nothing was done to blend them.
- **Nose.** Removing the old tread front took off the sloped sides of the nose ramp too. The gap from the treads' front to the nose bar was not re-measured at this scale.
- **Tread overhang over the pedestal.** Measured on the 2.6x version only (about 0.2 % of the footprint). Not re-measured at 5.77x.
- **Body supports** were not analysed. The multicolour split in `3mf/Twitch.3mf` (`py_files/twitch_to_3mf.py`) is **not** applied to the new body.
- **Source mesh.** `Twitch.stl` has internal self-overlaps. Untouched regions keep the source triangles, so the body inherits them. It was verified as a closed shell, not as free of self-intersections.
- **Licence.** The tread is the "Tread Fidget Toy Redesign v18" model with added pegs. Check its licence before sharing it.

## 7. Regenerating or changing it

```
pip install numpy trimesh networkx manifold3d matplotlib    # matplotlib is only for --preview
python py_files/twitch_split.py --scale 5.77 --preview      # --cache DIR keeps the slow tread step
```

The script's default is still `--scale 2.6` (the old 0.45x-tread version). **The files in this folder were made with `--scale 5.77`**, so pass it.

| Flag | Default | Effect |
|---|---|---|
| `--scale` | 2.6 | Print scale of the whole robot. At 5.77 the tread scale is 1.0 (unmodified toy). Peg and socket sizes scale with it; clearances do not. |
| `--tread-scale` | derived | Scale of the toy. 1.0 at `--scale 5.77`. |
| `--clearance` | 0.25 | Print-in-place gap restored in treads built below 1.0x (mm). Not used at 1.0x. |
| `--tread-drop` | derived (1.5 native mm, 3.33 mm at 5.77) | How far the treads hang below the body's flat bottom (mm). 0 means flush and no trenches, which makes the treads rest on the pedestal. |
| `--peg-clearance` | 0.25 | Radial round-peg to socket gap, base to body (mm). |
| `--tread-peg-clearance` | 0.15 | Per-side gap between a tread's rectangular pegs and the body's sockets (mm). |
| `--out`, `--cache`, `--preview` | | Output folder, cache folder for the tread step, and PNG previews. |

Constants (peg and socket sizes, split plane, margins) are at the top of `py_files/twitch_split.py`. Outputs in this folder are generated, so change the script and rerun instead of editing them.

## 8. Three working hubs (not built)

The tread here is the toy's loop: 17 identical links around two equal sprockets (about 14 mm tip radius, 9 teeth, centres 39 mm apart). Twitch's original belt ran around one big hub and two small ones. At this scale the big hub would match a toy sprocket and the small ones would be about 9 mm in radius.

Building that with the toy's unmodified links means:

- A new frame with three axles, since the toy's frame has two.
- Two new small sprockets that mesh with the same links, for example 5 or 6 teeth at the link pitch (about 9.75 mm). The toy's link and tooth shapes would have to be measured off the mesh first.
- About 19 links around the new path instead of 17, laid out so the teeth line up all the way round.
- All of it is geometry I can calculate, but **whether it turns freely and keeps the chain on can only be judged by printing**. Small sprockets with a chain this stiff may bind.

Recommendation: print one tread from this folder first. If the 1.0x links hold and roll, a three-hub frame is a reasonable next step. If they still come apart, a new frame would inherit the same fault.

## 9. Three-hub variant

`ThreeHub/` holds a separate build with one big (10-tooth, touching the ground) and two small hubs per side, made from the same toy links. It has its own `PLAN.md`. `ThreeHub_raised/` keeps the earlier version whose 9-tooth middle hub was raised off the ground. The STL and 3MF files in this folder were not changed to make it (the default build was re-run and reproduces them byte for byte). It is built with `python py_files/twitch_split.py --three-hub`.
