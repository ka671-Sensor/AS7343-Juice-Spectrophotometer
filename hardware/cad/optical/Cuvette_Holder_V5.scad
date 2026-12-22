// V5: extend bottom for jumper connectors, all dimensions mm.
$fn=96;
extra_height=15;
eps=0.15;
base_y=-28;
pcb_width=19.03;
pcb_top=2.33+1.29;
connector_start=14.32;
connector_end=18.67;
connector_top_offset=6.61;
connector_width=connector_end-connector_start;
connector_height=6.12;
connector_depth=3.50;
clearance=0.25;
pocket_x=pcb_width/2-connector_end-clearance;
pocket_y=pcb_top-connector_top_offset-connector_height-clearance;
pocket_width=connector_width+2*clearance;
pocket_height=connector_height+2*clearance;
pocket_depth=connector_depth+clearance;
module original_holder(){import("Cuvette House .stl",convexity=10);}
module revised_holder(){
 difference(){
  union(){
   original_holder();
   for(x=[-7.5,7.5]) translate([x,6.5,-0.2]) cylinder(h=4,r=1.38);
   translate([-5.1,-1.8,-0.2]) cube([10.2,3.7,4.6]);
  }
  translate([-3.55,0.05-2.28,-0.4]) cube([7.10,4.56,5.7]);
  for(x=[-6.75,6.75]) translate([x,0.98,-0.4]) cylinder(h=4.25,d=2.7);
  translate([pocket_x,pocket_y,-0.4]) cube([pocket_width,pocket_height,pocket_depth+0.2]);
 }
}
union(){
 revised_holder();
 // Extend the actual bottom cross-section, including its existing holes.
 // +Y is up; rotate the extrusion to extend towards -Y.
 if(extra_height>0)
  translate([0,base_y+eps,0]) rotate([90,0,0])
   linear_extrude(height=extra_height+eps,convexity=10)
    projection(cut=true) rotate([-90,0,0])
     translate([0,-(base_y+eps),0]) original_holder();
}
