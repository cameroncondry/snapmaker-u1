# U1 bridge calibration and phone timelapse

## First print

Use the U1 0.4 mm profile and a known spool of Inland PLA+ or Bambu PETG Basic. Record the actual material, brand, nozzle, layer height and preset. The Discord demonstration used eSun HIPS. Its PLA button supplies grid parameters and does not identify the loaded material.

In unlucio's Bridging test dialog, use the values on the first generated plate: bridge flow ratios 1.1, 1.3 and 1.5, bridge densities 94%, 98%, 102%, 106% and 110%, and bridge speed 20 mm/s. The earlier dialog shows a different range. For our baseline select external bridges, Not walled and Full first layer. The video shows a 0.20 mm layer and first layer. This gives 3 flow values × 5 densities. Inspect the generated labels and the slice preview before printing. Keep alternative internal-bridge and ironing tests for another run. Save the project and check exported G-code for SET_PRINT_STATS_INFO with changing layer numbers.

For Mauker's phone test, connect the shutter box to the U1, confirm Box found, pair the phone with the displayed Layer shutter Bluetooth device, select the phone output and open the Camera app. Tap Test shot and check for an actual new photo. Set capture to every layer and turn Take pictures on. Leave parking off for the baseline bridge print so an added pause cannot affect the comparison. Record whether a final extra shot was enabled. [Setup and parking guide](https://github.com/Mauker1/Layer_Intervalometer/blob/main/GUIDE.md)

## Findings log

| Question | Observed | Follow-up |
| --- | --- | --- |
| Can the Mac run the modified Orca? | Downloaded archive identifies as 2.6.0-dev arm64. Gatekeeper and strict codesign verification both report missing signed resources. Custom build has not been launched. | Obtain a valid build and compare its checksum with one supplied by the author. Then generate and slice the grid in that build. |
| Are the presets portable? | 14 filament, 6 process and 2 machine presets copied. Generic PETG/PLA now inherit from the custom build's U1 0.4 mm profiles. Sunlu excluded. | Verify U1 preset selection, bed temperatures, four tools, start/end G-code and printer connection in the running build. |
| Is Layer Intervalometer installed now? | U1 Moonraker reported standby. The documented page and health paths on the printer's default HTTP port returned generic HTML. Current service/version and hardware presence are unconfirmed. | Check Layer Intervalometer in the Bespok3d app. If absent, install from its Testing channel. |
| Does the phone capture each layer? | Pending a test shot and first print. | Record requested/sent/missed counts, actual photos, extra final shot, print outcome and a photograph of the labeled bridge grid. |
| Can parking improve the built-in timelapse? | Owner reports ordinary built-in timelapse already works. The guide documents parked external shots. Stock-camera shutter synchronization has not been demonstrated. | Report this as a requested workflow to Mauker. Compare the native footage with and without parking on a separate print if a supported method is identified. |

For unlucio, retain a photo of the bridge undersides with the labels readable, material brand/type, winning flow and density, and any failed cells. For Mauker, retain phone model, shutter-box/plugin versions, actual frame count and whether the nozzle was in frame. Record results here before sharing.
