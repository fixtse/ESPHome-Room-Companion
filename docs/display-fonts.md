# Display character support

The panel's text shows accented Latin letters used across European and American
languages, such as *Beyoncé*, *Mañana*, *München* and *São Paulo*, plus the
arrow (→) and bullet (●). The large clock digits use a smaller character set.

Text also includes a bounded set of monochrome emoji from Noto Emoji:

❤ ☀ ☁ ☂ ☕ ❄ ⚡ ✅ ❌ ⭐ 🌙 🌞 🌧 🌡 🌈 🎵 🎶 🎧 🎤 🎸 🎹 🎷 🎺 🎻 🥁 📻 💿 📀
🔊 🔇 🔔 🔥 💡 🏠 😀 😊 😂 😍 😎 😢 😭 👍 👏 💙 💚 💛 💜 🎉

Entity names, notifications and media titles show Noto Color Emoji, including joined families and professions, skin-tone variants, country flags,
subdivision flags, and keycaps. Color emoji are **not stored in the firmware**:
only the list of 5,575 known sequences is. The first time a label contains one,
the panel downloads that emoji from Google's emoji service (`fonts.gstatic.com`)
and redraws the text in color. Until then, and when offline,
the text keeps its original characters, so the monochrome set above still
appears. A failed download is retried while the text is on screen. Emoji
download again after a restart.

## Other scripts (Room Companion integration)

The text fonts cover Latin script only. With the
[Room Companion integration](https://github.com/fixtse/ha-room-companion)
installed, any other character a label needs (Chinese, Japanese, Korean,
Greek, Cyrillic and more) is drawn by Home Assistant with the integration's
bundled Noto fonts, or a font you choose there. The panel downloads each
character once per text size over the local network (about 1 KB each) and redraws the text when they arrive, usually within a
second. Until then, and without the integration, those characters are not
shown. Characters no font has are not asked for again; failed downloads are
retried after five minutes. Right-to-left and joined scripts (Arabic, Hebrew,
Thai, Devanagari) are drawn one character at a time, without shaping.

## Font source and license

`firmware/fonts/NotoEmoji.ttf` is the monochrome variable Noto Emoji font from Google Fonts,
vendored at commit `8b0a1d0f5983c89bc2b93f1b5fb55f9e252744b5`:
https://github.com/google/fonts/tree/8b0a1d0f5983c89bc2b93f1b5fb55f9e252744b5/ofl/notoemoji

Its SIL Open Font License is retained in `firmware/fonts/OFL-NotoEmoji.txt`.
