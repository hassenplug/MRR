# Jonny5, moving treads: build plan

Draft, 2026-12-06. A moving replacement for the two solid tread/hub blocks in `johnny5.stl`, built from the "Tread Fidget Toy" parts: the links are the toy's, unmodified, and the sprocket tooth and post are the ones used for the three-hub Twitch tread (`TwitchBuild/ThreeHub/`). Everything is checked on the digital model only (section 5). **Nothing has been printed**, and the fit to the rest of Jonny5 has not been checked (section 6), so every fit, strength and motion statement is a prediction until a test print confirms it.

`johnny5.stl` itself is not changed.

## 1. What is in this folder

| File | Print | What it is |
|---|---|---|
| `Jonny5_treads.stl` | 1 file, 2 treads | The right tread and its mirror image (the left tread), flat on the bed, side by side. Print-in-place: each tread is a frame, 3 sprockets and 30 links (34 separate pieces). |
| `Jonny5_tread_in_place.stl` | none | The right tread at the position of the old right tread (component 1 of `johnny5.stl`), with that file scaled to 150 %. For checking against the old part in a viewer. |
| `Jonny5_tread_preview.png`, `Jonny5_tread_outline_vs_old.png` | none | Renders. The second overlays the new loop on the old tread's outline x 1.5. |
| `jonny5_tread_report.json` | none | The numbers behind section 5. |
| `johnny5.stl` | | The original, untouched. |

Both treads are at final size. **Print them at 100 %.** The print-in-place gaps are absolute millimetres. The rest of Jonny5 has to be printed at 150 % (next section).

| | Size (mm) | Volume (mm3) |
|---|---|---|
| One new tread | 133.0 long x 68.1 high x 35.2 wide (including the ring) | 85,840 |
| Old tread x 1.5 | 133.9 x 67.9 x 31.1 | |

## 2. Why 150 %

The pads of the old tread have a pitch of 6.5 mm. The toy's links have 9.748 mm. Unmodified links therefore fit only if the rest of Jonny5 is 1.5 times larger (9.748 / 6.5 = 1.50). The new hub axes, the loop's size and the socket ring are the old ones times 1.5. Shrinking the links instead would also shrink the 0.25 mm print-in-place gaps to about 0.17 mm. The Twitch links, at about 0.45 of the toy's size, came apart, so that was not done.

## 3. How it differs from the old tread

| | Old tread (x 1.5) | New tread |
|---|---|---|
| Construction | Solid block, pads fused to it | Frame + 3 sprockets + 30 links, each free to move |
| Hubs (front, top, rear) | Axes at the old positions x 1.5; no real hubs | 8-tooth (pitch radius 12.74 mm), 12-tooth (18.83 mm), 8-tooth (12.74 mm). Same axis positions to within about 1 mm; the end hubs are 99.7 mm apart (old: 98.6 mm). Whole-tooth counts force the radii: the old shape needed about 13.3, 18.2 and 12.8 mm |
| Outer wall | Flat wall on the outer side | **No flat wall.** The open side (sprockets, post ends, link edges) faces outward, because the frame plate has to be on the robot side |
| Inner side | Ring around the top hub: 19.4 mm bore, 8.3 mm deep, 26.7 mm outside (x 1.5: 29.1, 12.45, 40.1 mm) | The same ring, same size, standing on a floor layer 20.7 .. 22.7 mm above the open side, around the top hub |
| Armour plate | Slab over the rear slope | Slab 63 x 5 mm over the same slope, 2.25 mm clear of the links, fixed to the ring's floor layer by a strap |
| Round bumps, hub disc, front arm | Present | Dropped |
| Width | 31.1 mm | 35.2 mm. The ring face is where the old one was, so the open side sticks out 4.1 mm further on the outside |

## 4. Printing and assembly

Print orientation: the open side (hubs and links) on the bed, the ring up. This is the toy's own orientation (foot face down, plate up). No supports under the moving parts. The toy's project file (`Ultimate_Tread_Roller_Fidget_Toy.3mf`) stores 0.2 mm layers, 0.4 mm nozzle, 2 walls, 15 % infill, PLA, no supports, auto brim; those are the closest thing to a tested starting point for the links. The sprockets and frame have no tested settings.

Unsupported places (estimated from the model, **not checked in a slicer**):
- The frame plate floats over the sprockets as in the toy, with a support block under each bar.
- The ring's floor layer (2 mm thick) passes 0.7 mm over the links. The ring overhangs its pedestal by about 6 mm, and the farthest point of the layer from the pedestal or the armour plate is about 9 mm. That is a bridge over the links; it may need slicer supports or a brim of support just there.
- The armour plate is a wall on the bed up to the floor layer.

**Print one tread first** and free every link by hand before printing the second.

