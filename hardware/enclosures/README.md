# Room Companion desktop enclosures

Print a matching **bezel and base** and **back cover** for your panel. The
base is built into the bezel and holds the display at a 23° lean, with the
front edge on the desk. The printed power slider and BOOT and RESET buttons
operate the original board controls. The glass sits nearly flush inside a
narrow printed rim, on a tape ledge around all four edges. The portrait shell
has an open plug bay under the display, and its back slopes out toward the
base so the case is at least as hard to tip backward as the earlier 12° case.
Audio variants use the same front outline, with the upward-facing mic just
behind the top of the display and a rear grille for the Nextion BOX Speaker.

The visible printed rim is about 2 mm wide along the sides and top. The
portrait shell is 60.6 mm wide on the 2.8″ and 65.6 mm wide on the 3.5″.
The corresponding desk depths are 60.8 and 64.1 mm for the plain cases,
or 63.6 and 66.8 mm for the audio cases, excluding controls and cables. The
landscape shells are 83.2 and 97.0 mm wide and 45.9 and 47.8 mm deep on the
desk, or 50.2 and 52.1 mm with audio.

![Eight Room Companion enclosure variants shown from the front and back](renders/overview.png)

| Panel | Orientation | Version | STL files | Preview |
| --- | --- | --- | --- | --- |
| ONX2432G028 (2.8″) | Portrait | Plain | [Bezel and base](stl/onx2432g028-portrait-plain-bezel.stl) · [Back cover](stl/onx2432g028-portrait-plain-back.stl) | [Front and rear](renders/onx2432g028-portrait-plain.png) |
| ONX2432G028 (2.8″) | Portrait | Mic + speaker | [Bezel and base](stl/onx2432g028-portrait-audio-bezel.stl) · [Back cover](stl/onx2432g028-portrait-audio-back.stl) | [Front and rear](renders/onx2432g028-portrait-audio.png) |
| ONX2432G028 (2.8″) | Landscape | Plain | [Bezel and base](stl/onx2432g028-landscape-plain-bezel.stl) · [Back cover](stl/onx2432g028-landscape-plain-back.stl) | [Front and rear](renders/onx2432g028-landscape-plain.png) |
| ONX2432G028 (2.8″) | Landscape | Mic + speaker | [Bezel and base](stl/onx2432g028-landscape-audio-bezel.stl) · [Back cover](stl/onx2432g028-landscape-audio-back.stl) | [Front and rear](renders/onx2432g028-landscape-audio.png) |
| ONX3248G035 (3.5″) | Portrait | Plain | [Bezel and base](stl/onx3248g035-portrait-plain-bezel.stl) · [Back cover](stl/onx3248g035-portrait-plain-back.stl) | [Front and rear](renders/onx3248g035-portrait-plain.png) |
| ONX3248G035 (3.5″) | Portrait | Mic + speaker | [Bezel and base](stl/onx3248g035-portrait-audio-bezel.stl) · [Back cover](stl/onx3248g035-portrait-audio-back.stl) | [Front and rear](renders/onx3248g035-portrait-audio.png) |
| ONX3248G035 (3.5″) | Landscape | Plain | [Bezel and base](stl/onx3248g035-landscape-plain-bezel.stl) · [Back cover](stl/onx3248g035-landscape-plain-back.stl) | [Front and rear](renders/onx3248g035-landscape-plain.png) |
| ONX3248G035 (3.5″) | Landscape | Mic + speaker | [Bezel and base](stl/onx3248g035-landscape-audio-bezel.stl) · [Back cover](stl/onx3248g035-landscape-audio-back.stl) | [Front and rear](renders/onx3248g035-landscape-audio.png) |

## Printed controls

Print **two copies of the button** and **one power slider**. The controls are
shared by the audio and plain cases of the same panel and orientation.

On the top edge of a landscape case, the buttons and slider rest on the
board under their own weight. Buttons stand about 1.8 mm proud of the top
when resting on their switches, and the slider about 1.9 mm plus its ridge.
If the glass sits up to 0.5 mm low in its pocket, they still stand at least
1 mm proud when pressed. The button diameter is limited by the 5.85 mm
spacing between the two switches.

