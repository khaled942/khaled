// غطا هواية تكييف دائرية - Senova X25 (تصميم قابل للتعديل)
// Parametric round AC-vent dust cap. Open in OpenSCAD, edit the numbers, F6, then export STL.
// Print orientation: as modelled (smooth face down on the bed, clips up). No supports.

/* [المقاسات - Measure your vent!] */
// القطر الداخلي للحلقة الحمرا (مم) - inner diameter of the red ring
vent_inner_d = 70;
// القطر الخارجي للحلقة الحمرا (مم) - outer diameter of the red ring
ring_outer_d = 85;
// العمق المتاح جوه الحلقة قبل الريش (مم) - free depth before the vanes
plug_h = 6;

/* [Fit] */
// خلوص الكلبسات (مم) - gap between clips and ring wall
clearance = 0.3;
// بروز السن اللي بيمسك (مم) - grip bump that snaps against the wall
bump = 0.6;
// عدد الكلبسات - number of clip fingers
fingers = 8;
// تخانة الكلبس (مم) - clip wall thickness
wall = 1.6;

/* [الغطا - Cap] */
// تخانة الغطا (مم)
cap_t = 2.4;
// قد إيه الغطا يغطي بعد الحلقة (مم)
cap_overlap = 1.5;
// لسان صغير للشد
pull_tab = true;

$fn = 128;
Ri = vent_inner_d / 2;
Rc = ring_outer_d / 2 + cap_overlap;
Rp = Ri - clearance;          // clip outer radius
slot_w = 2.5;
ch = 0.8;                    // chamfer on visible edge

module cap() {
    // visible face is on the bed (z=0) and gets a small chamfer
    cylinder(h = ch, r1 = Rc - ch, r2 = Rc);
    translate([0, 0, ch]) cylinder(h = cap_t - ch, r = Rc);
    if (pull_tab)
        hull() {
            translate([Rc - 2, 0, 0]) cylinder(h = cap_t, r = 6);
            translate([Rc + 5, 0, 0]) cylinder(h = cap_t, r = 6);
        }
}

module clips() {
    z0 = cap_t;
    bz = z0 + plug_h - 1.5;   // grip bump height
    difference() {
        union() {
            translate([0, 0, z0]) cylinder(h = plug_h - 3, r = Rp);
            translate([0, 0, z0 + plug_h - 3]) cylinder(h = 1.5, r1 = Rp, r2 = Ri + bump);
            translate([0, 0, bz]) cylinder(h = 1.5, r1 = Ri + bump, r2 = Rp - 0.4);
        }
        translate([0, 0, z0 - 0.01]) cylinder(h = plug_h + 1, r = Rp - wall);
        for (i = [0 : fingers - 1])
            rotate([0, 0, i * 360 / fingers + 360 / fingers / 2])
                translate([0, -slot_w / 2, z0 + 1.5]) cube([Ri + 5, slot_w, plug_h]);
    }
}

cap();
clips();
