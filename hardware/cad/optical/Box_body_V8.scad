// Spectrophotometer enclosure V8. Dimensions in mm.
// Use with original Box body(1).stl in same folder.
$fn=96;
extra_height=16; // 78.5 mm nominal total height
wire_width=20;
wire_height=15;
wire_center_y=-19.5; // spans -27 to -12, fully covers original opening
slot_travel=1.5; // total adjustment per mounting hole
slot_diameter=3.4;
eps=0.15;

// Rotate the finished part to sit on its base in the slicer.
translate([0,0,30.5]) rotate([90,0,0])
difference(){
    union(){
        import("Box body(1).stl",convexity=10);
        // Extend walls, retaining original footprint and wall thickness.
        if(extra_height>0)
            translate([-25,32-eps,-40])
                difference(){
                    cube([50,extra_height+eps,80]);
                    translate([2,-eps,2])
                        cube([46,extra_height+3*eps,76]);
                }
    }
    // Rear cable opening, retains original opening inside new cut.
    translate([-wire_width/2,wire_center_y-wire_height/2,-40-eps])
        cube([wire_width,wire_height,2+2*eps]);
    // Floor mounting slots, nominal centres 10 mm apart.
    for(z=[8,18]){
        hull(){
            for(dz=[-slot_travel/2,slot_travel/2])
                translate([0,-30.5-eps,z+dz])
                    rotate([-90,0,0])
                        cylinder(h=2.5+2*eps,d=slot_diameter);
        }
        // Elongate the existing underside countersink too.
        hull(){
            for(dz=[-slot_travel/2,slot_travel/2])
                translate([0,-30.5-eps,z+dz])
                    rotate([-90,0,0])
                        cylinder(h=2.0+eps,d1=7.3,d2=slot_diameter);
        }
    }
}
