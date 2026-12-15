#!/bin/bash
# Slice the Z holder plates (batches 8-10) for the 300 and 200 builds, as shipped on 2026-12-15. The STLs are already in print orientation (the bed holder is stored upside down).
# usage: ORCA=/path/to/OrcaSlicer cad/slicing/slice_all.sh [OUT_DIR]   (needs xvfb-run, python3 with trimesh + numpy)
# Then check each plate:  python3 cad/slicing/check_plate.py OUT_DIR/*/*.3mf && python3 cad/slicing/check_widths.py OUT_DIR/*/*.3mf
set -e
D=$(cd "$(dirname "$0")" && pwd); R=$(cd "$D/../.." && pwd)
A=$R/stl/z_axis
S="python3 $D/slice_plate.py"; O=${1:-$R/build/plates}
mkdir -p $O/300 $O/200
s() { echo "== $1"; "${@:2}" 2>&1 | grep -E "time:|FAILED" ; }
ARR=0 BRIM=8 s b08-300 $S $O/300/batch08_z_bed_holder_PRINT_x2.gcode.3mf 40% tree $A/z_bed_holder.stl
ARR=0 BRIM=8 s b08-200 $S $O/200/batch08_z_bed_holder_PRINT_x2.gcode.3mf 40% tree $A/z_bed_holder_200.stl
ARR=0 BRIM=0 s b09-300 $S $O/300/batch09_z_bottom_holder_PRINT_x2.gcode.3mf 40% none $A/z_bottom_holder.stl
ARR=0 BRIM=0 s b10-300 $S $O/300/batch10_z_top_holder_PRINT_x2.gcode.3mf 40% none $A/z_top_holder.stl
s b09-200 $S $O/200/batch09_z_bottom_holders.gcode.3mf 40% none $A/z_bottom_holder_200.stl $A/z_bottom_holder_200.stl
s b10-200 $S $O/200/batch10_z_top_holders.gcode.3mf 40% none $A/z_top_holder_200.stl $A/z_top_holder_200.stl
