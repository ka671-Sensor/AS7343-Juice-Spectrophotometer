// Box body revision - millimetres
// Original STL: X width, Y height, Z length.
// Keep original STL in the same directory.
extra_height = 15;
wire_width = 25;
wire_height = 15;
wire_center_y = -21;
eps = 0.15;

difference() {
    union() {
        import("Box body.stl", convexity=10);
        // Extend the open rim, preserving its 2 mm wall and footprint.
        if (extra_height > 0)
            translate([-25, 32-eps, -40])
                difference() {
                    cube([50, extra_height+eps, 80]);
                    translate([2,-eps,2])
                        cube([46, extra_height+3*eps,76]);
                }
    }
    // Enlarge original rectangular side-wall cable opening.
    // Extend inward enough to cut through the 2 mm wall.
    translate([-wire_width/2,wire_center_y-wire_height/2,-40-eps])
        cube([wire_width,wire_height,2+2*eps]);
}
