#!/usr/bin/env bash
# Offline check of printer.cfg / printer_200.cfg: builds the STM32G0B1 (SKR Mini E3 V3) firmware
# dictionary and runs Klipper in batch mode against klipper/test/smoke.gcode. No printer needed.
# Needs: git, make, arm-none-eabi-gcc, python3 (venv). Usage: run_klippy_check.sh [KLIPPER_DIR]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; cfgdir="$here/.."
kdir="${1:-${KLIPPER_DIR:-/tmp/klipper-check/klipper}}"
work="$(mktemp -d)"
[[ -d "$kdir" ]] || { mkdir -p "$(dirname "$kdir")"; git clone --depth 1 https://github.com/Klipper3d/klipper.git "$kdir"; }
( cd "$kdir"
  [[ -f out/klipper.dict ]] || { cp test/configs/stm32g0b1.config .config; make olddefconfig >/dev/null; make -j"$(nproc)" >/dev/null; } )
python3 -m venv "$work/venv" && "$work/venv/bin/pip" -q install cffi greenlet jinja2 pyserial numpy
fail=0
# variant name : max reachable X Y Z
for v in "printer.cfg 300 290 295" "printer_200.cfg 200 190 215"; do
  set -- $v
  cp "$cfgdir"/*.cfg "$work"/
  sed -i "s#/dev/klipper-mcu#/tmp/mcu#; s#/srv/printer_data/gcodes#/tmp#" "$work/$1"
  # stand-in for the printer's SAVE_CONFIG block (z_offset is not in the repo file on purpose)
  printf '\n#*# <---------------------- SAVE_CONFIG ---------------------->\n#*# DO NOT EDIT THIS BLOCK OR BELOW. The contents are auto-generated.\n#*#\n#*# [probe]\n#*# z_offset = 1.5\n' >> "$work/$1"
  sed "s/{MAXX}/$2/; s/{MAXY}/$3/; s/{MAXZ}/$4/" "$here/smoke.gcode" > "$work/smoke.gcode"
  log="$work/$1.log"
  ( cd "$kdir" && timeout 300 "$work/venv/bin/python" klippy/klippy.py "$work/$1" -i "$work/smoke.gcode" \
      -o /dev/null -d out/klipper.dict -l "$log" >/dev/null 2>&1 ) || true
  if grep -n -E "Config error|Traceback \(most|Move out of range|Unknown command|Error evaluating|must be specified" "$log" | grep -v "FileNotFoundError" ; then
    echo "FAIL $1 (see $log)"; fail=1
  else echo "OK   $1"; fi
done
exit $fail
