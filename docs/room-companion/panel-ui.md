# Panel screen behaviour

This page describes what each panel screen shows and how it responds to touch.

## Gestures

| Where | Gesture | Result |
| --- | --- | --- |
| Carousel | Swipe left / right | Previous / next control |
| Carousel | Tap an icon in the bottom strip | Jump to that control |
| Detail view (weather, light…) | Swipe up / down | Step the value (pages, brightness, volume) |
| Media player | Swipe left / right | Close the player without changing playback |
| Media player | Swipe up / down | Change volume |
| Detail view | Swipe left or right anywhere (not starting on a slider or scrolling row) | Back to the main view |
| Anywhere in the native UI | Swipe down **from the top edge** | Open the notification centre (the only way on detail screens) |
| Notification centre | Swipe up starting on the bottom handle area (*Swipe up to close* and the line below it) past a fifth of the screen, or flick up; or tap the handle. Swipes over the list only scroll it | Close it; a sheet follows the finger and springs back from a shorter drag |
| Dashboard stream | Swipe from the left edge | Back to the native UI |

## Header, notifications and dashboard

- **No top-corner buttons on details.** Detail screens (media, lights, sensors…)
  start at the top edge.
- **Bell: main view only.** The main carousel keeps a slim row with a plain bell
  icon (Material Design *bell-outline*, no background), dimmed when there is
  nothing and showing the unread count. On every screen, **pull down from the
  top edge** to open the notification centre. Its header shows
  *Notifications · count* and *Clear all*; each card has an accent bar while
  unread, a thumbnail with its time underneath (*now*, *5 min*, then the time
  of day), a full-width text-column title, up to two lines of the message, and ×
  to dismiss. Tap a card for its detail with the small title thumbnail. Swipe up from the handle (or tap it) to close: the centre moves with the finger, the handle reads
  *Release to close* once the drag is far enough, and it closes only when the
  finger lifts. A shorter drag springs back. A banner announces new notifications. Home Assistant sends
  them with the device's *show message* action.
- **Settings uses the main-page base.** The carousel's Settings item is a card
  on the same background, with the time row, bell and status icons, like the
  other main pages. Tap it to open the settings menu.
- **Dashboard: a bottom-bar item.** Add *Dashboard* (listed under “On this
  panel”) as a control; it appears in the bottom bar and opens the stream once a
  Remote WebView server is configured.

## Detail screens

Opening a control shows a full-screen detail with no header.
Each type has a direct touch control next to the usual swipe/knob step:

| Type | Screen |
| --- | --- |
| Light | Home Assistant style: name, large brightness and state, one large control for the selected mode (vertical brightness slider, colour-temperature slider, or colour wheel) and a bottom pill bar with power and the mode buttons. Drags preview live and are sent on release |
| Climate | Target arc (drag), − / + steps, HVAC mode chips, preset / fan / swing row (tap for the next option) |
| Fan | Power button, speed bars (tap a bar), oscillate / direction / preset rows when supported |
| Cover | Window with the blind drawn to the position (drag when position is supported), Open / Stop / Close |
| Switch, input boolean, automation | Large toggle; plugs with a power sensor show its reading and graph |
| Scene, script, button | Large run button with a confirmation ring |
| Timer | Progress ring and countdown; Local Assist timers support Pause/Resume and Stop; HA timer helpers add Pause/Resume, +1 min and Stop. With two or more running timers it opens as a list (rows in portrait, a 2-column grid in landscape) with each timer's progress, time left and a Pause/Resume (or Stop) button; finished timers come first. Tap a timer for its full screen, and the list button to return |
| Sensor | Name (two lines when long), large value with its unit, a level bar for percentages, 12 h trend, graph (when enabled) and min / avg / max of the same history |
| Binary sensor | State disc (Home Assistant device-class wording) and the last changes the panel has seen; kept in flash across reboots (saved at most every 10 minutes), not fetched from Home Assistant |
| Event | Latest event type and how long ago it fired, plus recent events (kept across reboots like binary sensors). Icon follows the device class (doorbell, button, motion). Events are read-only |
| Siren | Power plus the advertised options: tone (tap to cycle), volume and duration steps. Choices are stored per siren and sent with the next turn-on |
| Camera | Live MJPEG stream (via Home Assistant's `/api/camera_proxy_stream/`, falling back to snapshots on main cards), or full-frame-rate video from the WebRTC Camera integration, Frigate or go2rtc through the Remote WebView server when configured ([live cameras](dashboard-stream.md#live-cameras)): tap the live picture for full screen (turned for a portrait screen; tap or swipe back to close), a speaker button for the camera's sound, and refresh reloads the stream (reloaded automatically when no video shows or the picture freezes). Otherwise tap to refresh the snapshot. A camera reporting `off` shows **Camera is off**. Icon buttons for refresh, power (`ON_OFF`) and motion detection, plus an optional **ONVIF PTZ** icon bar (pan, tilt, zoom via `onvif.ptz`) configured per camera in the web UI |
| Vacuum | Status badge or battery ring (`battery_level`), icon buttons for play/pause, stop, dock, locate and spot clean based on `supported_features`, a fan speed list (`vacuum.set_fan_speed`), the map (camera or image entity) and a room list that cleans rooms in the tapped order ([vacuum-rooms.md](vacuum-rooms.md)) |
| Lock | Status disc (or on-screen PIN keypad when `code_format` is set) with Lock, Unlock and optional Open (`OPEN` feature) buttons; main cards and compact rows expose direct lock/unlock controls when no code is required |
| Alarm (`alarm_control_panel`) | Status disc or on-screen numeric PIN keypad when `code_format` is set, with Disarm (while armed/triggered) or supported Home / Away / Night arm buttons |
| Number | Large value, horizontal slider (sent on release) and − / + steps |
| Select | Scrollable option list; tap selects immediately |
| Weather | Place name with the condition icon in the top-right corner, large temperature with conditions, feels-like and today's range beside it, humidity / wind / rain tiles and a five-day list (day, conditions, low, range bar, high) |

Local Assist timers offer Pause/Resume in the list and focused view, with Stop in the focused view.
They use Home Assistant's built-in conversation agent, selecting the timer by
name (or by its original duration when unnamed), so allow this device to
perform Home Assistant actions in its ESPHome integration options. Two timers
with the same name or duration may need a voice command to pick one. Timers
from other voice devices or Google stay controlled on their own device. Stop
cancels the timer in Home Assistant; closing the view with Back only hides it.
If a command isn't confirmed, the timer's status line says so.

Tapping the timer chip on the main screen opens the timer view, and closing it
returns to the main screen.

Media keeps its artwork/transport view, with the elapsed and total time at the
ends of the progress bar; without artwork the placeholder icon is centred in the
artwork area. Taps outside a control do nothing on
these screens; the left-edge back swipe takes priority over controls near that
edge. In landscape the visual (slider, arc, window…) sits on the left and the
name and controls on the right. Commands use the shared control queue, so the
panel shows the requested value until Home Assistant confirms it.

## Accent color

**Device settings → Accent color** (formerly *Ring color*) tints every
highlighted element: progress bars, the media play button, the
selected bottom-bar item and its marker, graphs, timers and the notification
banner. Presets and custom colors are saved with the device settings.

## Orientation

These panels have no accelerometer, so **Device settings → Display orientation**
chooses *Portrait*, *Landscape*, *Portrait · upside down* or *Landscape ·
flipped*. Saving a new orientation restarts the panel. The display itself is
turned, so landscape is a full 480×320 (3.5") or 320×240 (2.8") screen with no
slowdown.

In landscape, grouped pages place two controls side by side and the three
sensors in a column to the right of the main control; the media player puts
the artwork on the left with title, volume, progress and transport on the
right. The bottom bar and gestures work the same way. Screens still drawn by
the square base layout (e.g. settings) remain centred. The configuration
preview follows the selected orientation.

## Idle screen

Home Assistant entities (device configuration):

- **Idle screen**: *Clock* (default), *Dashboard* or *ImmichFrame*. The idle
  screen appears after the standby timeout.

The *Clock* uses the whole screen. Wi-Fi and Home Assistant status sit at the
top left and the notification count at the top right. Below the clock and date
it shows the weather (condition, temperature and humidity, or the configured
clock sensors), today's high, low and chance of rain, a daily forecast (from
`weather.get_forecasts`, refreshed every 30 minutes) and the media player that
is playing. Landscape puts the clock and media on the left and the weather and
forecast in a right-hand column. Missing parts are hidden. Timers are not
shown: the timer screen covers the clock while one runs.

Choose what the clock shows in the configuration page under **Device settings →
Clock & idle screen → Clock screen content**: a preset (*Time only*, *Time &
weather*, *Weather & forecast*, *Everything*) or any mix of current weather,
today's high/low/rain, daily forecast and playing media. The preview updates as
you choose. The layout uses the room it has: with fewer items the clock switches
to larger digits, the weather values and forecast icons get bigger, and the
spacing grows; when space is short they shrink in steps before anything is
dropped.
- **Seconds per photo** (5–600) and **fade** are set on the web setup's
  Idle screen page with the other ImmichFrame options.

The web setup's **Idle screen** page shows only the options for the selected
screen: clock layout and formats for *Clock*, a note for *Dashboard*, and the
server and photo options for *ImmichFrame*. Weather and the two readings apply
to both the clock and the photo overlay. Firmware before this change also had a
*Photo slideshow*; it has been removed, so re-select the idle screen after
updating if it changed.

