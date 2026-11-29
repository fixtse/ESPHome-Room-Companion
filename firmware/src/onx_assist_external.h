#pragma once
// External voice satellite display. A Home Assistant Voice PE or ReSpeaker
// Lite (XMOS) satellite with the esp-ota "assist display" package publishes
// its Assist pipeline as a JSON text sensor (sensor.<device>_assist_display):
//
//   {"schema":"onx.assist.v1","n":12,"e":"stt","t":"turn on the lights"}
//
// n: sequence number (a new event even when the text repeats). e: listen,
// stt (what was heard), tts (the reply), idle or error (t: the message).
// The satellite does the audio; this panel shows the conversation on the
// Assist overlay (features/assist_ui.yaml). The same package adds
// button.<device>_assist_start and button.<device>_assist_stop, which the
// overlay's microphone and Stop buttons press.
#include <cstdint>
#include <cstdio>
#include <functional>
#include <string>

#ifndef ONX_ASSIST_EXTERNAL_TEST
#include "custom_logic_entity_sub.h"
#include "onx_subscriptions.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"
#include "esphome/core/preferences.h"
#endif

namespace onx_assist_external {

enum class Event : uint8_t { NONE, LISTEN, STT, TTS, IDLE, ERROR };

struct Parsed {
  Event event{Event::NONE};
  uint32_t sequence{0};
  std::string text;
};

inline const char *SUFFIX = "_assist_display";

// "sensor.<device>_assist_display", or empty (off).
inline bool valid_entity(const std::string &entity) {
  if (entity.empty()) return true;
  const std::string suffix = SUFFIX;
  if (entity.size() > 128 || entity.rfind("sensor.", 0) != 0 || entity.size() <= 7 + suffix.size()) return false;
  if (entity.compare(entity.size() - suffix.size(), suffix.size(), suffix) != 0) return false;
  for (size_t i = 7; i < entity.size(); ++i) {
    const char c = entity[i];
    if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_')) return false;
  }
  return true;
}

// The satellite's other entities share the display sensor's object id prefix.
inline std::string device_entity(const std::string &display, const char *domain, const char *suffix) {
  const std::string tail = SUFFIX;
  if (display.size() <= 7 + tail.size()) return "";
  return std::string(domain) + "." + display.substr(7, display.size() - 7 - tail.size()) + suffix;
}

inline Event event_from(const std::string &name) {
  if (name == "listen") return Event::LISTEN;
  if (name == "stt") return Event::STT;
  if (name == "tts") return Event::TTS;
  if (name == "idle") return Event::IDLE;
  if (name == "error") return Event::ERROR;
  return Event::NONE;
}

// Decides what an update means. A repeated sequence number (HA resends the
// current state when the API reconnects or the panel subscribes) is dropped;
// a stale idle/error is harmless and only acts on an open external session.
struct Tracker {
  bool have_sequence{false};
  uint32_t last_sequence{0};
  bool accept(const Parsed &p) {
    if (p.event == Event::NONE) return false;
    if (have_sequence && p.sequence == last_sequence) return false;
    have_sequence = true;
    last_sequence = p.sequence;
    return true;
  }
  void reset() { have_sequence = false; }
};

#ifndef ONX_ASSIST_EXTERNAL_TEST
inline bool parse(const std::string &value, Parsed &out) {
  out = Parsed{};
  if (value.empty() || value.size() > 255 || value[0] != '{') return false;
  JsonDocument doc = custom_logic::make_psram_json_document();
  if (deserializeJson(doc, value) != DeserializationError::Ok || doc["schema"] != "onx.assist.v1") return false;
  out.event = event_from(doc["e"] | "");
  out.sequence = doc["n"] | 0u;
  out.text = doc["t"] | "";
  return out.event != Event::NONE;
}

struct Config {
  uint32_t magic{0x4F4E5853};
  char entity[129]{};
};
inline Config config;
inline bool loaded = false;
inline esphome::ESPPreferenceObject preference;
inline Tracker tracker;

// Set by features/assist_ui.yaml: shows an accepted event on the overlay.
inline std::function<void(Event, const std::string &)> on_event = [](Event, const std::string &) {};

// True from listen until idle/error (or a minute without events).
inline bool active = false;
// The overlay's current conversation came from the satellite.
inline bool session = false;
inline uint32_t last_event_ms = 0;

inline void load() {
  if (loaded || esphome::global_preferences == nullptr) return;
  preference = esphome::global_preferences->make_preference<Config>(esphome::fnv1_hash("onx.assist_external.v1"));
  Config saved{};
  if (preference.load(&saved) && saved.magic == 0x4F4E5853) {
    saved.entity[128] = 0;
    if (valid_entity(saved.entity)) config = saved;
  }
  loaded = true;
}
inline std::string entity() { load(); return config.entity; }
inline bool configured() { load(); return config.entity[0] != 0; }

constexpr onx_subs::Owner OWNER = onx_subs::owner(onx_subs::Kind::ASSIST, 0);

inline void subscribe(esphome::api::APIServer *api) {
  load();
  tracker.reset();
  const std::string display = config.entity;
  if (display.empty() || api == nullptr) { onx_subs::registry.release(OWNER); return; }
  onx_subs::registry.release(OWNER, &display);
  onx_subs::registry.acquire(api, OWNER, display, "", [](esphome::StringRef raw) {
    Parsed parsed;
    if (!parse(raw.str(), parsed) || !tracker.accept(parsed)) return;
    if ((parsed.event == Event::IDLE || parsed.event == Event::ERROR) && !active && !session) return;
    last_event_ms = esphome::millis();
    on_event(parsed.event, parsed.text);
  });
}

// "none" turns it off; empty leaves it unchanged.
inline bool valid_setting(const std::string &value) { return value.empty() || value == "none" || valid_entity(value); }
inline bool save(esphome::api::APIServer *api, const std::string &value) {
  load();
  if (value.empty()) return true;
  if (!valid_setting(value)) return false;
  const std::string next_entity = value == "none" ? "" : value;
  if (next_entity == config.entity) return true;
  Config next = config;
  snprintf(next.entity, sizeof(next.entity), "%s", next_entity.c_str());
  if (!preference.save(&next) || !esphome::global_preferences->sync()) return false;
  config = next;
  active = false;
  subscribe(api);
  return true;
}
#endif

}  // namespace onx_assist_external
