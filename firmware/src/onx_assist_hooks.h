#pragma once
// Assist has two parts. features/assist_ui.yaml (every variant) draws the
// overlay and shows conversations from this panel or from an external voice
// satellite (onx_assist_external.h). features/assist.yaml (variants with the
// Dual MIC board and speaker) adds the panel's own microphone, speaker and
// voice assistant. Shared panel code reaches Assist only through these hooks,
// which those packages install at boot; without them they do nothing.
#include <functional>

namespace onx_assist {
// Installed by assist_ui.yaml.
inline std::function<bool()> overlay_visible = []() { return false; };
inline std::function<bool()> running = []() { return false; };
inline std::function<void()> toggle = []() {};
inline std::function<void()> stop = []() {};
// The back swipe on the overlay.
inline std::function<void()> back = []() {};
// Hides the overlay after Assist changed the shown page; a reply keeps playing.
inline std::function<void()> dismiss = []() {};
inline std::function<void(int, int)> resize = [](int, int) {};

// Installed by assist.yaml: the panel's own voice assistant.
inline bool local_available = false;
inline std::function<bool()> local_running = []() { return false; };
// Running, or still speaking the reply.
inline std::function<bool()> local_busy = []() { return false; };
inline std::function<void()> local_toggle = []() {};
inline std::function<void()> local_stop = []() {};
inline std::function<bool()> local_muted = []() { return false; };
inline std::function<void()> local_toggle_mute = []() {};
// Stops the finished-timer alarm sound (no speaker: nothing to stop).
inline std::function<void()> stop_alarm_sound = []() {};
}  // namespace onx_assist