### ImmichFrame

Run the ImmichFrame fork with the OpenNextion JPEG endpoint. Open the panel's
web setup, open the **Idle screen** page and choose **ImmichFrame**. It searches the network for the
server (mDNS, like the Home Assistant page; run the container with host
networking) when no address is set, or when you press search. Pick the server
or enter its address (for example `https://frame.example.net`), then save.
Once saved, the page shows the server as a card with its reachability and
settings. Home Assistant keeps only **Idle screen**; the other photo settings
are on that page. The panel requests one photo per interval using its screen
orientation. ImmichFrame uses its configured album and account filters.

Photo options (panel web setup, Idle screen page):

- **Clock on photos** (each choice shows a small picture of the result):
  - *Large clock* (default) shows the time, date, weather and playing media
    over a fade at the bottom.
  - *Small clock* uses a smaller time and date in a thinner band, so more of
    the photo shows.
  - *Photo only* shows just the time, small, in a corner pill.
- **Photo fit**: *Blurred background* (default) shows the whole
  photo over a blurred, darkened copy of itself, as ImmichFrame does when
  `ImageFill` is off. *Fill screen* crops the edges, and *Whole photo* uses black
  bars.
- **Show two photos** (on by default): ImmichFrame's split view. A
  portrait photo on a landscape screen is shown beside a second portrait photo,
  and a landscape photo on a portrait screen is stacked with a second landscape
  photo. A photo is shown alone when its size is unknown or the next photo does
  not match. In that case, the unmatched photo is shown next.
- **Photo details** (date, place, album, people, description): which photo
  details ImmichFrame draws in the top-left corner of each photo (at most three
  lines, in that order). Date and place are on by default; turn all of them off
  for a clean photo. The date and place formats follow ImmichFrame's
  `PhotoDateFormat`, `Language` and `ImageLocationFormat`.
- **Fade in each new photo** (on by default): each new photo fades in from black.

The server composes the photo, so the panel still downloads one screen-sized
JPEG per interval. ImmichFrame's zoom and pan (Ken Burns) effects are not
available because animating a full-screen photo is too slow on the SPI
display.

On both photo idle screens, swipe left for the next photo and right for the
previous one. A tap or a vertical swipe leaves the idle screen. ImmichFrame
remembers its last 20 screens for going back.

Both photo idle screens show the idle clock's information in a band at the
bottom: a large clock, with the date and current weather (from the idle clock's
weather entity) on the line beneath it and the playing media above it. The clock settings that hide weather or
now playing apply here too.

If ImmichFrame uses `AuthenticationSecret`, add the full
`Bearer <AuthenticationSecret>` header to your private `secrets.yaml` and
override the firmware substitution:

```yaml
substitutions:
  immichframe_authorization: !secret immichframe_authorization
```

Use the final HTTPS address for authenticated requests. Keep this credential in
a private build. The photo client does not follow redirects.

*Dashboard* opens the stream when the panel goes idle; it needs a configured
server and is limited by the stream's frame rate.

The clock shows the number of notifications in a pill at the bottom centre
while there are any.

## Assist screen

Laid out like Home Assistant's voice dialog: the microphone in accent rings
(tap to talk again or stop), the status (*Listening…*, *Thinking…*,
*Speaking…*), what was heard as a bubble on the right and the reply on the
left, a hint (*Say your wake word or tap the microphone* while the wake word is
on), then a mute button (highlighted while muted) and *Stop*. A swipe from the
left edge also stops and closes it.

With the wake-word firmware, choose **Okay Nabu**, **Hey Jarvis**, **Hey
Mycroft** or **Kenobi** in the device's **Wake word** setting in Home
Assistant. ESPHome listens for one selected phrase at a time.
Turn on **Wake word enabled** and leave the microphone unmuted for local
detection. Okay Nabu is the default on a fresh setup. **Wake word sensitivity**
adjusts the Okay Nabu/Jarvis/Mycroft thresholds; Kenobi retains its model default.

**Stop** is an internal contextual model: it silences a ringing timer or stops
an announcement after its first second. It does not listen during an Assist
reply: the panel has no echo cancellation, so words in the reply could set it
off; use the **Stop** button or the microphone instead. Activation phrases also stop a ringing
timer or interrupt a reply. **Snooze** is enabled only while a local timer rings
and **Timer snooze enabled** is on. It silences the alert and rings again after
**Timer snooze duration** (1–30 minutes, default 5); it does not restart HA's
completed timer. A newer timer alert supersedes a pending snooze. Microphone
mute and **Wake word enabled** gate all local word detection.

### Sound sensing and dynamic volume

