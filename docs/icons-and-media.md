# Icons, album art and playback progress

[All guides](../README.md#find-your-guide) · [Playlists](web-configuration.md#playlists-and-stations)

The panel uses the icons you chose in Home Assistant and shows album art when
your media player provides it. Below the artwork, a progress bar in the accent
color follows the track's progress. Live radio or tracks without a known
duration do not show made-up progress.

## Change the look

- Change an entity's icon in Home Assistant, then open the panel webpage's **Home Assistant** section and click **Refresh entity list** to sync saved controls.
- Pick the accent color in **Device settings → Accent color**, then **Save device settings**. Paused playback uses the same color at lower brightness.
- If an icon cannot load, a built-in icon keeps the control recognizable. New downloaded icons need internet access.
- If artwork is missing, check whether that player provides artwork in Home Assistant. **Download diagnostics** can help someone investigate a persistent problem.

[Display settings](web-configuration.md#display-and-idle-screen) · [Media controls](controls.md#music-and-playlists)

## Where icons and artwork come from

The panel shows the MDI icon chosen for each entity in Home Assistant. After
changing an icon there, refresh the entity list on the configuration page and
save the affected entities. Icons are included in configuration backups.

With the [Room Companion integration](setup.md#set-up-the-room-companion-integration)
(firmware **2026.11.1.25** or later), icons, color emoji and album art come from
Home Assistant over your local network, already sized for the panel. This is
faster and needs no internet access for each image. If Home Assistant doesn't
answer, the panel falls back to the internet sources below for five minutes.

Without the integration, icons download from `api.iconify.design`. Only the
icon name is requested; no Home Assistant token or entity is sent. Album art
loads from the address your media player gives Home Assistant.

- Icons stay cached while you browse and during network outages, and download
  again after a restart.
- A failed icon is retried later; built-in icons for every entity type keep
  controls recognizable meanwhile.
- Album art takes priority over icons on the media screen.

## Playback progress

The media screen's progress bar follows Home Assistant's track position and
updates smoothly while playing. Pausing freezes it. Live streams, idle or
unavailable players and tracks without a known length show no bar. The bar
shows progress only; it doesn't seek.

## Recovering entity state

Missing and unavailable entities are retried automatically, starting after ten
seconds and backing off to five minutes.

For an immediate retry, tap the screen while an unavailable entity's screen is
open, or open **Home Assistant** on the configuration page and select **Retry
panel entity states**. Neither restarts the panel or changes Wi-Fi settings. An
entity that doesn't exist in Home Assistant stays unavailable until it is
created.

Home Assistant may keep old unavailable entities after a firmware update
removes them; delete them from the device's entity list.

## Diagnostics

**Backup & diagnostics → Download diagnostics** saves a report with the reset
reason, memory, Wi-Fi signal and disconnects, and the last icon and artwork
download errors. After a crash it also includes the last action the panel
handled. Attach it when reporting a problem; it contains no passwords, tokens
or artwork addresses.
