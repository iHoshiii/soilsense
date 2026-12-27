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
| Printed OLED hinge bolt (`M4.2 x 1.4 mm`) | `+0.30 mm` radial (`4.60 mm` pass bore) | Phillips head top + threaded lock into bottom knuckle so pin cannot slide out |

## Measured Hardware Dimensions (`L x W x H` in `mm`)

| Component | Measured `L x W x H` (`mm`) | Equivalent (`cm`) | Target Bay / Cutout (`mm`) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Breadboard (bare) | `165 x 55 x 10` | `16.5 x 5.5 x 1.0` | `169 x 59` min (`192 x 64` bay) | With resistors: `10` to `15 mm` tall |
| Breadboard (wired + temp + microSD) | `165 x 55 x 51` | `16.5 x 5.5 x 5.1` | `78` inner height (`81` base wall) | Clears `51 mm` wired breadboard + `24 mm` straight lid OLED/button DuPont plugs with `3+ mm` spare |
| 3-slot 18650 battery holder | `80 x 60 x 22` | `8.0 x 6.0 x 2.2` | `84 x 64` min (`107 x 70` bay) | Holds 2x `18650` cells (`64 x 18 x 18 mm` each) |
| Solar power manager (Waveshare D) | `45 x 40 x 10.1` | `4.5 x 4.0 x 1.0` | `49 x 44` min (`107 x 51` bay) | Cited datasheet matches user `45 x 40 x 11 mm` |
| pH meter module (SEN0161) | `42 x 32 x 13` | `4.2 x 3.2 x 1.3` | `46 x 36` min | Plus BNC connector exiting `16.0 mm` bottom port |
| TTL485-V2.0 module | `52 x 22 x 12` | `5.2 x 2.2 x 1.2` | `56 x 26` min | Placed on right bottom bay above `8.4 mm` NPK port |
| DS18B20 adapter module | `24 x 21 x 12` | `2.4 x 2.1 x 1.2` | `28 x 25` min | Mounted on breadboard (`E16` to `E18`) |
| 0.96" OLED raw module (PCB) | `28 x 28 x 3` | `2.8 x 2.8 x 0.3` | `30 x 30` lid cradle | Left lid strip with hinged `SCREEN COVER` sun cover |
| 0.96" OLED screen glass | `27 x 19 x 2` | `2.7 x 1.9 x 0.2` | `25.5 x 17.5` window | Keeps raw PCB edges hidden behind lid bezel |
| Button switch (body only) | `13 x 12 x 7` | `1.3 x 1.2 x 0.7` | `13.6 x 12.6` pocket | Stacked vertically on left lid strip (`SCAN` above `VIEW`) |
| Button switch (complete with cap) | `14 x 14 x 12` | `1.4 x 1.4 x 1.2` | Open above pocket | Cap sits cleanly above the recessed `1.0 mm` pocket floor |
| Solar panel (20W polysilicon) | `248 x 122 x 3` (+back box) | `24.8 x 12.2 x 0.3` | 4 slide-in C-channel edge rails | Elevated `12.0 mm` above lid for back junction box (`25 mm` front/back overhang) |
| microSD card module (Catalex 6-pin) | `42 x 24 x 5` (straight pins) | `4.2 x 2.4 x 0.5` | Standing vertically on `A56` to `A61` | Reaches `~54.5 mm` (`~57 mm` w/ card) inside `78 mm` ceiling (`21 mm` headroom) |
| microSD card | `15 x 11 x 1` (standard) | `1.5 x 1.1 x 0.1` | Top-insert into standing module | Inserts straight down from top with lid open |
| KCD11 ON/OFF rocker switch (2-pin) | `15 x 10 x 17` (`14 x 9` cutout) | `1.5 x 1.0 x 1.7` | `14.2 x 9.2` top-lid slot (`PWR`) | Inline on red `5V OUT+` wire left of `SCREEN COVER` (`1.5 mm` snap-clip flange) |

## Cable and Connector Specs (Measured Wrap + Cited Datasheets)

