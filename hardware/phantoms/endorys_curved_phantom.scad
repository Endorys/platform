// ENDORYS Platform — Parametric Curved Tissue-Mimicking Phantom Mold & 6-Element Cradle
// License: CERN-OHL-P-2.0 / CC-BY-4.0 (Open Hardware Reference Fixture)
// Patent Pending: Indian Patent Application No. 202641134091

part = "mold";        // "mold" or "cradle"
radius_mm = 60;       // Curvature radius: 35, 60, or 90 mm
width_mm = 70;        // Mold width (X)
depth_mm = 60;        // Phantom thickness (Y)
length_mm = 80;       // Extrusion length (Z)
wall_mm = 3.0;        // Watertight mold wall thickness
num_elements = 6;     // 6-element conformal array
elem_dia_mm = 20.5;   // Clearance pocket for 20 mm 1.7 MHz piezo discs

module curved_phantom_mold() {
    difference() {
        // Outer watertight shell
        cube([width_mm + 2*wall_mm, depth_mm + wall_mm, length_mm], center = true);
        // Inner cavity shifted up by wall_mm
        translate([0, wall_mm/2 + 0.1, 0])
            cube([width_mm, depth_mm, length_mm + 2], center = true);
        // Nylon monofilament target alignment holes (0.8 mm) at 20 mm & 40 mm depth
        for (d_off = [10, -10]) {
            translate([0, d_off, 0])
                rotate([0, 90, 0])
                cylinder(h = width_mm + 2*wall_mm + 4, r = 0.45, center = true, $fn = 24);
        }
    }
    // Curved top surface plug (removable lid impression of radius R)
    translate([0, (depth_mm + wall_mm)/2 + 6, 0])
        intersection() {
            cube([width_mm, 14, length_mm], center = true);
            translate([0, radius_mm - 5, 0])
                cylinder(h = length_mm + 2, r = radius_mm, center = true, $fn = 120);
        }
}

module conformal_probe_cradle() {
    arc_deg = 52;
    step_deg = arc_deg / (num_elements - 1);
    start_deg = 90 - arc_deg / 2;
    difference() {
        // Curved saddle body matching radius_mm + 3.0 mm coupling strip standoff
        intersection() {
            difference() {
                cylinder(h = 26, r = radius_mm + 11, center = true, $fn = 120);
                cylinder(h = 28, r = radius_mm + 3.0, center = true, $fn = 120);
            }
            translate([0, radius_mm, 0])
                cube([width_mm + 10, radius_mm, 30], center = true);
        }
        // 6 radial pockets for 20 mm 1.7 MHz piezo discs
        for (i = [0 : num_elements - 1]) {
            ang = start_deg + i * step_deg;
            rotate([0, 0, ang - 90])
                translate([0, radius_mm + 6.5, 0])
                rotate([90, 0, 0])
                cylinder(h = 9, r = elem_dia_mm / 2, center = true, $fn = 48);
        }
    }
}

if (part == "mold") {
    curved_phantom_mold();
} else {
    conformal_probe_cradle();
}