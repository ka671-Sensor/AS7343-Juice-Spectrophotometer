// Modular spectrophotometer enclosure, mm. Set part and F6/export.
// CAD derived from V8 chamber footprint, not a physical fit test.
part="display_panel"; // body, chamber_lid, electronics_lid, display_panel, cuvette_insert, cuvette_cap, oled_test
$fn=48;
W=142; D=112; H=84.5; wall=2.5; floor_t=3; lid_t=3; split=65; seam=0.4;
chamber_w=50; chamber_d=80.53; chamber_h=78.5;
ch_x=7.5; ch_y=10;
bb_w=56.37; bb_d=82.58; bb_x=75.5; bb_y=11;
fit=0.65; rail=2; rail_h=6;
// Optical holder V5 cavity centre mapped from original STL to box V8.
cuv_x=ch_x+chamber_w/2; cuv_y=ch_y+chamber_d/2-10.79;
access=32; cuv_hole=15; insert_size=38; cap_clear=0.65; cap_h=28;
// Replacement 0.96-inch I2C OLED, user measurements (mm).
// Assumes hole spacing is centre-to-centre and screen is centred on the hole pattern.
// Window allowance: 0.20 mm per side; M2 clearance slots: 2.6 x 3.6 mm.
oled_win_w=25.24; oled_win_h=14.4; oled_pitch_x=22.6; oled_pitch_y=25.6; oled_slot_travel=1; oled_hole=2.6;
// Cut only through the sloping roof, not into the rear flange.
oled_cut_depth=5; oled_cut_start=-4;
angle=25; panel_d=50; wedge_y=8; wedge_len=34; panel_x=split+seam/2; panel_w=W-panel_x; slope=tan(angle);
// Body screw posts: blind pilot holes; use short M3 plastic self-tapping screws.
left_pts=[[5.5,5.5],[59.5,5.5],[5.5,106.5],[59.5,106.5]];
right_front_pts=[[71,4.5],[136.5,4.5],[71,46.5],[136.5,46.5]];
right_rear_pts=[[71,55.5],[136.5,55.5],[71,106.5],[136.5,106.5]];
pts=concat(left_pts,right_front_pts,right_rear_pts);
module corner_tray(x,y,w,d,h){
 // 0.65 mm clearance per side. Short corners leave cables free.
 for(sx=[-1,1],sy=[-1,1]){
  px=sx<0?x-fit-rail:x+w+fit;
  py=sy<0?y-fit-rail:y+d+fit;
  translate([px,sy<0?py:py-8,floor_t-0.1]) cube([rail,rail+8,h+0.1]);
  translate([sx<0?px:px-8,py,floor_t-0.1]) cube([rail+8,rail,h+0.1]);
 }
}
module body(){
 difference(){
  union(){
   difference(){cube([W,D,H]); translate([wall,wall,floor_t]) cube([W-2*wall,D-2*wall,H]);}
   corner_tray(ch_x,ch_y,chamber_w,chamber_d,rail_h);
   corner_tray(bb_x,bb_y,bb_w,bb_d,4);
   // Low divider, open at ends for six sensor/LED leads.
   translate([63.3,20,floor_t-0.1]) cube([2,59,13.1]);
   // Full-height narrow posts avoid component footprints.
   for(p=pts) translate([p[0],p[1],floor_t-0.1]) cylinder(d=6.5,h=H-floor_t+0.1);
   // Two raised cable tie anchors (feed tie through slot).
   for(x=[56,84]) translate([x,97,floor_t-0.1]) difference(){cube([10,6,5.1]);translate([-0.1,1.5,1.6])cube([10.2,3,2]);}
  }
  for(p=pts) translate([p[0],p[1],H-10]) cylinder(d=2.6,h=10.2);
  // Rear USB cable opening, provisional; check plug position.
  translate([bb_x+bb_w/2-10,D-wall-0.2,9]) cube([20,wall+0.4,21]);
 }
}
module screw_clear(positions){for(p=positions)translate([p[0],p[1],-0.1])cylinder(d=3.4,h=lid_t+0.2);}
module chamber_lid(){
 difference(){cube([split-seam/2,D,lid_t]);screw_clear(left_pts);
 translate([cuv_x-access/2,cuv_y-access/2,-0.1])cube([access,access,lid_t+0.2]);}
}
module electronics_lid(){
 difference(){translate([panel_x,panel_d+seam/2,0])cube([W-panel_x,D-panel_d-seam/2,lid_t]);screw_clear(right_rear_pts);}
}
// The sloped OLED panel is a hollow wedge with flat screw flanges.
module wedge_prism(x0,w,y0,len,base,top){
 translate([x0,y0,0]) rotate([90,0,90]) linear_extrude(height=w)
 polygon([[0,base],[len,base],[len,top+len*slope],[0,top]]);
}
module oled_cut(){
 translate([-oled_win_w/2,-oled_win_h/2,oled_cut_start])cube([oled_win_w,oled_win_h,oled_cut_depth]);
 for(x=[-oled_pitch_x/2,oled_pitch_x/2],y=[-oled_pitch_y/2,oled_pitch_y/2])
 hull(){for(dy=[-oled_slot_travel/2,oled_slot_travel/2])translate([x,y+dy,oled_cut_start])cylinder(d=oled_hole,h=oled_cut_depth);}
}
module oled_transform(){
 translate([panel_x+panel_w/2,wedge_y+wedge_len/2,3+wedge_len/2*slope]) rotate([angle,0,0]) children();
}
module display_assembled(){
 difference(){
 union(){
  translate([panel_x,0,0])cube([panel_w,wedge_y+0.2,lid_t]);
  translate([panel_x,wedge_y+wedge_len-0.2,0])cube([panel_w,panel_d-wedge_y-wedge_len+0.2,lid_t]);
  difference(){
   wedge_prism(panel_x,panel_w,wedge_y,wedge_len,0,3);
   // Hollow underside; roof thickness ~2.7 mm normal to face.
   wedge_prism(panel_x+2.5,panel_w-5,wedge_y+0.8,wedge_len-1.6,-0.15,0.35);
  }
 }
 oled_transform()oled_cut();
 screw_clear(right_front_pts);
 }
}
module cuvette_insert(){
 difference(){union(){cube([insert_size,insert_size,2.5]); translate([(insert_size-access+2*cap_clear)/2,(insert_size-access+2*cap_clear)/2,2.4])cube([access-2*cap_clear,access-2*cap_clear,2.8]);}
 translate([(insert_size-cuv_hole)/2,(insert_size-cuv_hole)/2,-0.1])cube([cuv_hole,cuv_hole,5.5]);}
}
module cuvette_cap(){
 // Print closed end down; invert over reducer on assembly.
 cap_w=insert_size+2*cap_clear+4;
 difference(){cube([cap_w,cap_w,cap_h]);translate([2,2,2])cube([cap_w-4,cap_w-4,cap_h]);}
}
module oled_test(){difference(){translate([-19,-18,0])cube([38,36,2.7]);translate([0,0,2.7])oled_cut();}}
if(part=="body")body();
if(part=="chamber_lid")chamber_lid();
if(part=="electronics_lid")translate([-panel_x,-panel_d-seam/2,0])electronics_lid();
// Print with flat base down; use supports beneath angled roof as necessary.
if(part=="display_panel")translate([-panel_x,0,0])display_assembled();
// Insert prints flange down; flip for installation.
if(part=="cuvette_insert")cuvette_insert();
if(part=="cuvette_cap")cuvette_cap();
if(part=="oled_test")translate([19,18,0])oled_test();
