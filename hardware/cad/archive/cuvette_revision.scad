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
}
