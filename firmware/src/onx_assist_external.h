#pragma once
// Follow the activity attribute of a Home Assistant Assist activity sensor.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>
#include <vector>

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
  std::string source;
};

inline bool valid_entity(const std::string &entity) {
  if (entity.empty()) return true;
  if (entity.size() <= 7 || entity.size() > 128 || entity.rfind("sensor.", 0) != 0) return false;
  for (size_t i = 7; i < entity.size(); ++i) {
    const char c = entity[i];
    if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_')) return false;
  }
  return true;
}

inline std::string device_entity(const std::string &source, const char *domain, const char *suffix) {
  const std::string tail = "_assist_display";
  if (!valid_entity(source) || source.size() <= 7 + tail.size() ||
      source.compare(source.size() - tail.size(), tail.size(), tail) != 0) return "";
  return std::string(domain) + "." + source.substr(7, source.size() - 7 - tail.size()) + suffix;
}

inline Event event_from(const std::string &name) {
  if (name == "listening") return Event::LISTEN;
  if (name == "transcribed") return Event::STT;
  if (name == "speaking") return Event::TTS;
  if (name == "idle") return Event::IDLE;
  if (name == "error") return Event::ERROR;
  return Event::NONE;
}

// Removes citation markers some conversation agents (OpenAI web search) put in
// replies, "\uE200cite\uE202turn0forecast0\uE201", and any other Private Use
// Area character: no font has them, so they would show as boxes.
inline std::string clean_reply(const std::string &text) {
  std::string out;
  out.reserve(text.size());
  int depth = 0;
  for (size_t i = 0; i < text.size();) {
    const unsigned char c = text[i];
    const size_t len = c < 0x80 ? 1 : (c >> 5) == 6 ? 2 : (c >> 4) == 14 ? 3 : (c >> 3) == 30 ? 4 : 1;
    if (i + len > text.size()) break;
    uint32_t cp = len == 1 ? c : len == 2 ? c & 0x1F : len == 3 ? c & 0x0F : c & 0x07;
    for (size_t k = 1; k < len; ++k) cp = (cp << 6) | (static_cast<unsigned char>(text[i + k]) & 0x3F);
    if (cp == 0xE200) ++depth;
    else if (cp == 0xE201) { if (depth > 0) --depth; }
    else if (depth == 0 && !(cp >= 0xE000 && cp <= 0xF8FF) && !(cp >= 0xF0000)) out.append(text, i, len);
    i += len;
  }
  // Drop the space a removed marker leaves before punctuation or the end.
  std::string tidy;
  tidy.reserve(out.size());
  for (size_t i = 0; i < out.size(); ++i) {
    if (out[i] == ' ' && (i + 1 == out.size() || out[i + 1] == ' ' || out[i + 1] == '.' || out[i + 1] == ',' ||
                          out[i + 1] == ';' || out[i + 1] == ':' || out[i + 1] == '!' || out[i + 1] == '?' || out[i + 1] == '\n'))
      continue;
    tidy += out[i];
  }
  return tidy;
}

// Markdown emphasis ("**bold**" or "__bold__") as LVGL recolor markup
// ("#RRGGBB bold#", lv_label_set_recolor): labels cannot mix fonts, so
// emphasis is drawn in `color`. Text that already has '#' would clash with
// the markup, so its markers are only removed. The result contains '#' only
// when it has markup.
inline std::string emphasis(const std::string &text, uint32_t color) {
  const bool markup = text.find('#') == std::string::npos;
  // Only pairs are emphasis; a lone marker stays as typed.
  size_t pairs = 0;
  for (size_t i = 0; i + 1 < text.size(); ++i)
    if ((text[i] == '*' || text[i] == '_') && text[i + 1] == text[i]) { ++pairs; ++i; }
  if (pairs < 2) return text;
  const size_t usable = pairs & ~size_t(1);
  char open[10];
  snprintf(open, sizeof(open), "#%06X ", static_cast<unsigned>(color & 0xFFFFFF));
  std::string out;
  out.reserve(text.size() + pairs * 8);
  size_t seen = 0;
  for (size_t i = 0; i < text.size(); ++i) {
    if (seen < usable && i + 1 < text.size() && (text[i] == '*' || text[i] == '_') && text[i + 1] == text[i]) {
      if (markup) out += seen % 2 == 0 ? std::string(open) : std::string("#");
      ++seen;
      ++i;
      continue;
    }
    out += text[i];
  }
  return out;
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
  const auto json = onx_timer::attribute_json(value);
  JsonDocument doc = custom_logic::make_psram_json_document();
  if (json.empty() || deserializeJson(doc, json) != DeserializationError::Ok ||
      !doc["sequence"].is<uint32_t>()) return false;
  out.event = event_from(doc["state"] | "");
  out.sequence = doc["sequence"].as<uint32_t>();
  out.text = doc["text"] | "";
  out.source = doc["source"] | "";
  return out.event != Event::NONE;
}