| Cable / Connector | Source | Spec / Measured Size (`mm`) | Enclosure Port Size (`mm`) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| pH BNC male plug collar | User wrap (`41 mm` C) + IEC 61169-8 | `13.1` measured (`14.5` max spec) | `16.0` round port | Fits bayonet locking ring cleanly at `x = +30 mm` (`4.5 mm` clear of NPK clamp) |
| NPK probe cable (MLE05243) | User wrap (`23 mm` C, no doc OD) | `7.3` OD (generic `4.5` to `6.0`) | `8.4` round port | Safe clearance over user estimate at `x = +63 mm` |
| Moisture sensor cable (SEN0308) | User wrap (`20 mm` C) | `6.4` OD (bundled sleeve) | `7.4` round port | Closed round port at `x = -38 mm`, fits bundled leads |
| DS18B20 probe cable | User wrap (`16 mm` C) + datasheet | `5.1` measured (`4.0` doc spec) | `6.2` round port | Safe clearance over user wrap reading at `x = -62 mm` |
| Waveshare Power Manager (D) | Waveshare cited datasheet | `45.0 x 40.0 x 10.1` | `49 x 44` min (`107 x 51` bay) | Matches user ruler reading (`45 x 40 x 11 mm`) |

## Final Print-Ready Enclosure Summary (`180 x 198 x 83.5 mm`)

1. **Interior height raised to `78 mm` (`81 mm` base wall + `2.5 mm` lid = `83.5 mm` total):** prevents collisions between your `50` to `51 mm` wired breadboard (temp adapter + microSD + male DuPont loops) and the `24 mm` straight female DuPont plugs + wire bends hanging underneath the lid-mounted OLED and `SCAN` / `VIEW` buttons (`51 + 24 = 75 mm`, leaving `3+ mm` clear everywhere).
2. **Compact `180 x 198 mm` footprint fits standard `220 x 220 mm` printers:** keeps paid-shop printing affordable while giving `107.6 mm` wide right bays (`80 x 60 mm` battery holder, `45 x 40 mm` Power Manager, `32 x 42 mm` pH board, `22 x 52 mm` TTL485).
3. **20W solar panel (`248 x 122 x 3 mm`) mounted on 4 bolted C-channel slide-in edge rails:** elevates the panel `12.0 mm` above the lid for the rear junction box and airflow, bolts each rail tightly to the lid with 1 underside `M5.5` PH2 screw + 1 anti-spin square peg, and locks the panel against sliding forward or backward with 2 side `M5.5` PH2 thumb-clamp screws on the back/right rails (`TR` and `BR`).
4. **Vertical straight-pin DS18B20 (`E16` to `E18`) and microSD (`A56` to `A61`):** both modules stand straight vertically inside the breadboard footprint (microSD reaches `~57 mm` with card inside the `78 mm` ceiling, leaving `21 mm` vertical headroom and zero horizontal clash with the right bay).
5. **Front-strip horizontal landscape UI (`OLED + flip-up sun shield`, bolted underside `OLED_Back_Clamp`, horizontal `SCAN` and `VIEW` buttons):** OLED (`25.5 x 17.5 mm` landscape), flip-up top-hinged `SCREEN COVER`, `SOILSENSE`, `SCAN`, and `VIEW` all read right-side up horizontally from the `-X` side while the solar panel sits behind them, and the bolted underside clamp secures the OLED while leaving all 4 straight header pins completely open at `+X`.
6. **Flush exterior with hidden internal screw-down cable clamp bars:** two removable PETG clamp bars bolt straight down onto threaded internal floor cradles (`3` PH2 screws for `TEMP + MOIST`, `2` PH2 screws for `NPK`) to physically pinch and lock the 2-meter cable jackets so accidental pulls never reach the breadboard.
7. **Integrated one-piece left-wall 4-probe holster (built directly into `base.stl`, `205 x 198 x 81 mm` total):** sits flush on `Z = 0` so it prints 100% support-free as one solid piece with the base (fits `220 x 220 mm` beds), sized to exact measured probe tips: `20.0 mm` Ø x `64 mm` deep pH tube (`18 mm` cap / `125 mm` tall), `13.5 mm` Ø x `44 mm` deep DS18B20 tube (`35 mm` tip), `27.0 x 6.5 mm` x `64 mm` deep Moisture blade slot (`24 mm` blade), and `64 mm` deep NPK 3-prong guard with 3 equal-spaced round `8.0 mm` Ø bores at `12.5 mm` pitch (`±2.5 mm` margin around `3 mm` pins).
