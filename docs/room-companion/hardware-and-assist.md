# Hardware and Assist

| Signal | ONX2432G028 | ONX3248G035 |
|---|---|---|
| Display | ST7789V, 240×320 | ST7796, 320×480 |
| SPI CLK / MOSI / CS / DC | 5 / 1 / 2 / 3 | Same |
| Backlight | GPIO6 | Same |
| I2C SDA / SCL | GPIO8 / GPIO7 | Same |
| PCF8574 address | 0x38 | Same |
| LCD reset | PCF8574 P5 | Same |
| Speaker amplifier enable | PCF8574 P0, active high | Same |
| Touch | CST826, 0x15, polled | Same |
| PDM microphone CLK / DATA | GPIO19 / GPIO20 | Same |
| Speaker BCLK / DATA / LRCLK | GPIO14 / GPIO15 / GPIO16 | Same |
| Flash / PSRAM | 16 MB / 8 MB octal | Same |

Vendor expander enums are ONE-based: LCD_RST=6 and I2S_CTRL=1. ESPHome pin
numbers are ZERO-based: P5 and P0. Confusing these would break display/audio.
The vendor speaker example uses NS4168 with MSB-justified I2S, so this project
uses `stand_msb`. PDM RX is declared first to allocate I2S0; speaker TX uses I2S1.