Assembly: free the links, test-fit the ring against the body part it goes with (section 6) before gluing or fixing, then mount the treads. The left tread is the mirror image of the right one, so use the file's two treads as printed (do not print the same one twice).

## 5. How the tread is built, and what was checked

Built by `py_files/jonny5_tread.py`, using `py_files/twitch_tread3.py` (toy measurements, sprocket tooth, post, chain path) and `py_files/twitch_split.py`. The old tread's hub axes, ring and mirror relation are constants in the script, checked against `johnny5.stl` each run (the run stops if the ring does not match).

- **Links:** the toy's link mesh, unmodified, 30 copies. The chain lies on the convex hull of the three pitch circles with the bottom run tangent to the end hubs. The hub spacing was solved so that 30 links close the path exactly at the print pose; at other positions the chain has 0 to 0.06 mm of slack, never too short.
- **Sprockets and posts:** the toy's tooth moved onto each pitch circle, the toy's post profile moved by the pitch-radius difference, a 0.25 mm bore gap.
- **Frame:** 3.2 mm plate (z 16.8 to 20) with a chamfer, two bars from the top hub to the end hubs, inside the links' inner reach as in the toy (0.7 mm radial gap to the links). Nothing fixed can cross the chain in the plate's layer, because the links wrap round the plate's edge up to z = 20. The ring and the armour plate therefore hang from a pedestal on the plate and a floor layer that passes over the links.

| Check | Result |
|---|---|
| Printed file (reloaded) | 68 closed shells = 2 x (frame + 3 sprockets + 30 links). Sliver fragments left by the STL's float32 rounding were removed, as in the Twitch build |
| Motion, ideal model | The chain was moved through one full link pitch in 24 steps with every sprocket turning with it. No overlap at any step |
| Tightest gaps | Sprocket to link 0.242, sprocket to frame 0.242 to 0.246, link to link 0.258, frame to link 0.70 mm. The toy's own values are about 0.25. The joint where the slack collects (one link pair) was 0.207 mm at its tightest |
| Size against the old tread x 1.5 | Length 133.0 vs 133.9, height 68.1 vs 67.9 |
| Rebuild | A second run into another folder gave `Jonny5_treads.stl` byte for byte. `Jonny5_tread_in_place.stl` was not compared |

## 6. Not verified, and risks

- **Nothing has been printed.** The motion check is a model with rigid parts and exact hinges: no friction, flex, print tolerance or slack in the hinges. The 0.25 mm gaps are the toy's, proven on the toy's own parts.
- **The ring's fit to the body is not checked.** I scaled the old ring (a socket, 19.4 mm bore, 8.3 mm deep at the old size). I did not find a round boss of matching size in the parts of `johnny5.stl` that I examined, so I could not confirm which body part goes into it or how it fits. Check this against the body part before printing the treads. If the body part's boss is a different size or depth, the ring's dimensions are constants at the top of `py_files/jonny5_tread.py`.
- **The ring is carried by a single post and the plate.** The weight of the robot, and any torque between body and tread, goes through the ring, its 2 mm floor layer, a 14.7 mm radius pedestal, the plate and the top post. The old tread was solid. This is an estimate, not a calculation or a test.
- **The outer side is open.** The flat outer wall is gone. A flat cover plate over the post ends would restore the look, but it would have to be a separate part glued to the posts, and it has not been made.
- **The tread is about 4 mm wider on the outside** than the old one x 1.5, because the ring stands on a floor layer clear of the links.
- **All three sprockets are new** (8, 12 and 8 teeth), using the toy's 9-tooth tooth shape moved to other radii, tested only by the model. If a chain skips or binds on a print, look there first. The 8-tooth hubs make the chain speed vary a little more than the toy's 9-tooth ones.
- **The big sprockets' bore walls are thin** (about 1.3 mm at the flange recesses, the same as in the Twitch tread), printed standing up.
- **The tread has about 86 cm3 of solid material** each (before infill settings), so it is heavy for a robot of this size. The stress on the posts and pedestal was not calculated.
- **Armour plate and ring are not tested against the rest of Jonny5.** Neither the fender nor the open outer side was checked for clearance to anything else.
- **Licence.** The links, sprocket tooth and post profile are the "Tread Fidget Toy Redesign v18" model's geometry. Check its licence before sharing.

## 7. Regenerating

```
pip install numpy trimesh networkx manifold3d matplotlib
python py_files/jonny5_tread.py --preview      # about 1.5 minutes, writes TwitchBuild/Jonny5/
python py_files/jonny5_tread.py --no-motion    # skip the motion check
```

`--links` changes the link count (default 30; each link changes the hub spacing by about 5 mm). The design numbers (teeth, ring, armour plate, floor layer) are constants at the top of `py_files/jonny5_tread.py`.
