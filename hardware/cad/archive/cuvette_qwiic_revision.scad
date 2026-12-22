// All dimensions in mm. Original optical centre retained.
// Original face lies at Z=-0.2; positive Y is toward the top.
$fn=96;
difference(){
 union(){
  import("Cuvette House .stl",convexity=10);
  // Fill original screw apertures within mounting flange.
  for(x=[-7.5,7.5]) translate([x,6.5,-0.2]) cylinder(h=4,r=1.38);
  // Close old slit, overlapping existing wall; then recut.
  translate([-5.1,-1.8,-0.2]) cube([10.2,3.7,4.6]);
 }
 translate([-3.55,0.05-2.28,-0.4]) cube([7.10,4.56,5.7]);
 // Pilot clearance holes through flange, not through full cuvette wall.
 for(x=[-6.75,6.75]) translate([x,0.98,-0.4]) cylinder(h=4.25,d=2.7);
 // Qwiic connector recess, centred horizontally under optical slit.
 // Assumptions: 6.12 mm width, 4.75 mm height, 3.5 mm protrusion.
 // PCB top inferred from slit top (2.33) + 1.29 mm.
 pcb_top = 2.33 + 1.29;
 connector_top = pcb_top - 6.61;
 clearance = 0.25; // per side
 pocket_width = 6.12 + 2*clearance;
 pocket_height = 4.75 + 2*clearance;
 pocket_depth = 3.5 + 0.25;
 translate([-pocket_width/2, connector_top-4.75-clearance, -0.4])
     cube([pocket_width,pocket_height,pocket_depth+0.2]);
}