struct Config {
  uint32_t magic{0x4F4E5853};
  char entity[129]{};
};
inline Config config;
inline bool loaded = false;
inline esphome::ESPPreferenceObject preference;
inline constexpr size_t MAX_FEEDS = 5;  // Up to 4 from integration + 1 optional manual override.
inline Tracker trackers[MAX_FEEDS];
inline std::vector<std::string> companion_entities;
inline std::string source_entity;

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
    const std::string saved_entity = saved.entity;
    const std::string legacy_tail = "_assist_display";
    const bool legacy = saved_entity.size() > legacy_tail.size() &&
                        saved_entity.compare(saved_entity.size() - legacy_tail.size(), legacy_tail.size(), legacy_tail) == 0;
    if (!legacy && valid_entity(saved_entity)) config = saved;
  }
  loaded = true;
}
inline std::string entity() { load(); return config.entity; }
inline bool configured() { load(); return config.entity[0] != 0 || !companion_entities.empty(); }

inline void subscribe(esphome::api::APIServer *api) {
  load();
  for (auto &t : trackers) t.reset();
  source_entity.clear();
  for (size_t i = 0; i < MAX_FEEDS; ++i) onx_subs::registry.release(onx_subs::owner(onx_subs::Kind::ASSIST, i));
  if (api == nullptr) return;
  std::vector<std::string> targets;
  if (config.entity[0] != 0) targets.emplace_back(config.entity);
  for (const auto &e : companion_entities) {
    if (targets.size() >= MAX_FEEDS) break;
    if (std::find(targets.begin(), targets.end(), e) == targets.end()) targets.push_back(e);
  }
  for (size_t i = 0; i < targets.size(); ++i) {
    onx_subs::registry.acquire(api, onx_subs::owner(onx_subs::Kind::ASSIST, i), targets[i], "activity",
                               [i](esphome::StringRef raw) {
      Parsed parsed;
      if (!parse(raw.str(), parsed)) {
        trackers[i].reset();
        if (active) on_event(Event::IDLE, "");
        return;
      }
      if (!parsed.source.empty()) source_entity = parsed.source;
      if (!trackers[i].accept(parsed)) return;
      // Only an open conversation can end (a second idle would restart the close delay).
      if (parsed.event == Event::IDLE && !active) return;
      if (parsed.event == Event::ERROR && !active && !session) return;
      last_event_ms = esphome::millis();
      on_event(parsed.event, parsed.text);
    });
  }
}

inline void set_companion_feeds(esphome::api::APIServer *api, const std::string &csv) {
  std::vector<std::string> next;
  size_t pos = 0;
  while (pos < csv.size() && next.size() < MAX_FEEDS - 1) {
    size_t comma = csv.find(',', pos);
    std::string item = csv.substr(pos, comma == std::string::npos ? std::string::npos : comma - pos);
    if (!item.empty() && valid_entity(item) && std::find(next.begin(), next.end(), item) == next.end())
      next.push_back(std::move(item));
    if (comma == std::string::npos) break;
    pos = comma + 1;
  }
  if (next == companion_entities) return;
  companion_entities = std::move(next);
  subscribe(api);
}

// Seconds the reply stays on screen after the satellite goes idle (1-30).
struct Close { uint32_t magic{0x4F4E5843}; uint8_t seconds{4}; };
inline Close close;
inline bool close_loaded = false;
inline esphome::ESPPreferenceObject close_preference;
inline void load_close() {
  if (close_loaded || esphome::global_preferences == nullptr) return;
  close_preference = esphome::global_preferences->make_preference<Close>(esphome::fnv1_hash("onx.assist_external_close.v1"));
  Close saved{};
  if (close_preference.load(&saved) && saved.magic == 0x4F4E5843 && saved.seconds >= 1 && saved.seconds <= 30) close = saved;
  close_loaded = true;
}
inline uint32_t close_ms() { load_close(); return uint32_t(close.seconds) * 1000U; }
inline uint8_t close_seconds() { load_close(); return close.seconds; }
inline bool valid_close(const std::string &value) {
  if (value.empty()) return true;
  if (value.size() > 2 || value.find_first_not_of("0123456789") != std::string::npos) return false;
  const int v = std::atoi(value.c_str());
  return v >= 1 && v <= 30;
}
inline bool save_close(const std::string &value) {
  load_close();
  if (value.empty()) return true;
  if (!valid_close(value)) return false;
  Close next = close;
  next.seconds = uint8_t(std::atoi(value.c_str()));
  if (next.seconds == close.seconds) return true;
  if (!close_preference.save(&next) || !esphome::global_preferences->sync()) return false;
  close = next;
  return true;
}

// A bar along the bottom of the overlay shrinks over the close delay.
struct Countdown { uint32_t magic{0x4F4E5842}; uint8_t show{1}; };
inline Countdown countdown;
inline bool countdown_loaded = false;
inline esphome::ESPPreferenceObject countdown_preference;
inline bool show_countdown() {
  if (!countdown_loaded && esphome::global_preferences != nullptr) {
    countdown_preference = esphome::global_preferences->make_preference<Countdown>(esphome::fnv1_hash("onx.assist_countdown.v1"));
    Countdown saved{};
    if (countdown_preference.load(&saved) && saved.magic == 0x4F4E5842 && saved.show <= 1) countdown = saved;
    countdown_loaded = true;
  }
  return countdown.show != 0;
}
inline bool valid_countdown(const std::string &value) { return value.empty() || value == "0" || value == "1"; }
inline bool save_countdown(const std::string &value) {
  show_countdown();
  if (value.empty()) return true;
  if (!valid_countdown(value)) return false;
  Countdown next = countdown;
  next.show = value == "1" ? 1 : 0;
  if (next.show == countdown.show) return true;
  if (!countdown_preference.save(&next) || !esphome::global_preferences->sync()) return false;
  countdown = next;
  return true;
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
