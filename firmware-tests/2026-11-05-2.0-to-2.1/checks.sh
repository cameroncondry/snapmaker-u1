#!/bin/sh
cd /home/lava/klipper/klippy || exit 1

printf 'M1 — resonance tester: '
grep -c 'class SweepingVibrationsTestGenerator' extras/resonance_tester.py
printf 'M2 — firmware marker: '
grep -c 'lookup_names = \[chip_name\]' extras/resonance_tester.py
printf 'M3 — toolhead: '
grep -c 'def limit_next_junction_speed' toolhead.py
printf 'M4 — shaper calibrate: '
grep -c 'low_freqs = self.freq_bins < 2. \* MIN_FREQ' extras/shaper_calibrate.py

printf 'R1 — RFID reader: '
grep -c 'register_card_type_handler' extras/fm175xx_reader.py
printf 'R2 — filament detect: '
grep -c 'register_card_protocol_parser' extras/filament_detect.py
printf 'R3 — print task config: '
grep -c 'suppress_pressure_advance_reset' extras/print_task_config.py

printf '\nF1 — original files backed up by plugins, with dates\n'
find /userdata/bespok3d -path '*patches_orig*' -name '*.py' -exec ls -la {} \;

printf '\nF2 — Klipper extras in the overlay\n'
ls -la /oem/overlay/upper/home/lava/klipper/klippy/extras/
