// sub_element110.scad — shared assembly for element110 robot-silhouette tile variants
// Requires caller to define: plate_colors (6-slot frame color array),
// label_num (digit painted at the tile center)
// Units: inches
//
// Silhouette is the underside of the robot: round body, three wheels, and a
// front kicker. Front of the robot is +Y (up on the tile). The silhouette and
// label sit in the top pattern_h-thick slice of the plate, like gear() in
// sub_innergears.scad.

include <sub_base_plate.scad>

robot_color = "black";
fill_color  = "lightgray";
outline_w   = 0.07;

cx = plate_w / 2;
cy = plate_d / 2;

body_r = 1.2; //0.95;

// wheels: tangent to the body, centered on its edge so they poke out slightly
wheel_angles = [30, 150, 270];
wheel_r      = 1.1; //0.97;    // center distance from tile center
wheel_t      = 0.28;    // radial thickness
wheel_l      = 0.62;    // length along the tangent

// front kicker: bar from inside the body out past the rim
kick_w  = 0.65;
kick_y2 = 1.30; //1.05;   // y of the two front corners
kick_dip = 0.06;  // depth of the concave front arc at its center

// front inner corner of the right front wheel (left one is its mirror)
fw_a  = wheel_angles[0];
fw_x  = (wheel_r - wheel_t / 2) * cos(fw_a) - (wheel_l / 2) * sin(fw_a);
fw_y  = (wheel_r - wheel_t / 2) * sin(fw_a) + (wheel_l / 2) * cos(fw_a);

// circle through both kicker corners, dipping kick_dip below them at center
kick_arc_r = ((kick_w / 2) * (kick_w / 2) + kick_dip * kick_dip) / (2 * kick_dip);

// ── Silhouette ────────────────────────────────────────────────────────────────

module robot_2d() {
    circle(r = body_r, $fn = 160);
    for (a = wheel_angles)
        rotate([0, 0, a])
        translate([wheel_r, 0])
        square([wheel_t, wheel_l], center = true);
    difference() {
        polygon([[0, 0], [fw_x, fw_y], [kick_w / 2, kick_y2],
                 [-kick_w / 2, kick_y2], [-fw_x, fw_y]]);
        translate([0, kick_y2 - kick_dip + kick_arc_r])
            circle(r = kick_arc_r, $fn = 120);
    }
}

module robot_outline_2d() {
    difference() {
        robot_2d();
        offset(delta = -outline_w) robot_2d();
    }
}

module robot_holes() {
    translate([cx, cy, plate_h - pattern_h - 0.001])
    linear_extrude(pattern_h + 2)
    robot_2d();
}

module robot(c) {
    color(c)
    translate([cx, cy, plate_h - pattern_h])
    linear_extrude(pattern_h)
    robot_outline_2d();
    color(fill_color)
    translate([cx, cy, plate_h - pattern_h])
    linear_extrude(pattern_h)
    offset(delta = -outline_w + 0.001) robot_2d();
}

// ── Label hole → label ────────────────────────────────────────────────────────

module label_holes(num) {
    translate([cx, cy, plate_h - pattern_h - 0.001])
    linear_extrude(pattern_h + 0.002)
    text(str(num), size = 1.1, halign = "center", valign = "center",
         font = "Liberation Sans:style=Bold");
}

module label(num, clr) {
    color(clr)
    translate([cx, cy, plate_h - pattern_h])
    linear_extrude(pattern_h)
    text(str(num), size = 1.1, halign = "center", valign = "center",
         font = "Liberation Sans:style=Bold");
}

// ── Assembly ──────────────────────────────────────────────────────────────────
// Each level: difference() cuts the holes INTO the running assembly,
//             union() then adds the feature that fills those holes.

union() {                                           // step 3: add label
    difference() {
        union() {                                   // step 2: add robot silhouette
            difference() {
                plate(plate_colors);                // step 1: plate (frame + rivets)
                robot_holes();
            }
            robot(robot_color);
        }
        label_holes(label_num);
    }
    label(label_num, "green");
}
