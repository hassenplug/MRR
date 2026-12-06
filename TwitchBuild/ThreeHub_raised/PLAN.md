# Twitch, three-hub tread: build plan

Draft, 2026-12-05. **This is the earlier, raised-hub version, kept for reference.** The current three-hub tread (10-tooth middle hub touching the ground) is in `TwitchBuild/ThreeHub/`. The files here were made by an earlier revision of `py_files/twitch_split.py` and `twitch_tread3.py`; `python py_files/twitch_split.py --three-hub --big-teeth 9` builds the same design again, but the output may differ slightly from these files (the tread's support blocks were sized differently), so it is not guaranteed to match byte for byte. The rest of this file describes the raised version. This is the **three-hub variant**: one big hub and two small hubs per side, with the "Tread Fidget Toy" links unmodified. The two-hub version (the toy's tread as it is) is untouched in the parent folder, `TwitchBuild/`, with its own `PLAN.md`. Everything here is checked on the digital model only (section 5). **Nothing has been printed**, so every fit, strength and motion statement is a prediction until a test print confirms it (section 6).

## 1. What is in this folder

| File | Print | What it is |
|---|---|---|
| `Twitch_body.stl` | 1 | Same body as the two-hub version: robot without base and treads, flat bottom with 2 round blind sockets, 2 rectangular sockets in each side wall. The rectangular sockets are in new positions for the new tread. |
| `Twitch_base.stl` | 1 | Pedestal with 2 locating pegs and a trench along each side. The trenches are cut for the new, longer tread. |
| `Twitch_tread.stl` | 2 | One three-hub tread, print-in-place: frame + 3 sprockets + 18 links (22 separate pieces) + 2 rectangular pegs on the plate face. The same file serves both sides. |
| `Twitch_assembly.3mf` | none | Everything in its assembled position, for looking at. |
| `Twitch_assembly_preview.png`, `Twitch_parts_preview.png` | none | Quick renders. |
| `twitch_split_report.json` | none | The numbers behind section 5. |

All printable STLs are at final size (robot 5.77x, tread 1.0x). **Print at 100 %.** The print-in-place gaps and peg fits are absolute millimetres.

| Part | Size (mm) | Volume (mm3) |
|---|---|---|
| Body | 77.2 x 111.3 x 130.8 | 168,311 |
| Base | 119.0 x 131.1 x 30.1 (with pegs) | 209,207 |
| Tread (each) | 82.6 long x 41.0 high x 26.7 deep (20.0 without the pegs) | 33,582 |
| Assembled | 119.0 x 131.1 x 152.0 | |

## 2. How it differs from the two-hub version