| Panel | Orientation | Button | Power slider |
| --- | --- | --- | --- |
| ONX2432G028 (2.8″) | Portrait | [Button STL](stl/onx2432g028-portrait-button.stl) | [Slider STL](stl/onx2432g028-portrait-power-slider.stl) |
| ONX2432G028 (2.8″) | Landscape | [Button STL](stl/onx2432g028-landscape-button.stl) | [Slider STL](stl/onx2432g028-landscape-power-slider.stl) |
| ONX3248G035 (3.5″) | Portrait | [Button STL](stl/onx3248g035-portrait-button.stl) | [Slider STL](stl/onx3248g035-portrait-power-slider.stl) |
| ONX3248G035 (3.5″) | Landscape | [Button STL](stl/onx3248g035-landscape-button.stl) | [Slider STL](stl/onx3248g035-landscape-power-slider.stl) |

## Fit in PLA and ABS

Use the same STLs for both materials. Print the [mic guide fit coupon](stl/mic-guide-fit-coupon.stl)
in each material with the same slicer profile and orientation as the enclosure.
The PCB should slide in with light finger pressure. The enclosure's rear
cover secures it once installed.

The button has 0.30 mm radial clearance, the glass pocket allows 0.50 mm per
edge (0.80 mm in the first 0.35 mm, against elephant's foot), and the cover
tabs allow 0.30 mm at the side walls. The mic channel is
2.3 mm high for a PCB up to 1.8 mm thick, with a wider entry. Check the
glass, buttons and cover after the parts cool completely. If the fit is
tight, check first-layer bulge before changing the filament profile's
dimensional compensation. ABS shrinkage depends on the print setup.
[ABS printing and shrinkage](https://help.prusa3d.com/article/abs_2058) ·
[First-layer compensation](https://help.prusa3d.com/article/elephant-foot-compensation_114487)

## Print and assemble

1. Import the two matching shell STLs and the control STLs in **millimetres**. The bezel prints face down,
   and the back cover prints exterior side down. A 0.4 mm nozzle, 0.2 mm
   layers, and three walls in PLA or ABS are a starting point. Preview the base,
   USB-C and control openings in your slicer and add local supports where
   needed. Keep the glass pocket clear of brim and elephant's foot.
2. Test-fit the printed controls before mounting the board. Insert the two
   plungers and the slider from inside the shell, with the retaining flanges
   inside. Remove any burrs, especially between the two teeth of the slider.
3. Test-fit the display through the front of the bezel. Line the slider's
   fork up with the board's power tab. Check that the slider reaches both
   positions and both buttons click and release. Use 0.25 mm thick removable
   double-sided tape on the ledge under the black glass border: about 3 mm
   wide at the sides, 7 mm at the top and 2 mm at the bottom, where the
   display's flex folds behind the glass. Press only around the edge of the
   glass.
4. On an audio version, center the [Nextion Dual MIC Board](https://itead.cc/product/nextion-dual-mic-board/)
   inside the top wall, behind the display. Slide its PCB into the two printed
   channels from the rear, with the acoustic ports facing up. The back cover
   traps the PCB in the guides. Route the flex through the center gap and
   down to MIC_PDM without a sharp fold. The nominal PCB clearance is
   47.8 × 9.8 × 1.8 mm. Check your board against the pocket before assembly. [Microphone guide detail](renders/mic-guide-detail.png)

   Point the [Nextion BOX Speaker](https://itead.cc/wp-content/uploads/2022/03/Box-Speaker-Dimension.pdf)
   into the back cover's grille with a thin foam gasket around the opening.
   Use two M2 × 6 mm thread-forming screws in the printed pilot holes.
   Check that the speaker seats against the gasket before tightening. Connect
   it to SPK and tuck the wires away from the cover rim and USB socket.
5. In portrait, connect a right-angle USB-C plug from below, through the open
   plug bay, and lead the cable out through either side notch. Seat the cover
   and hand-tighten four M2 × 6 mm thread-forming screws through the sides
   into the cover tabs. In landscape the USB-C plug inserts from the side:
   the right side when facing the 2.8″ display, the left side on the 3.5″.
6. Set the screen orientation in Room Companion.

## Access the board controls

The round button closer to the board's USB-C socket is **BOOT**, and the
farther one is **RESET**. The rectangular tab slides the stock **power switch**.
Remove the back cover to reach the microSD card.

| Panel | Portrait, as viewed from the front | Landscape, as viewed from the front |
| --- | --- | --- |
| ONX2432G028 (2.8″) | BOOT, RESET and power on the right edge | BOOT, RESET and power on the top edge |
| ONX3248G035 (3.5″) | BOOT and RESET on the left edge, power on the right edge | BOOT and RESET on the top edge, power on the underside |

The 2.8″ landscape case turns the board over so all its controls face up.
On the 3.5″ the buttons and the power switch are on opposite edges, so its
power slider stays underneath: tilt the case back to reach it. [2.8″ board controls](https://github.com/OpenNextion/OpenNextion-SKU-ONX2432G028/blob/main/Product%20Images/ONX2432G028-3.jpg) · [3.5″ board controls](https://open-nextion-app-store.nextion.tech/devices/onx3248g035/#interfaces)

## USB-C clearance

The **portrait** case takes a right-angle plug with its cable leaving to
either side, parallel to the bottom edge of the display. Flip the USB-C plug
to point the lead at the side you want to use. The plug sits in an open bay
and never reaches the desk. The tested CAD envelope has:

- a neck up to 13 mm wide and **6 mm thick**, centred on the socket, for the
  first 6 mm from the socket face. A thicker neck rests on the display's
  flex just below the board and pushes the glass out of the bezel;
- a body up to 10 mm thick that reaches up to 16 mm from the socket face and
  up to 26 mm sideways from the socket centre;
- a cable up to 5.2 mm in diameter.

Check the molded shoulder and strain relief on your cable.
[Portrait USB-C cutaway](renders/portrait-usb-detail.png)

The **landscape** shell takes a straight plug through a 21 × 12 mm side
opening, on the right side of the 2.8″ and the left side of the 3.5″ when
facing the display. The glass extends about 1.9 mm past the socket on the 2.8″ and
7.4 mm on the 3.5″.

- **2.8″** — 18 × 10 mm plug body up to 31 mm long, starting 1.5 mm from the
  socket face when seated.
- **3.5″** — neck up to 12.5 × 5.5 mm between 1.5 and 5.5 mm from the socket
  face. The wider 18 × 10 mm plug body can start 5.5 mm from the socket face.

## CAD sources

[enclosure.py](enclosure.py) is the parametric source. It uses the glass
outline, front datum, and USB-C receptacle position from the manufacturer
[ONX2432G028 drawings and STEP](https://github.com/OpenNextion/OpenNextion-SKU-ONX2432G028/tree/main/Drawings)
and [ONX3248G035 drawings and STEP](https://github.com/OpenNextion/OpenNextion-SKU-ONX3248G035/tree/main/Drawings).
The rounded desktop format and the need for extra portrait plug access were
informed by the
[OpenNextion desktop shell](https://makerworld.com/en/models/3211049-open-nextion-3-5-esp32-s3-display-desktop-shell#profileId-3634703)
and [horizontal/vertical desktop case](https://makerworld.com/en/models/3509686-onx3248g035-desktop-case-horizontal-vertical#profileId-4010326).

Generate STLs with CadQuery. The PNG renderer uses VTK (included with CadQuery) and Pillow. For the optional fit
check, save the official STEP files as `ONX2432G028.stp` and
`ONX3248G035.stp` in a separate directory.

```sh
python -m pip install 'cadquery==2.8.0' 'pillow>=10.1'
python hardware/enclosures/enclosure.py --previews --check-step /path/to/board-steps
python hardware/enclosures/render.py
```

All eight variants were checked against the manufacturer STEP files and the
nominal USB-C overmold, including both portrait cable routes. The mic board
and speaker are kept at least 0.5 mm from the board. The STLs were
checked for closed, single-part meshes.
Physical fit, switch actuation, cable flexibility, print settings, and audio
performance still need to be verified on a print.
