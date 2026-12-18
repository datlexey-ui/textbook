// Remix of kennetek/gridfinity-rebuilt-openscad (MIT) @910e22d:
// 2x1 Gridfinity bin with 5 SD + 8 microSD card slots instead of open compartments.
// Render: OPENSCADPATH=<gridfinity repo> openscad --backend=manifold -o sd_card_bin.stl sd_card_bin.scad
include <src/core/standard.scad>
use <src/core/gridfinity-rebuilt-utility.scad>
use <src/core/gridfinity-rebuilt-holes.scad>
use <src/core/bin.scad>
use <src/core/cutouts.scad>
use <src/helpers/generic-helpers.scad>
use <src/helpers/grid.scad>
use <src/helpers/grid_element.scad>

$fa = 4; $fs = 0.25;
gridz = 4;                 // 7 mm units
sd   = [2.8, 25.0, 18];    // slot t, w, depth (full-size SD 32x24x2.1)
usd  = [1.6, 12.0, 10];    // microSD 15x11x1.0
n_sd = 5;  p_sd = 6.5;     // count, pitch
n_usd = 8; p_usd = 4.2;

bin1 = new_bin(grid_size=[2, 1], height_mm=height(gridz, 0, false),
               hole_options=bundle_hole_options(refined_hole=false, magnet_hole=true, crush_ribs=true,
                                                chamfer=true, supportless=true));
module slots(s, n, p, xc)
    for (i = [0:n-1]) translate([xc + (i - (n-1)/2) * p - s[0]/2, -s[1]/2, -s[2]]) cube([s[0], s[1], s[2] + 1]);

bin_render(bin1) bin_translate(bin1, [1, 0.5]) {
    slots(sd,  n_sd,  p_sd,  -21);
    slots(usd, n_usd, p_usd,  21);
}
