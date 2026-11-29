# Licensing and third-party notices

This project is licensed under the GNU Affero General Public License version 3
only (`AGPL-3.0-only`), except for third-party material described below or carrying
its own license notice. The full project license is in [LICENSE](LICENSE).
Original contributions by Sergio Romero are copyright (c) 2026 Sergio Romero.
This notice does not replace third-party copyright notices or relicense their
original material.

## OpenNextion example

This project is based on
[OpenNextion ESPHome Knob Control](https://github.com/OpenNextion/OpenNextion-Example-ESPHome_KNOB_Control).
OpenNextion's original material is copyright (c) 2026 OpenNextion and is available
under the MIT license. Its full notice is preserved in
[LICENSES/OpenNextion-MIT.txt](LICENSES/OpenNextion-MIT.txt), obtained from upstream
commit `4fa4264894588f3f66f4bcedba902bc44785ecfe` on 2026-11-12.
The inherited application code and configuration have been modified and extended
for this project; this project is not an official OpenNextion firmware release.
The MIT grant does not replace the licenses of third-party material bundled by
OpenNextion.

## ESPHome

[ESPHome](https://github.com/esphome/esphome/blob/2026.10.2/LICENSE) licenses its
C++/runtime code under GPLv3 and its Python code and other parts under MIT.
This includes ESPHome-derived display driver code in `firmware/my_components/ili9xxx/`
and adapted code/API material in `firmware/my_components/online_image/`. The ESPHome
license text is retained in
[firmware/my_components/online_image/LICENSE](firmware/my_components/online_image/LICENSE).
The build-time API batching patch also contains ESPHome source snippets.
GPLv3 portions retain GPLv3; combination with AGPLv3 code is permitted by section
13 of those licenses. Do not interpret the project license as relicensing
ESPHome's original code.

## Remote WebView Client

`firmware/my_components/remote_webview/` is vendored from
[strange-v/RemoteWebViewClient](https://github.com/strange-v/RemoteWebViewClient)
commit `1dae5a280b6649514bed2b537b8c264e1d7a67aa`, copyright (c) 2025 strange_v,
MIT License ([LICENSE](firmware/my_components/remote_webview/LICENSE)). Room Companion's
display-handoff changes are listed in
[NOTICE.md](firmware/my_components/remote_webview/NOTICE.md). At build time ESP-IDF also
fetches `espressif/esp_websocket_client` (Apache-2.0), and ESPHome supplies
bitbank2 JPEGDEC (Apache-2.0); they are not included in this repository.
The optional server image `strangev/remote-webview-server` referenced in
`dev/deploy/remote-webview/` is a separate program under its own license.

## Icons, SVG rendering and fonts

- Colour wheel: `firmware/assets/panel/color-wheel-openhapanel.png` is converted from
  `main/assets/images/rgb_color_230.c` in
  [OpenNextion/OpenHAPanel](https://github.com/OpenNextion/OpenHAPanel),
  Apache License 2.0. The light colour presets follow that project's defaults.

- Pictogrammers icons: retain [firmware/assets/entity_icons/LICENSE](firmware/assets/entity_icons/LICENSE)
  and [NOTICE.md](firmware/assets/entity_icons/NOTICE.md); icon terms are Apache 2.0 as
  described there. That notice applies to that collection, not every asset.
- NanoSVG: retain the copyright and license text in `nanosvg.h` and
  `nanosvgrast.h` and [NANOSVG_NOTICE.md](firmware/my_components/onx_icons/NANOSVG_NOTICE.md).
- Noto Emoji: SIL Open Font License 1.1; retain
  [firmware/fonts/OFL-NotoEmoji.txt](firmware/fonts/OFL-NotoEmoji.txt).
- MiSans: Xiaomi's font license applies, not AGPLv3 or the OpenNextion MIT grant.
  See [Xiaomi's terms](https://hyperos.mi.com/font/en/download/).
  The inherited font files still require separate redistribution review.
- `firmware/assets/sounds/timer_finished.flac` (finished-timer sound): an unmodified
  copy of `sounds/timer_finished.flac` from
  [Home Assistant Voice PE](https://github.com/esphome/home-assistant-voice-pe)
  at revision `d4e6fa43d6a1a7d342b7d4d403567e06516719de`, under that
  repository's ESPHome License (MIT for non-C/C++ files); embedded in compiled
  firmware.
- Other inherited artwork remains subject to any original third-party terms;
  OpenNextion's MIT notice does not establish ownership of external artwork.

This licensing update records the project license and known third-party terms;
it does not claim that every bundled asset has received a complete rights audit.
When distributing compiled firmware, provide its corresponding source and
required build/install information under the applicable GPL/AGPL terms. Modified
versions supporting remote network interaction must meet AGPL section 13.

The emoji sequence table in `onx_emoji_table.h` is derived from Noto Color Emoji (Google), licensed under SIL Open Font License 1.1; see `firmware/fonts/OFL-NotoEmoji.txt`. Color emoji images are downloaded at runtime from Google's Noto Emoji service (fonts.gstatic.com; Noto Emoji images are licensed under Apache License 2.0, flags are public domain).

## Wake-word models and SoundSense compatibility

The optional wake-word configuration uses unmodified model files kept in
`firmware/assets/wake_word/` (manifest `.json` and `.tflite`), so builds do not download
them:

- `okay_nabu`, `hey_jarvis`, `hey_mycroft` (Kevin Ahrendt):
  [esphome/micro-wake-word-models](https://github.com/esphome/micro-wake-word-models)
  `models/v2/`, Apache License 2.0.
- `stop` (Kevin Ahrendt): the `stop` release of
  [OHF-Voice/micro-wake-word](https://github.com/OHF-Voice/micro-wake-word),
  Apache License 2.0.
- `kenobi` (Helvio Pedreschi) and `snooze` (darren / dlarkinsPonderosa):
  `microwakeword/models/v2/` of
  [formatBCE/Respeaker-Lite-ESPHome-integration](https://github.com/formatBCE/Respeaker-Lite-ESPHome-integration)
  at revision `6d68e61f1d615c59bd7d47e8f4e8c09e53583892`, under that
  repository's ESPHome License (MIT for non-C/C++ files).

Model manifests identify their authors and upstream locations; these model
assets are embedded at build time and are not relicensed by this project's AGPL
notice.
The contextual Stop/Snooze behavior and sensitivity values follow the
[voice satellite configuration](https://github.com/fixtse/esp-ota/blob/main/configs/common/respeaker-lite/packages/core/voice-assistant.yaml).

[Home Assistant Voice SoundSense](https://github.com/fixtse/ha-voice-sound-sense)
provides the feature/entity interface reference (revision
`3a6da888cabe9ebd094489fda3c8c9d2958a4c4c`). Its package is licensed
CC BY-NC-SA 4.0. It is not vendored or imported here: `onx_sound_sense.h` and the
panel package are independently implemented under this project's license for
16-bit PDM capture, allocation-free metering and main-loop state publication.

## README and emulator promotional images

`dev/emulator/promo-assets/front-door.jpg` (shown in `docs/images/camera-vacuum.png`
and `docs/images/pages.png`) is derived from "A man in red polo shirt holding a
box" by RDNE Stock project on Pexels (https://www.pexels.com/photo/7363160/),
used under the Pexels License. The vacuum map in `dev/emulator/promo-assets/` was
drawn for this project.