The shared application exposes the SoundSense-compatible **Ambient Sound Level**,
**Sound Detection**, **Dynamic Volume**, **Dyn Minimum Volume**, **Dyn Volume
Level** and **Presence Threshold** entities. **Sound sensing** is on by default;
**Dynamic Volume** is off by default. Turning off microphone capture via
**Microphone muted** also stops this feature's microphone listener. Sound sensing
can operate while the wake-word switch is off. It does not upload or retain PCM.

This panel-native implementation uses the PDM microphone's 16-bit PCM, rather
than the upstream package's 32-bit sample assumption. Audio callbacks only
compute a scalar RMS value; the main loop publishes sensors and applies bounded
volume changes. Measurements pause during Assist and playback to avoid feedback;
stale or paused measurements report unknown, not silence. The relative dB scale
has full scale at 90 dB and is not calibrated sound-pressure level. Tune
**Sound Silence Threshold** (default 30) and **Presence Threshold** (default 50)
to the room. States are quieting, silence after 15 seconds, active, noise after
a sudden rise, and presence after 12 seconds above its threshold. Dynamic volume
adjusts idle volume within 0–100%, with a floor set by **Dyn Minimum Volume**;
it never changes volume during playback or while muted.

## Pages and cards

**Main page cards.** Main pages show rounded cards with the time in the top
row. Cards carry direct controls: lights have an on/off switch, the brightness
percentage and a brightness slider; climate shows the mode and current
temperature, the target and − / +; media players show the track with previous,
play/pause and next; switches, fans and automations have a switch; scenes,
scripts and buttons a *Run* button; weather shows the temperature, conditions,
its icon and up to six readings (humidity, wind, pressure, visibility, UV,
feels like). Tap a card outside its controls to open the full screen.

**Layouts.** In **Display & actions**, each page has a layout: **Full** (one
entity), **Split** (two), **Large + 3** (one control above three compact
readings), **Stack** (presets such as *Card + chips*, *Sensor board* and *List*,
or your own rows of full cards, split pairs, compact rows and chip strips) or an
**Action grid** (1×1 to 4×4 one-tap keys). Tap a card or key to open that
entity's controls, swipe left or right to change pages, and swipe from the left
edge to come back. See [Web configuration](../web-configuration.md).

**Chips.** Chip strips show an entity's icon and reading. The icon takes Home
Assistant's state colour: a light's own colour, green / orange / red for a
battery level, amber for an open door or a switch that is on, orange or blue
for heating or cooling. A dimmable light shows its brightness.

**Sensor history.** Sensor screens offer 1 h, 12 h, 24 h and 7 d graphs from
Home Assistant's recorder statistics; an entity without statistics shows no
graph. Automations offer run and enable/disable, and running scripts offer
stop. Configured quick actions appear in a scrollable row, and the media screen
has a list button for them.

**Album art** stays square with rounded corners. Main-page media cards show the
artwork, with the entity icon while it loads or when there is none.

## Configuration page

The configuration page's sidebar collapses to an icon rail on desktop and a
menu button on mobile, and remembers its state.

**Find Home Assistant.** The panel searches the network for Home Assistant
(mDNS) when you are signed out, and the **Find Home Assistant** button repeats
the search. One result fills an empty address; several are offered as choices.
An address you typed is never replaced. Multicast must reach the panel;
otherwise enter the address by hand.

**Sign-in.** Your Home Assistant sign-in is remembered in this browser and
renewed automatically. **Disconnect browser** forgets it. Using a different
address for the panel, private browsing, clearing site data or revoking the
token in Home Assistant asks you to sign in again. Credentials are never stored
on the panel.

**Background colour.** **Device settings → Panel background** (or
**Background** in the panel's Settings menu) sets one background for every
screen: main and entity pages, Settings, the clock and overlays. Cards,
controls and text adjust for light or dark backgrounds, and the preview updates
before you save.

**Dashboard shortcut.** When a dashboard address is configured, its shortcut
appears at the left or right edge of the bottom bar (choose the side in the
dashboard settings). Clearing the address removes it.

The dashboard defaults to 0.75 zoom on the 2.8" panel and 1.0 on the 3.5"
panel; a saved zoom takes precedence.

## Extending timers

The timer screen offers **+1 min** for running and paused Assist timers,
voice-satellite timers and Home Assistant timer helpers. A paused helper is
briefly started and paused again to add the minute, which can trigger
automations that listen for those events. Finished alarms don't offer +1 min.

## Cover position presets

Covers that support position show 15%, 25%, 50% and 75% buttons by default. In
the configuration page, select the cover and edit **Position presets** (up to
four whole percentages from 0 to 100), or turn off **Show position presets** to
hide them. Presets are saved per cover and included in backups and presets.
