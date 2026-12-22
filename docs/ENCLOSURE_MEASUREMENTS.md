# SoilSense Enclosure Hardware Measurements and Clearances

All ruler measurements below were read in **millimeters (`mm`)** (`10 mm = 1 cm`) and **rounded up** to the nearest whole millimeter.
Every dimension is measured to the highest point of each module without screws or locks.

## Clearance Gap Rule (`+2.0 mm` Per Side for Rounded-Up Readings)

Use **`+2.0 mm` per side (`+4.0 mm` total)** for internal bays (instead of `2 cm` / `20 mm`, which would make parts rattle and exceed a `220 x 220 mm` print bed).
That absorbs ruler error plus paid-shop FDM print shrinkage while keeping every board easy to drop in.

| Fit Type | Clearance Added | Why |
| :--- | :--- | :--- |
| Internal component bays (X and Y) | `+2.0 mm` per side (`+4.0 mm` total) | Guaranteed drop-in fit with paid-shop FDM print shrinkage |
| Vertical headroom (Z) | `+5.0 mm` above tallest wire/plug | Lets DuPont wires bend smoothly without stressing pins |
| Lid button body pockets | `+0.3 mm` per side (`13.6 x 12.6 mm`) | Snug seat so the rounded-up `13 x 12 mm` switch stays centered |
| Lid OLED PCB cradle | `+1.0 mm` per side (`30.0 x 30.0 mm`) | Easy drop-in fit for the rounded-up `28 x 28 mm` blue PCB |
| Lid-to-base alignment lip | `+0.35 mm` per side | Clean close without binding on a shop FDM printer |
| Printed `M5.5 x 1.5 mm` corner screws | `+0.35 mm` radial clearance | Smooth hand-tightening in PETG |
| Printed OLED door hinge pin (`1.70 mm`) | `+0.30 mm` radial (`2.30 mm` bore) | Compensates for horizontal hole sag on FDM printers |

## Measured Hardware Dimensions (`L x W x H` in `mm`)

| Component | Measured `L x W x H` (`mm`) | Equivalent (`cm`) | Target Bay / Cutout (`mm`) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Breadboard (bare) | `165 x 55 x 10` | `16.5 x 5.5 x 1.0` | `169 x 59` min (`192 x 64` bay) | With resistors: `10` to `15 mm` tall |
| Breadboard + M-to-M DuPont plugs | `165 x 55 x 30+` | `16.5 x 5.5 x 3.0+` | `37` inner height | DuPont plug alone is `15 mm` tall (`10 + 15 + wire bend`) |
| 3-slot 18650 battery holder | `80 x 60 x 22` | `8.0 x 6.0 x 2.2` | `84 x 64` min (`97 x 70` bay) | Holds 2x `18650` cells (`64 x 18 x 18 mm` each) |
| Solar power manager | `45 x 40 x 11` | `4.5 x 4.0 x 1.1` | `49 x 44` min (`97 x 56` bay) | Compact board, leaves room for terminals and plugs |
| pH meter module (SEN0161) | `42 x 32 x 13` | `4.2 x 3.2 x 1.3` | `46 x 36` min | Plus BNC connector exiting bottom wall |
| TTL485-V2.0 module | `52 x 22 x 12` | `5.2 x 2.2 x 1.2` | `56 x 26` min | Larger than initial `42 x 16 mm` estimate |
| DS18B20 adapter module | `24 x 21 x 12` | `2.4 x 2.1 x 1.2` | `28 x 25` min | Mounted on breadboard (`E16` to `E18`) or loose in bay |
| 0.96" OLED raw module (PCB) | `28 x 28 x 3` | `2.8 x 2.8 x 0.3` | `30 x 30` lid cradle | Mounted on lid underside with 4-pin solder relief |
| 0.96" OLED screen glass | `27 x 19 x 2` | `2.7 x 1.9 x 0.2` | `25.5 x 17.5` window | Keeps raw PCB edges hidden behind lid bezel |
| Button switch (body only) | `13 x 12 x 7` | `1.3 x 1.2 x 0.7` | `13.6 x 12.6` pocket | Pin length `4 mm`, pins at `2` to `4 mm` and `6` to `8 mm` |
| Button switch (complete with cap) | `14 x 14 x 12` | `1.4 x 1.4 x 1.2` | Open above pocket | Cap sits cleanly above the recessed `1.0 mm` pocket floor |
| Solar panel | `--` (not on hand yet) | `--` | TBD | Measure `L x W x H` and wire exit before printing lid |
| microSD card module | `--` (not on hand yet) | `--` | Reserve `50 x 28 x 14` | Standard 5V Catalex board is `42 x 24 mm` (`~48 mm` with pins) |
| microSD card | `--` (not on hand yet) | `--` | `16 x 4.5` side slot | Standard microSD card is `15 x 11 x 1 mm` |

## Key Enclosure Updates Required Before Printing

1. **Raise the breadboard bay height to `38 mm` inside (`41 mm` base wall):** your breadboard with `15 mm` M-to-M DuPont connectors reaches `30+ mm`, which would not fit under the old `19 mm` low left deck. Because the breadboard bay (`38 mm`) is actually taller than the battery bay (`27 mm`), use a clean uniform-height enclosure (`~41 mm` base + `2.5 mm` lid = `43.5 mm` tall) or step the right side lower instead.
2. **Widen the right bay for the `80 mm` battery holder:** expand the right bay from `79.5 mm` to `84 mm` wide so the `80 x 60 mm` holder drops in cleanly (`+2 mm` per side).
3. **Expand bottom-right bay for the `52 x 22 mm` TTL485 and `42 x 32 mm` pH board:** keep `56 x 26 mm` and `46 x 36 mm` clear footprints plus a reserved `50 x 28 mm` slot for the upcoming microSD module.
4. **Resize the lid button pockets to `13.6 x 12.6 mm` (`1.0 mm` floor):** matches your `13 x 12 mm` switch body with `4 mm` pins (`3 mm` protruding underneath) and slotted pin holes covering `2` to `4 mm` and `6` to `8 mm` across the width.
5. **Resize the lid OLED cradle to `30 x 30 mm` with a `25.5 x 17.5 mm` viewing window:** matches your `28 x 28 x 3 mm` PCB and `27 x 19 mm` glass, keeping the hinged `OLED SHIELD` sun cover on top.
6. **Remove the ugly external front cable clamps:** keep the exterior 100% flush and smooth, using hidden internal cable-grip posts and floor zip-tie loops inside the bottom wall for 2-meter cable strain relief (reducing screws from 8 down to 4 corner lid screws).