| | Two hubs (`TwitchBuild/`) | Three hubs (this folder) |
|---|---|---|
| Hubs | 2 equal sprockets, 9 teeth | 1 big sprocket (9 teeth, the toy's own) + 2 small sprockets (6 teeth) |
| Links | 17, the toy's | 18, the same link mesh |
| Tread size | 75.6 x 37.6 x 20 | 82.6 x 41.0 x 20 |
| Flat run on the ground | the whole bottom of the loop | between the two small hubs only (54 mm); the big hub's teeth stop 3.65 mm above that run's hinge line (8.4 mm above the ground) |
| Plate (frame) | toy's dog-bone | two bars from the big hub to each small hub, plus a support block under each |
| Peg spacing | +-13.6 mm | +-15.6 mm |
| Tread position | | 2 mm further forward than the old tread's centre, so the body is solid behind both rear sockets |

Hub sizes against the original Twitch, at this scale (the original wheels are read from `py_files/twitch_to_3mf.py`):

| | Original Twitch | This tread |
|---|---|---|
| Big hub radius | about 14.1 mm | 14.25 mm (the toy sprocket's pitch radius) |
| Small hub radius | about 8.9 mm | 9.75 mm |
| Hub spacing | about 28.9 mm | 27.76 mm |
| Big hub above the small ones | about 5.2 to 5.9 mm | 7.95 mm |

The differences are forced by the links. A sprocket must have a whole number of teeth at the link pitch (9.748 mm), so the small pitch radius can only be 8.29 mm (5 teeth), 9.75 mm (6) or 11.23 mm (7). Six was the nearest to 8.9. The spacing is solved so that 18 links close the loop. The big hub is raised so that its teeth clear the knuckles of the bottom run, and the original wheels are tangent to the ground.

## 3. Printing

Same as the two-hub version: body flat bottom down (check supports for overhangs in your slicer), base flat bottom down with pegs up, treads with the foot face on the bed and the pegs up, no supports under the moving parts. The toy's project file (`Ultimate_Tread_Roller_Fidget_Toy.3mf`) stores 0.2 mm layers, 0.4 mm nozzle, 2 walls, 15 % infill, PLA, no supports, auto brim. Those are the closest thing to a known starting point for the links. The new parts (small sprockets, frame) have no tested settings.

The plate is printed last, floating over the sprockets. By estimate the longest unsupported stretch under it is about 5 mm, with a support block under each bar (not checked in a slicer).

**Print one tread first** and free it before printing the rest.

## 4. Assembly

Steps are the same as in the two-hub plan: free every tread by hand, dry-fit body and base, push the tread pegs into the side sockets until they bottom out (that sets the 0.5 mm gap to the wall, the height and the fore-aft position), then lower the body on the base and spin the treads. Peg size, socket size and clearances are unchanged (8.88 x 6.66 x 6.66 mm pegs, 6.16 mm deep sockets, 0.15 mm per side), except that the pegs sit at +-15.6 mm from the tread's centre. The pegs are not on the tread's mid-line (they sit on the plate bars, 3.8 mm below it), so the tread goes on one way up.

## 5. How the tread is built, and what was checked

Built by `py_files/twitch_tread3.py`; all numbers below are measured on the toy file by the script, not typed in.

- **Links:** the 17 toy links are identical rigid copies. The hinge pin and socket positions are solved from how the toy's links sit relative to each other (residual 0.0001 mm). The pitch is 9.748 mm. The 18th link is the same mesh. No link geometry is changed. Two joined links were also tested alone: no overlap at any bend angle up to 90 degrees (the toy uses at most 40, this tread needs 60 on the small hubs).
- **Big hub:** the toy's own sprocket and post. Its pockets are circles of 3.30 mm radius centred on hinge points on a 14.25 mm circle about the bore's axis (fitted).
- **Small hubs:** the sprocket's tooth is the toy's tooth, cut out of its sprocket and moved so the two hinge points beside it sit on a 9.75 mm circle. The ring under the teeth is a plain tube. The post is the toy's post profile with every radius reduced by the pitch-radius difference (4.50 mm), which makes it 6.1 mm in diameter in its middle section. The sprocket bore is the post profile grown by 0.25 mm in every direction.
- **Chain path:** the hinge path is the convex hull of the three pitch circles, with the bottom run tangent to both small hubs. The spacing was solved so that 18 links close the path exactly at the print pose. At other positions of the chain the loop is up to 0.25 mm longer than the path (the sprockets' chordal action) and never shorter.
- **Plate:** 3.2 mm thick (z 16.8 to 20) with a 1 mm chamfer round the top edge, like the toy's. Its edge is 0.7 mm inside the knuckles, as the toy's is.

| Check | Result |
|---|---|
| Tread file (reloaded) | 22 closed shells: frame, 3 sprockets, 18 links. The meshes the slicer sees are the ones tested |
| Moving-part gaps in the exported file | Frame to sprocket 0.242, sprocket to link 0.242, link to link 0.258 mm, frame to link 0.715. These are the toy's own values |
| Overlaps in the exported file | None (link-link, frame-sprocket, sprocket-link) |
| Motion, ideal model | The chain was moved through one full link pitch in 24 steps with every sprocket turning with it. No overlap at any step. Tightest gaps: sprocket to link 0.242, frame to sprocket 0.247, interior link to link 0.258, frame to link 0.715 mm |
| Treads vs body | No overlap. Nearest moving part 0.5 mm from the body |
| Treads vs base | No overlap. Closest 0.30 mm |
| Body vs base | No overlap. Round peg to socket gap 0.249 mm |
| Body, base | Each a single closed shell. The body is identical to the two-hub version's in size and volume |
| Balance (detached robot) | The body's centre of mass is 26.4 mm behind the front end of the flat run and 27.9 mm in front of the rear end, with uniform density assumed. The two-hub tread gives 16.1 and 21.6 mm by the same calculation |
| Rebuild | A second run reproduces body, base and tread STLs byte for byte (about 70 s) |

The assembly 3MF loads as four closed solids (body, base, two treads).

## 6. Not verified, and risks

- **Nothing has been printed.** The motion check is a model with rigid parts and exact hinges. It does not include friction, flex, print tolerance or slack in the hinges. The 0.25 mm gaps are the toy's, proven on the toy's own parts, not on these.
- **The small sprockets are new.** Their tooth shape is the toy's 9-tooth tooth moved to a 6-tooth wheel, and it was only tested by the model. The pockets match the toy's. The flanks beside them are rotated 10 degrees more than on the toy's wheel. If the teeth rub or the chain skips on a print, that is where to look first.
- **Chordal action.** A 6-tooth wheel makes the chain speed vary more than a 9-tooth one (the hinges rise and fall by about 1.3 mm per tooth), so the small hubs may turn a bit unevenly, and the loop's length demand varies by 0.25 mm (covered by the hinges' play, not tested).
- **Few teeth engaged.** The chain wraps 50 degrees of the big hub, so only 1 or 2 teeth hold it at a time. Under load that is a small area.
- **The big hub is clear of the ground.** The bottom run has 0.6 mm to the big sprocket's teeth. If the run is pushed up by an uneven floor, they could touch.
- **Small posts.** 6.1 mm diameter and 17 mm long, printed standing up, so a bending load runs across the layers. A rough hand calculation (assuming about 25 g per tread, so a few grams per hub) gives a stress far below PLA's strength, but it is an estimate, not a test.
- **Tread pegs carry the robot** (unchanged from the two-hub plan): four 8.9 x 6.7 mm pegs, printed standing up, with a 0.15 mm slip fit. Not tested or calculated.
- **Front clearance.** The tread's front end is 5.5 mm further forward than the two-hub tread's. There is no overlap, and the gap to the nose bar was not measured.
- **Overhang over the pedestal and body supports** are as unanalysed as in the two-hub version.
- **Licence.** The links, big sprocket, post profile and tooth are the "Tread Fidget Toy Redesign v18" model's geometry. Check its licence before sharing.

## 7. Regenerating

```
pip install numpy trimesh networkx manifold3d matplotlib
python py_files/twitch_split.py --three-hub --preview       # about 1.5 minutes, writes TwitchBuild/ThreeHub
```

`--three-hub` sets `--scale` to 5.77 and the output folder. The tread is not scaled. The other flags (`--tread-drop`, `--peg-clearance`, `--tread-peg-clearance`, `--out`) work as in the two-hub plan. The design parameters (18 links, 6 teeth, 0.6 mm bottom clearance, 5.9 mm bar half-width) are constants at the top of `py_files/twitch_tread3.py`. The tread's position is searched, in 0.5 mm steps up to 12 mm forward, until the body is solid behind both rear sockets.

Running without `--three-hub` reproduces the two-hub files in the parent folder byte for byte (tested at `--scale 5.77`).