Sources:
- [2.8-inch board](https://open-nextion-app-store.nextion.tech/devices/onx2432g028/)
- [3.5-inch board](https://open-nextion-app-store.nextion.tech/devices/onx3248g035/)
- [2.8-inch official code](https://github.com/OpenNextion/OpenNextion-SKU-ONX2432G028)
- [3.5-inch official code](https://github.com/OpenNextion/OpenNextion-SKU-ONX3248G035)
- [ESPHome Assist](https://esphome.io/components/voice_assistant/)
- [ESPHome PDM input](https://esphome.io/components/microphone/i2s_audio/)

## Commissioning

Attach the compatible PDM microphone board to MIC_PDM and a suitable speaker to
SPK, with power off. Use the correct FPC orientation and vendor accessory pinout.
After firmware upload, verify I2C detection, display colors/orientation, corner
touch coordinates and PSRAM initialization before testing audio.

### Dual microphone board

The Nextion Dual MIC board carries two PDM microphones 4 cm apart on the one
data line (GPIO20). The firmware captures both (`panel_microphone_pair`,
stereo: channel 0 is the board's right microphone, channel 1 its left one)
and `onx_mic_select` turns them into the mono `panel_microphone` that Assist,
the wake word and SoundSense use:

- **Auto** (default) tracks each microphone's noise floor and, while there is
  sound above it, a smoothed signal-to-noise score. The other microphone takes
  over when it scores more than 1.5 dB better, or within about 1 s when the
  current one goes silent while the other still hears sound (a failed or
  disconnected microphone). Switches crossfade over one 16 ms chunk.
- **Left** / **Right** force one microphone. The *Assist microphone* select is
  internal (not in Home Assistant), so released firmware always runs Auto.
- *Assist microphone in use* reports the current one; it is disabled by
  default, so enable it in Home Assistant to see it. Before selection,
  Assist used the left microphone (mono `channel: right`), so Auto starts there.

Measured with a stereo test build (2026.11.0.136/.137) over about 2 hours of
room sound, read back from Home Assistant: the right microphone is about
0.7 dB more sensitive, by the same amount in quiet and loud periods, so both
have the same signal-to-noise ratio. Ambient sound correlates at about 0.9
between the two (0.93 when loud), and inter-mic arrival offsets stay within the
±117 µs that 4 cm allows. Expect Auto to switch rarely: at 4 cm a talker a
metre away reaches both microphones almost equally, and general background
noise reaches both alike, so summing or beamforming them would gain only
1–2 dB. Stereo capture costs about 2 KB more internal DMA memory than mono.

## Wi-Fi provisioning

Both Improv transports are on by default; there is no setup access point and no
compiled SSID.

- **Improv Serial**: connect USB (CH340, GPIO43/44, also the log port), open
  [web.esphome.io](https://web.esphome.io) in Chrome or Edge, **Connect**, then
  **Configure Wi-Fi**. Afterwards it offers **Visit device**, the settings page.
- **Improv BLE**: Home Assistant's Bluetooth discovery or any Improv app. Press
  **BOOT** to authorize for 60 seconds. BLE is turned off two seconds after
  Wi-Fi connects (freeing memory for audio and the stream) and back on if Wi-Fi
  drops.

## Assist

In Home Assistant, configure an Assist pipeline including STT and TTS. Add the
ESPHome device and select that pipeline for its Assist satellite. Start a
request with the panel's **Talk** button (Assist page), the **BOOT** button, or
the **Talk** button entity; tap again to stop. In dashboard mode Assist takes
the screen and gives it back after the reply: **Keep the Assist reply on screen** in Device
settings → Assist sets how long (default 4 seconds, for this panel and a voice
satellite). A bar along the bottom shrinks until it closes (**Show the close
countdown**); touching or scrolling the conversation starts the time again.

While Assist runs, a full-screen overlay (above the bottom bar) shows the status
(*Listening…*, *Thinking…*, *Speaking…* or an error), what was heard in quotes,
the reply in a card, and a large microphone button in the accent colour. Tap the
microphone to talk again or to stop; swipe right from the left edge to close the
overlay. A voice satellite keeps speaking after that swipe; only **Stop** stops it.

Assist can also drive the panel itself: open an entity, show a page or switch
presets by voice, on the panel that heard the request. See
[Control the panel with Assist](assist-show-entity.md).

No HA long-lived access token is needed by the panel. The microphone-mute switch
prevents new captures and stops the running pipeline; it is a software control,
not physical electrical isolation. Reply volume (default 60%) is on the
settings page and part of presets.

### Display for an external voice satellite (Voice PE, ReSpeaker Lite, or custom)

Any Room Companion build, including the lite builds without a microphone, can
show the conversations and timers of an external ESPHome voice satellite. The
satellite keeps listening and speaking; the panel shows the same Assist overlay
with what was heard and the reply, and lists every active or paused timer.

#### Using the prebuilt `esp-ota` satellite firmware

1. Install the [esp-ota](https://github.com/fixtse/esp-ota) firmware on your
   satellite (`voice-pe-sound-sense` or `respeaker-satellite`, version
   2026.11.1.3 or later). It adds **Assist display** (`sensor.<device>_assist_display`),
   **Timer feed** (`sensor.<device>_timer_feed`), **Assist start** / **Assist stop**,
   and **Stop timer alarm**.
2. In Home Assistant (Room Companion integration **0.5.1** or newer), open
   **Settings → Devices & services → Room Companion → Configure**:
   - Under **Assist activity feeds**, select the satellite's **Assist display**
     sensor (`sensor.<device>_assist_display`). This creates an activity sensor
     (`sensor.<device>_activity`).
   - Under **Timer feeds**, select the satellite's **Timer feed** sensor
     (`sensor.<device>_timer_feed`). This creates a countdown sensor whose
     `timers` attribute lists every active, paused, and ringing timer. The
     integration sends it to the panel; it then appears in the configuration
     page's **Timers** section. With integration **0.8.0** or newer you can
     instead add the **Timer feed** sensor there with **Timers → Add timer**:
     both lists stay in sync.
3. On the panel's configuration page, open **Device settings → Assist**,
   choose the resulting `sensor.<device>_activity` sensor, and save.

#### Adding support to any other ESPHome voice satellite

If you maintain your own ESPHome voice satellite YAML (for example, a custom
Voice PE, ReSpeaker Lite, ESP32-S3-BOX, or other ESPHome Assist satellite), add
the shared feed packages from `fixtse/esp-ota`:

```yaml
substitutions:
  # C++ expression that is true while the satellite's microphone is muted
  # (for example "id(master_mute_switch).state" on Voice PE,
  # "id(mic_mute_switch).state" on ReSpeaker Lite, or "false" if unused).
  assist_display_muted: "false"

packages:
  room_companion_feeds:
    url: https://github.com/fixtse/esp-ota
    ref: main
    refresh: 0s
    files:
      - configs/common/assist-display.yaml
      - configs/common/timer-feed.yaml
```

Requirements in your satellite's base YAML:
- `configs/common/assist-display.yaml` expects your `voice_assistant` component
  to have `id: va`, your announcement `media_player` to have
  `id: external_media_player`, and the `assist_display_muted` substitution.
- `configs/common/timer-feed.yaml` expects `id: va` and a `switch` (or boolean
  state) with `id: timer_ringing` that is on while a timer alarm is ringing.
- To let the panel silence a ringing timer alarm, also expose a template button
  named `"Stop timer alarm"` (`button.<device>_stop_timer_alarm`) that turns off
  `timer_ringing` (or include `configs/common/voice-timer-display.yaml` as well).

While the satellite's conversation is shown, the panel's microphone starts or
stops the satellite and **Stop** stops it. On panels without a microphone the
**[Local] Assist** control does the same. The panel's own Assist, when it is
running, keeps the screen. Replies longer than about 200 characters are
shortened on the satellite feed because Home Assistant limits a sensor's state
to 255 characters. Choose **None** in **Device settings → Assist** to turn this
off.

The OTA builds use `firmware/ONX2432G028.wake-word.yaml` and
`firmware/ONX3248G035.wake-word.yaml`, which enable local “Okay Nabu” by default.
To add wake word to a custom build, include `firmware/examples/room-companion/wake-word.yaml`
through `packages:` and enable its switch in Home Assistant. Detection pauses
when the microphone is muted or the Assist connection is unavailable.
Local wake-word detection keeps one CPU core busy and competes with dashboard
JPEG decoding; prefer tap-to-talk in dashboard mode. There is no echo
cancellation.

The voice builds enable no Bluetooth proxy, camera or SD card, leaving
resources for the display, audio and the stream (the lite Bluetooth builds
trade voice for a Bluetooth proxy). Extensions must avoid occupied pins and both I2S
peripherals.
