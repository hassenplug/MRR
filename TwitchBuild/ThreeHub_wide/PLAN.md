# Twitch, three-hub tread with wide tracks: build plan

Draft, 2026-12-06. This is `TwitchBuild/ThreeHub/` with **wider tracks**: each tread is 31.8 mm wide instead of the toy's 20.0 mm, so its outer face is where the original track's outer face was (45.6 mm from the centre line). The **body is unchanged** (the same STL as in `ThreeHub/`, byte for byte), the treads stay against the tower, and the added width goes outward. To get it, the links, the sprockets and the posts are stretched in the middle of their width (section 5), so unlike `ThreeHub/` **the links are no longer the toy's unmodified links**. `ThreeHub/`, `ThreeHub_raised/` and the two-hub version in `TwitchBuild/` are untouched. Everything here is checked on the digital model only (section 5). **Nothing has been printed**, so every fit, strength and motion statement is a prediction until a test print confirms it (section 6).

## 1. What is in this folder

| File | Print | What it is |
|---|---|---|
| `Twitch_body.stl` | 1 | Same body as the two-hub version: robot without base and treads, flat bottom with 2 round blind sockets, 2 rectangular sockets in each side wall. The rectangular sockets are in new positions for the new tread (and differ slightly from the raised version's). |
| `Twitch_base.stl` | 1 | Pedestal with 2 locating pegs and a trench along each side. The trenches are cut for the new, longer tread. |
| `Twitch_tread.stl` | 2 | One three-hub tread, print-in-place: frame + 3 sprockets + 18 links (22 separate pieces) + 2 rectangular pegs on the plate face. The same file serves both sides. |
| `Twitch_assembly.3mf` | none | Everything in its assembled position, for looking at. |
| `Twitch_assembly_preview.png`, `Twitch_parts_preview.png` | none | Quick renders. |
| `twitch_split_report.json` | none | The numbers behind section 5. |

All printable STLs are at final size (robot 5.77x, tread 1.0x). **Print at 100 %.** The print-in-place gaps and peg fits are absolute millimetres.

| Part | Size (mm) | Volume (mm3) |
|---|---|---|
| Body | 77.2 x 111.3 x 130.8 | 168,311 |
| Base | 119.0 x 131.1 x 30.1 (with pegs); the trenches are wider | 203,429 |
| Tread (each) | 82.8 long x 40.6 high x 38.5 deep (31.8 without the pegs) | 58,432 |
| Assembled | 119.0 x 131.1 x 152.0 | |

## 2. How it differs from the two-hub version

| | Two hubs (`TwitchBuild/`) | Three hubs (this folder) |
|---|---|---|
| Hubs | 2 equal sprockets, 9 teeth | 1 big sprocket (10 teeth) + 2 small sprockets (6 teeth) |
| Links | 17, the toy's | 18, the toy's link stretched 11.8 mm wider in the middle of its width (section 5) |
| Tread size | 75.6 x 37.6 x 20 | 82.8 x 40.6 x 31.8 |
| Flat run on the ground | the whole bottom of the loop | the whole bottom of the loop: all three hubs are tangent to the same bottom line, a straight run of about 54 mm between the two small hubs |
| Plate (frame) | toy's dog-bone | two bars from the big hub to each small hub, plus a support block under each |
| Track position | | Inner face 13.8 mm from the centre line (against the tower, as in `ThreeHub/`), outer face 45.6 mm, the original track's outer face. The original track itself was 19.0 mm wide, 26.5 to 45.6 mm from the centre line; this tread is wider than that, because it also fills the strip between the tower and the original track |
| Peg spacing | +-13.6 mm | +-14.9 mm |
| Tread position | | 1.5 mm further forward than the old tread's centre, so the body is solid behind both rear sockets |

Hub sizes against the original Twitch, at this scale (the original wheels are read from `py_files/twitch_to_3mf.py`):

| | Original Twitch | This tread |
|---|---|---|
| Big hub radius | about 14.1 mm | 15.77 mm (10 teeth) |
| Small hub radius | about 8.9 mm | 9.75 mm (6 teeth) |
| Hub spacing | about 28.9 mm | 27.84 mm |
| Big hub axis above the small ones | about 5.2 to 5.9 mm | 6.03 mm |

The differences are forced by the links. A sprocket must have a whole number of teeth at the link pitch (9.748 mm), so the pitch radius can only be 8.29 mm (5 teeth), 9.75 mm (6), 11.23 mm (7), 14.25 mm (9, the toy's) or 15.77 mm (10). Six teeth was the nearest to the small wheels' 8.9 mm. Ten teeth gives a big hub that touches the ground, with its top 31.55 mm above the bottom hinge line (the raised 9-tooth hub was at 31.95 mm). The spacing is solved so that 18 links close the loop; with 10 and 6 teeth it comes out at 27.84 mm. A 9-tooth hub could not touch the ground, because its teeth would hit the bottom run.

## 3. Printing

Same as the two-hub version: body flat bottom down (check supports for overhangs in your slicer), base flat bottom down with pegs up, treads with the foot face on the bed and the pegs up, no supports under the moving parts. The toy's project file (`Ultimate_Tread_Roller_Fidget_Toy.3mf`) stores 0.2 mm layers, 0.4 mm nozzle, 2 walls, 15 % infill, PLA, no supports, auto brim. Those are the closest thing to a known starting point for the links. The new parts (small sprockets, frame) have no tested settings.

The plate is printed last, floating over the sprockets, now 11.8 mm higher than in `ThreeHub/` on correspondingly longer posts. By estimate the longest unsupported stretch under it is still about 5 mm, with a support block under each bar (not checked in a slicer).

**Print one tread first** and free it before printing the rest.

## 4. Assembly

Steps are the same as in the two-hub plan: free every tread by hand, dry-fit body and base, push the tread pegs into the side sockets until they bottom out (that sets the 0.5 mm gap to the wall, the height and the fore-aft position), then lower the body on the base and spin the treads. Peg size, socket size and clearances are unchanged (8.88 x 6.66 x 6.66 mm pegs, 6.16 mm deep sockets, 0.15 mm per side), except that the pegs sit at +-14.9 mm from the tread's centre. The pegs are not on the tread's mid-line (they sit on the plate bars), so the tread goes on one way up.

## 5. How the tread is built, and what was checked

Built by `py_files/twitch_tread3.py`; all numbers below are measured on the toy file by the script, not typed in.

- **Links:** the 17 toy links are identical rigid copies. The hinge pin and socket positions are solved from how the toy's links sit relative to each other (residual 0.0001 mm). The pitch is 9.748 mm. The 18th link is the same mesh. Each link is stretched 11.8 mm along its width, in the middle of that width: every vertex of the mesh above z = 10.0 moves up by 11.8 mm, and those between z = 9.5 and 10.0, where the link's profile is constant (the mesh has vertices exactly at 9.5 and 10.0), move in proportion. So the link keeps its two ends exactly as the toy has them and gains a straight section of its middle profile between them. The same is done to the sprockets (their tooth profile is constant from z = 4.76 to 10.24) and to the posts (constant radius from z = 3 to 12), at the same heights, so the teeth engage the full width of the link and every gap stays what it was. No boolean is used on the links, the topology is unchanged, and the stretched part is checked against the original by slicing it at five heights. Pitch, hinge pin and socket positions are unchanged, and the gaps were re-checked by the motion check (0.242 mm sprocket to link, as before). Two joined links (unstretched) were also tested alone: no overlap at any bend angle up to 90 degrees (the toy uses at most 40, this tread needs 60 on the small hubs).
- **Big hub:** a 10-tooth sprocket made the same way as the small ones (next item), with the toy's post profile grown by 1.52 mm in radius. Its pockets are circles of 3.30 mm radius centred on hinge points on a 15.77 mm circle.
- **Small and big hubs:** each sprocket's tooth is the toy's tooth, cut out of its 9-tooth sprocket and moved so the two hinge points beside it sit on the new pitch circle (9.75 mm for the small hubs, 15.77 mm for the big one). The ring under the teeth is a plain tube. The small hubs' post is the toy's post profile with every radius reduced by the pitch-radius difference (4.50 mm), which makes it 6.1 mm in diameter in its middle section. The sprocket bore is the post profile grown by 0.25 mm in every direction.
- **Hub decoration (outer face of each stationary post):** the toy's own posts have a ring groove on their outer face, which the rebuilt posts left out. Each post now has a rim groove (0.8 mm wide, 1 mm in from the post's edge), a round centre cap, spoke slots 0.8 mm wide from the cap to the groove, and hexagonal lug-nut pockets between the spokes, all cut 0.6 mm deep into the face. The big hub (post radius 11.0 mm) has 6 spokes and 6 lug nuts (hexagons of 1.0 mm circumradius); each small hub (post radius 5.0 mm) has 3 and 3 (0.5 mm circumradius, about 1 mm across, so they may only print as dimples). Only material is removed (103 mm3 per tread) and only in the outer 0.6 mm of the posts, which is a 0.6 mm recess in the printed foot face on the bed with nothing to bridge. The post's outline, the bore, the sprockets and the links are unchanged: all 21 moving parts were compared with and without the decoration and are identical, and the frame without the decoration contains the frame with it. The motion check was not repeated, since nothing was added.
- **Chain path:** the hinge path is the convex hull of the three pitch circles, with the bottom run tangent to all three (path length 177.74 mm). The spacing was solved so that 18 links close the path with 0 to 0.205 mm of slack, depending on the position of the chain (the sprockets' chordal action). The chain is never too short.
- **Posts and plate:** the posts are stretched in the middle (z = 9.5 to 10.0, where they are plain cylinders), so the plate sits 11.8 mm higher, in the same position relative to the stretched links. The plate is 3.2 mm thick (z 28.6 to 31.8) with a 1 mm chamfer round the top edge, like the toy's. Its edge is 0.7 mm inside the knuckles, as the toy's is.

| Check | Result |
|---|---|
| Tread file (reloaded) | 22 closed shells: frame, 3 sprockets, 18 links. The meshes the slicer sees are the ones tested |
| Moving-part gaps in the exported file | Frame to sprocket 0.246, sprocket to link 0.242, link to link 0.258 mm, frame to link 0.717. The toy's own values are about 0.25 |
| Overlaps in the exported file | None (link-link, frame-sprocket, sprocket-link) |
| Motion, ideal model | The chain was moved through one full link pitch in 24 steps with every sprocket turning with it. No overlap at any step. Tightest gaps: big sprocket to link 0.223, big sprocket to frame 0.243, small sprocket to link 0.242, frame to sprocket 0.247, interior link to link 0.258, frame to link 0.715 mm. A finer scan of the big sprocket against the links (96 positions, 0.1 mm apart) also found no overlap, tightest gap 0.223 mm. The joint where the slack collects is reported separately (0.068 mm at its worst step) |
| Treads vs body | No overlap. Nearest moving part 0.5 mm from the body |
| Treads vs base | No overlap. Closest 0.30 mm |
| Body vs base | No overlap. Round peg to socket gap 0.249 mm |
| Body, base | Each a single closed shell. The body is identical to the two-hub version's in size and volume |
| Balance (detached robot) | The body's centre of mass is 25.9 mm behind the front end of the flat run and 28.4 mm in front of the rear end, with uniform density assumed. The two-hub tread gives 16.1 and 21.6 mm by the same calculation |
| Rebuild | Not rebuilt a second time for a byte comparison. The body STL is identical to `ThreeHub/`'s |

The assembly 3MF loads as four closed solids (body, base, two treads).

## 6. Not verified, and risks

- **Nothing has been printed.** The motion check is a model with rigid parts and exact hinges. It does not include friction, flex, print tolerance or slack in the hinges. The 0.25 mm gaps are the toy's, proven on the toy's own parts, not on these.
- **All three sprockets are new.** Their tooth shape is the toy's 9-tooth tooth moved to a 6-tooth and a 10-tooth wheel, and it was only tested by the model. The pockets match the toy's. On the 6-tooth wheels the flanks beside them are rotated 10 degrees more than on the toy's wheel; on the 10-tooth wheel they are rotated slightly the other way. If the teeth rub or the chain skips on a print, that is where to look first. The big sprocket's tightest gap to a link is 0.223 mm, a little under the toy's 0.25 mm; if it binds, `TOOTH_CUT_BACK` in `twitch_tread3.py` is the parameter to try first (untested suggestion).
- **Chordal action.** A 6-tooth wheel makes the chain speed vary more than a 9-tooth one (the hinges rise and fall by about 1.3 mm per tooth), so the small hubs may turn a bit unevenly, and the loop's length demand varies by 0.25 mm (covered by the hinges' play, not tested).
- **Few teeth engaged on the big hub.** The chain wraps only a small arc of it (the earlier raised version wrapped about 50 degrees; this one was not re-measured), so probably only 1 or 2 teeth hold the chain there at a time.
- **The big hub now carries ground load.** A share of the robot's weight goes through the big sprocket and its post. Not calculated.
- **Posts are 11.8 mm longer.** The small hubs' posts are 6.1 mm in diameter in the middle section and now about 29 mm long, printed standing up, so a bending load runs across the layers. The robot's weight reaches the plate and pegs through these posts, with a longer lever arm than in `ThreeHub/`. The rough hand calculation that was done for the shorter posts (a few grams per hub) was **not** repeated for these and the loads of a standing robot were never calculated. This is the first thing to test.
- **The stretched links are new.** Their hinge pins and sockets are the toy's, but the link as a whole is a modification. Link strength is untested. The sprockets are stretched the same way and engage the full 31.8 mm width, but the stretched section of each tooth and link is a plain straight section 12.3 mm long, which is untested too.
- **Tread corners over the base.** In the preview the wider treads appear to reach past the pedestal's outline at the front and rear corners. There is no overlap (closest 0.3 mm), but the tread outer corners are not over the base there.
- **Tread pegs carry the robot** (unchanged from the two-hub plan): four 8.9 x 6.7 mm pegs, printed standing up, with a 0.15 mm slip fit. Not tested or calculated.
- **Front clearance.** The tread's front end is about 5 mm further forward than the two-hub tread's. There is no overlap, and the gap to the nose bar was not measured.
- **Overhang over the pedestal and body supports** are as unanalysed as in the two-hub version.
- **Licence.** The links, big sprocket, post profile and tooth are the "Tread Fidget Toy Redesign v18" model's geometry. Check its licence before sharing.

## 7. Regenerating

```
pip install numpy trimesh networkx manifold3d matplotlib
python py_files/twitch_split.py --three-hub --track-width original --hub-decor --preview   # about 1.5 minutes, writes TwitchBuild/ThreeHub_wide (without --hub-decor the hub faces are plain)
python py_files/twitch_split.py --three-hub --preview       # the 20 mm tread, writes TwitchBuild/ThreeHub
python py_files/twitch_split.py --three-hub --big-teeth 9   # the earlier raised version, writes TwitchBuild/ThreeHub_raised
```

`--three-hub` sets `--scale` to 5.77 and the output folder. The tread is not scaled. `--track-width W` sets the tread width in mm (default 20; `original` gives 31.8 at 5.77x). The other flags (`--tread-drop`, `--peg-clearance`, `--tread-peg-clearance`, `--out`) work as in the two-hub plan. `--big-teeth` (default 10) and `--links` (default 18) change the design; the other parameters (6 small teeth, 5.9 mm bar half-width, tooth and bore clearances) are constants at the top of `py_files/twitch_tread3.py`. The tread's position is searched, in 0.5 mm steps up to 12 mm forward, until the body is solid behind both rear sockets.

Running without `--three-hub` reproduces the two-hub files in the parent folder byte for byte (tested at `--scale 5.77`). The script needs `manifold3d` and `networkx`, which are not in the repository's `requirements.txt`.
