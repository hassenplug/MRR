# MRR Print List

Items still to be printed. Tile counts come from [piece_count.md](piece_count.md); `TBD` means the number or design has not been decided yet.

## Water Elements

| Item | Element | SCAD | Qty | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| Water (still) | Element55 | `scad/element55.scad` | 10 | Not printed | Plain water texture tile |
| Straight water | Element56 | `scad/element56.scad` | 20 | Not printed | |
| Right water | Element57 | `scad/element57.scad` | 2 | Not printed | Curved arrow right |
| Left water | Element58 | `scad/element58.scad` | 2 | Not printed | Listed in piece_count as "Curved Arrow Round Pivot"; confirm it is the left turn |
| Water pit | TBD | none yet | TBD | Needs design | No water pit SCAD exists. Element40 is the regular Pit |

## Robots

STL files are in `robots/`; reference images are in `robots/images/`.

| # | Robot | STL | Main color | Accent colors | DB Color | DB color name | DB ColorFG | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hammerbot | `HammerBot.stl` | Purple | Dark brown (hammer handle), white (eyes), black (pupils) | `7B2FBE` | Purple | `FFFFFF` | Not printed |
| 2 | Hulk x90 | `hulk.stl` | Red | Dark gray (treads, exhausts), light gray (track wheels) | `008800` | Green | `FFFFFF` | Not printed |
| 3 | Smashbot | `Squash Bot.stl` | Yellow | Gray (legs), red (button) | `00E5FF` | Cyan | `000000` | Not printed |
| 4 | Spinbot | `Spin Bot.stl` | Navy blue | Gray (ring, drill), yellow (eyes) | `0000FF` | Blue | `FFFFFF` | Not printed |
| 5 | Trundlebot | `TrundleBot.stl` | Magenta | Black (wheels, treads), lavender (hubs), white (details), red (eye) | `FF69B4` | Hot pink | `000000` | Not printed |
| 6 | Twitch | `Twitch.stl` | Tan | Dark maroon (cables), yellow (eyes, wheels), black (treads) | `8B4513` | Saddle brown | `FFFFFF` | Not printed |
| 7 | Twonky | `Twonky.stl` | Orange | White (face panel), blue (dome), gray (feet) | `FFA500` | Orange | `000000` | Not printed |
| 8 | Zoombot | `Zoombot.stl` | Green | Dark brown (tires, engine), white (eyes) | `D81B1B` | Red | `FFFFFF` | Not printed |

Main and accent colors are read off the images in `robots/images/`. All bases are gray and are not listed as an accent. Trundlebot and Twitch have only rendered images, so their colors are approximate.

DB Color and DB ColorFG are the `Color` and `ColorFG` columns of the `RobotBodies` seed data in `Mega-Robo-Rally-SignalR/install/MRRDatabase.sql` (hex RGB). In the app, ColorFG is the text color shown on the body color. Color names are given for DB Color only.

## Phone Holders

| Item | Qty | Status | Notes |
| --- | --- | --- | --- |
| Phone holder | 6 | Needs design | No design file yet |

## Other Tiles (from piece_count.md "Need to Print")

SCAD column shows whether a source file exists in `scad/`. Quantities are the "Need to Print" values; "Have" is how many already exist.

| Element | Description | Have | Need | SCAD |
| --- | --- | --- | --- | --- |
| Element10 | Straight Arrow (Green) | 3 | 56 | yes |
| Element11 | Curved Arrow Right (Green) | 3 | 32 | yes |
| Element12 | Curved Arrow Left (Green) | 3 | 32 | yes |
| Element20 | Double Straight Arrow (Blue) | 3 | 24 | yes |
| Element21 | Curved Arrow Right (Blue) | 3 | 8 | yes |
| Element22 | Curved Arrow Left (Blue) | 3 | 8 | yes |
| Element31 | Gear, Green Arrows | 5 | 6 | yes |
| Element32 | Gear, Red Arrows | 5 | 6 | yes |
| Element34 | Electrical Hazard Panel | 0 | 8 | yes |
| Element40 | Pit | 0 | 8 | yes (`element40-u`) |
| Element59 | Water Vortex | 0 | 1 | no |
| Element61 | Lightning Burst | 0 | 2 | no |
| Element92 | Tool Kit | 0 | 5 | yes |
| Element110-1 to 110-8 | Start Squares | 0 | 1 each (8) | yes |
| Element120-A, B, C | Reboot Squares | 0 | 4 each (12) | yes |
| Element200 | Raised Wall | 0 | 16 | yes (`element200-u`) |

Element59 (Water Vortex) belongs with the water tiles above but has no SCAD yet.

## Possible Later Items

These have a Total in piece_count.md but no "Need to Print" value, and most are in `Images/Later/`.

- Element13, 14, 15: 4 each
- Element23a, 23b, 23c: 4 each
- Element25 (textured background): 8; Element26, 27, 28: 2 each; Element29: 1
- Element50x, 50x2, 50x3 (water variants): 4 each
- Element100-1 to 100-6 (flags): 1 each, already have 1 each
