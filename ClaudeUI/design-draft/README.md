# HeatMaster dial screen: TouchGFX asset pack

Screen 800x480. All PNGs are 1:1 pixels, no scaling needed. `src_svg/` holds the vector sources.

`preview_layout_check.png` shows the assets placed exactly as listed below (no text; the fill arcs there were drawn only for the preview).

## Colours

| Use | Hex |
|---|---|
| Channel 1 (amber) | #F5A524 |
| Channel 2 (green) | #9ACD4B |
| Channel off | #8A8376 |
| Screen / divider | #0D0B08 |
| Panel | #1F1B15 |
| Ring track | #2B261D |
| Ticks | #6A6252 |
| Output bar track | #3A342A |
| Text | #F4EFE6 |
| Muted text | #B3AA9A |
| Ink on colour | #17140F |

## Files

| File | Size | Use |
|---|---|---|
| png/background_800x480.png | 800x480 opaque | Whole static background: both panels, 2 px divider, ring tracks, tick marks, output-bar tracks |
| png/dial_track_ticks_352.png | 352x352 alpha | Same ring track + ticks on their own, if you prefer a plain panel background |
| png/output_bar_track_352x6.png | 352x6 alpha | Output bar track, rounded ends, #3A342A. Place at x 24 (ch 1) / 425 (ch 2), y 432 |
| png/output_bar_track_352x6_square.png | 352x6 opaque | Same track with square ends, to match a plain rectangular fill |
| png/knob_amber.png | 68x68 alpha | Setpoint knob (amber); includes the 4 px panel-coloured outline; no shadow |
| png/knob_amber_pressed.png | 78x78 alpha | Knob while dragged (1.14x) |
| png/knob_green.png | 68x68 alpha | Setpoint knob (green); includes the 4 px panel-coloured outline; no shadow |
| png/knob_green_pressed.png | 78x78 alpha | Knob while dragged (1.14x) |
| png/knob_off.png | 68x68 alpha | Setpoint knob (off); includes the 4 px panel-coloured outline; no shadow |
| png/knob_off_pressed.png | 78x78 alpha | Knob while dragged (1.14x) |
| png/btn_step_normal.png / btn_step_pressed.png | 74x52 alpha | -0.1 / +0.1 buttons, no text |
| png/pill_on_amber.png, pill_on_green.png (+ _pressed) | 92x44 alpha | Power button ON, 'ON' baked in (Space Grotesk Bold 16 px, +0.08 em, #17140F) |
| png/pill_off.png / pill_off_pressed.png | 92x44 alpha | Power button OFF, 'OFF' baked in (#CFC7B8) |
| png/pill_*_blank.png (+ _blank_pressed) | 92x44 alpha | Same pills without text, if you prefer a TextArea |
| png/badge_ch1.png, badge_ch2.png | 36x36 alpha | Channel badge, number baked in (Space Grotesk Bold 19 px, #17140F), amber / green |
| png/badge_ch1_off.png, badge_ch2_off.png | 36x36 alpha | Same badge in the grey off state |
| png/badge_amber|green|off_blank.png | 36x36 alpha | Plain coloured circles without a number |

## Placement (absolute screen pixels, top-left of each asset)

| Element | Channel 1 | Channel 2 |
|---|---|---|
| background | 0,0 | (same image) |
| Dial box (352x352) | 24,72 | 425,72 |
| Dial centre | 200,248 | 601,248 |
| Badge | 20,20 | 421,20 |
| Power pill | 287,16 | 688,16 |
| Button -0.1 | 120,360 | 521,360 |
| Button +0.1 | 206,360 | 607,360 |

The design centres the 352 px dial in a 359 px column (3.5 px margin); the pack rounds that to 24 px, so each dial sits 0.5 px right of the design.

## Knob position

Angle in degrees, 0 = 12 o'clock, clockwise: `theta = -135 + 270 * (setpoint - 20) / 80`.  
Knob centre: `x = cx + 132*sin(theta)`, `y = cy - 132*cos(theta)`, with (cx, cy) = the dial centre above. Place the knob so its image centre is on that point.  
Setpoint snaps to 0.5 when dragging (ring touch zone: 100 to 185 px from the centre; the open bottom 90 deg clamps to the nearest end).

## Fill arcs (draw with TouchGFX CircleProgress, no PNG)

Two arcs per channel, both on the dial centre, start/end angle -135 to +135, line width 22, centre-line radius 132 (outer 143, inner 121), flat (butt) caps:  
1. 'to go' arc (draw first): from -135 to the SETPOINT angle `theta = -135 + 270 * (setpoint - 20) / 80`, in a solid colour that is the 38 % channel colour pre-blended onto the track: amber #785620, green #55652E, off #4F493F (no opacity needed).  
2. measured arc (draw on top): solid channel colour, from -135 to the measured temperature: `theta = -135 + 270 * (temp - 20) / 80`. If temp is above the setpoint it simply covers the 'to go' arc.  
Knob goes above both arcs. Check in the Designer that CircleProgress's radius and angle convention match the ring track in the background (some versions measure the radius to the outer edge, which would mean 143).

## Text (TouchGFX TextAreas, Space Grotesk; restrict the big sizes to the characters `0123456789.-` to save flash)

| Text | Font | Box (x, y, w) per channel | Align |
|---|---|---|---|
| Channel 1: status | 14 px Bold, +0.1 em tracking, colour = channel | 90,170,220 | centre |
| Channel 1: measured temp | 76 px SemiBold (line 80), #F4EFE6 | 90,186,220 | centre |
| Channel 1: 'SET' | 13 px SemiBold, +0.14 em, #B3AA9A | left of the value, baseline-aligned | |
| Channel 1: setpoint value | 40 px Bold, colour = channel | row at 90,282,220 (SET + value, centred as a pair) | centre |
| Channel 1: scale labels | 12 px, #B3AA9A | '60°C' 185,72 (w30); '20°C' 64,354; '100°C' right edge at 336,354 | |
| Channel 1: step buttons | 20 px Bold, #F4EFE6, labels '-0.1' / '+0.1' | centred on the buttons | |
| Channel 1: 'Channel N' | 20 px SemiBold, #F4EFE6 | 66,16 (height 44, vertically centred) | left |
| Channel 1: detail line | 14 px, #B3AA9A | y 444, centred on x 200 | centre |
| Channel 2: status | 14 px Bold, +0.1 em tracking, colour = channel | 491,170,220 | centre |
| Channel 2: measured temp | 76 px SemiBold (line 80), #F4EFE6 | 491,186,220 | centre |
| Channel 2: 'SET' | 13 px SemiBold, +0.14 em, #B3AA9A | left of the value, baseline-aligned | |
| Channel 2: setpoint value | 40 px Bold, colour = channel | row at 491,282,220 (SET + value, centred as a pair) | centre |
| Channel 2: scale labels | 12 px, #B3AA9A | '60°C' 586,72 (w30); '20°C' 465,354; '100°C' right edge at 737,354 | |
| Channel 2: step buttons | 20 px Bold, #F4EFE6, labels '-0.1' / '+0.1' | centred on the buttons | |
| Channel 2: 'Channel N' | 20 px SemiBold, #F4EFE6 | 467,16 (height 44, vertically centred) | left |
| Channel 2: detail line | 14 px, #B3AA9A | y 444, centred on x 601 | centre |

## Output bar

Track is in the background at x 24 / 425, y 432, 352x6, radius 3. Draw the fill on top with a TouchGFX Box/ progress widget: height 6, width = 352 * duty%, rounded ends, channel colour.

## Status wording used in the design

HEATING (detail: `NN% output · X.X° to go`), AT SETPOINT (`Holding · NN% output`), IDLE (`NN% output · X.X° above setpoint`), OFF (`Heater disabled`). Within 0.3 degrees of the setpoint counts as at setpoint.

