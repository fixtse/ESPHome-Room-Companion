#include "esphome/core/alloc_helpers.h"
#include <algorithm>
#include "onx_config_web.h"
#include "config_page.h"
#include "branding_assets.h"
#include "config_app.h"
#include "ha_browser.h"
#include "ha_discovery.h"
#include "esphome/core/hal.h"
#include "panel_web.h"
#include "request_diagnostics.h"
#include "esphome/components/wifi/wifi_component.h"
#include "esp_system.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <array>
#include <charconv>
#include <cstring>
#include <new>

namespace esphome::onx_config_web {
namespace {
// Live camera view (Room Companion): the dashboard stream's browser opens this
// page, which places a go2rtc player at the camera frame's position (u: the
// player address; x, y, w, h: percent of the screen). The browser only lets a
// page on the local network embed go2rtc, so the panel serves it.
constexpr char CAMERA_PAGE[] =
    "<!doctype html><meta charset=utf-8><meta name=viewport content=\"width=device-width,initial-scale=1\"><title>Camera</title>"
    "<style>html,body{margin:0;height:100%;background:#000;overflow:hidden}"
    "iframe{position:fixed;left:0;top:0;width:100%;height:100%;border:0;background:#000}</style>"
    "<iframe id=f allow=autoplay scrolling=no></iframe><script>"
    "const q=new URLSearchParams(location.search),f=document.getElementById('f'),u=q.get('u')||'';"
    "for(const[k,p]of[['x','left'],['y','top'],['w','width'],['h','height']]){const v=parseFloat(q.get(k));if(isFinite(v))f.style[p]=v+'%'}"
    // r: full screen on a portrait screen, the player turned by r degrees.
    "const r=parseFloat(q.get('r'));if(r){Object.assign(f.style,{left:'50%',top:'50%',width:'100vh',height:'100vw',transform:'translate(-50%,-50%) rotate('+r+'deg)'})}"
    "if(/^https?:\\/\\//i.test(u))f.src=u;</script>";
class RequestTrace {
 public:
  explicit RequestTrace(RequestMethod method) {
    retained_request.magic = 0;
    retained_request.at_ms = millis();
    retained_request.route = RequestRoute::UNKNOWN;
    retained_request.method = method;
    retained_request.completed = false;
    retained_request.entry_stack_bytes = 0;
    retained_request.exit_stack_bytes = 0;
    retained_request.magic = REQUEST_DIAGNOSTICS_MAGIC;
  }

  void route(std::string_view url) {
    for (auto value = static_cast<uint8_t>(RequestRoute::ROOT);
         value < static_cast<uint8_t>(RequestRoute::OTHER); ++value) {
      const auto candidate = static_cast<RequestRoute>(value);
      if (url == route_name(candidate)) {
        retained_request.route = candidate;
        break;
      }
    }
    if (retained_request.route == RequestRoute::UNKNOWN) retained_request.route = RequestRoute::OTHER;
    retained_request.entry_stack_bytes = uxTaskGetStackHighWaterMark(nullptr);
  }

  ~RequestTrace() {
    retained_request.exit_stack_bytes = uxTaskGetStackHighWaterMark(nullptr);
    retained_request.completed = true;
  }
};
}  // namespace

static bool number(const std::string &text, unsigned &value) {
  auto result = std::from_chars(text.data(), text.data() + text.size(), value);
  return result.ec == std::errc{} && result.ptr == text.data() + text.size();
}
void ConfigWeb::setup() {
  if (esp_reset_reason() == ESP_RST_PANIC && retained_request.magic == REQUEST_DIAGNOSTICS_MAGIC) {
    previous_request = retained_request;
    ESP_LOGW("onx.httpd", "Previous request: %s %s at %u ms, completed=%u, stack low-water marks=%u/%u bytes (entry/exit)",
             method_name(previous_request.method), route_name(previous_request.route),
             static_cast<unsigned>(previous_request.at_ms), static_cast<unsigned>(previous_request.completed),
             static_cast<unsigned>(previous_request.entry_stack_bytes),
             static_cast<unsigned>(previous_request.exit_stack_bytes));
  }
  retained_request.magic = 0;
  nonce_ = str_sprintf("%08x%08x%08x%08x", random_uint32(), random_uint32(), random_uint32(), random_uint32());
  auto *base = web_server_base::global_web_server_base;
  base->add_handler(this);
  base->init();
}
bool ConfigWeb::canHandle(AsyncWebServerRequest *request) const {
  std::array<char, AsyncWebServerRequest::URL_BUF_SIZE> buffer;
  const auto url = request->url_to(buffer);
  // Keep captive-portal routing during provisioning, and make HA Visit's root
  // address open our app after Wi-Fi connects. Do not expose the generic server
  // entity-control endpoints alongside the configuration app.
  if (wifi::global_wifi_component != nullptr && wifi::global_wifi_component->is_connected()) return true;
  return url == "/panel/favicon.svg" || url == "/panel/fixtse-logo.png" || url == "/panel" || url == "/panel/" || url == "/panel/api" || url == "/panel/result" || url == "/panel/ha.js" || url == "/panel/app.js" || url == "/panel/panel.js" || url == "/panel/camera";
}
void ConfigWeb::respond_(AsyncWebServerRequest *request, int code, const char *data, size_t size) {
  auto *response = request->beginResponse(code, "application/json", reinterpret_cast<const uint8_t *>(data), size);
  response->addHeader("Cache-Control", "no-store");
  // ESPHome 2026.10's IDF wrapper defaults unsupported status codes to 500.
  // Preserve our asynchronous protocol and meaningful client error responses.
  switch (code) {
    case 202: httpd_resp_set_status(*request, "202 Accepted"); break;
    case 403: httpd_resp_set_status(*request, "403 Forbidden"); break;
    case 405: httpd_resp_set_status(*request, "405 Method Not Allowed"); break;
    case 413: httpd_resp_set_status(*request, "413 Content Too Large"); break;
    case 429: httpd_resp_set_status(*request, "429 Too Many Requests"); break;
    default: break;
  }
  request->send(response);
}
void ConfigWeb::handleRequest(AsyncWebServerRequest *request) {
  const auto method = request->method();
  RequestTrace trace(method == HTTP_GET ? RequestMethod::GET :
                     method == HTTP_POST ? RequestMethod::POST : RequestMethod::OTHER);
  std::array<char, AsyncWebServerRequest::URL_BUF_SIZE> buffer;
  const auto url = request->url_to(buffer);
  trace.route(std::string_view(url.c_str(), url.size()));
  if (request->method() == HTTP_GET && (url == "/panel/fixtse-logo.png" || url == "/panel/favicon.svg")) {
    const bool logo = url == "/panel/fixtse-logo.png";
    auto *response = request->beginResponse(200, logo ? "image/png" : "image/svg+xml",
        logo ? FIXTSE_LOGO : reinterpret_cast<const uint8_t *>(PANEL_FAVICON),
        logo ? sizeof(FIXTSE_LOGO) : sizeof(PANEL_FAVICON) - 1);
    response->addHeader("Cache-Control", "public, max-age=86400");
    request->send(response);
    return;
  }
  if (url == "/panel/camera" && request->method() == HTTP_GET) {
    auto *response = request->beginResponse(200, "text/html; charset=utf-8",
        reinterpret_cast<const uint8_t *>(CAMERA_PAGE), sizeof(CAMERA_PAGE) - 1);
    response->addHeader("Cache-Control", "public, max-age=3600");
    request->send(response);
    return;
  }
  if ((url == "/panel/ha.js" || url == "/panel/app.js" || url == "/panel/panel.js") && request->method() == HTTP_GET) {
    const char *asset = url == "/panel/ha.js" ? HA_BROWSER_JS : url == "/panel/panel.js" ? PANEL_JS : CONFIG_APP_JS;
    auto *response = request->beginResponse(200, "text/javascript; charset=utf-8",
        reinterpret_cast<const uint8_t *>(asset), std::strlen(asset));
    response->addHeader("Cache-Control", "no-store");
    request->send(response);
    return;
  }
  if ((url == "/" || url == "/panel" || url == "/panel/") && request->method() == HTTP_GET) {
    const char *token = std::strstr(CONFIG_PAGE, "__ONX_TOKEN__");
    if (token == nullptr) { respond_(request, 500, "{\"error\":\"Page template unavailable\"}"); return; }
    auto *response = request->beginResponse(200, "text/html; charset=utf-8");
    response->addHeader("Cache-Control", "no-store");
    response->addHeader("X-Content-Type-Options", "nosniff");
    response->addHeader("Referrer-Policy", "no-referrer");
    // IDF sends these synchronously. Keep the large template in flash and inject
    // only the small nonce, instead of making two full internal-heap copies.
    if (httpd_resp_send_chunk(*request, CONFIG_PAGE, token - CONFIG_PAGE) != ESP_OK ||
        httpd_resp_send_chunk(*request, nonce_.data(), nonce_.size()) != ESP_OK ||
        httpd_resp_send_chunk(*request, token + 13, std::strlen(token + 13)) != ESP_OK) return;
    httpd_resp_send_chunk(*request, nullptr, 0);
    return;
  }
  if (url == "/panel/result" && request->method() == HTTP_GET) {
    unsigned ticket;
    if (!number(request->arg("ticket"), ticket)) { respond_(request, 400, "{\"error\":\"Invalid ticket\"}"); return; }
    LockGuard lock(mutex_);
    for (const auto &result : results_)
      if (result.first == ticket) { respond_(request, 200, result.second.data(), result.second.size()); return; }
    respond_(request, 202, "{\"pending\":true}");
    return;
  }
  if (url != "/panel/api" || request->method() != HTTP_POST) { respond_(request, 405, "{\"error\":\"Method not allowed\"}"); return; }
  const auto token = request->get_header("X-Onx-Token");
  const auto origin = request->get_header("Origin");
  const auto host = request->get_header("Host");
  if (!token.has_value() || *token != nonce_ || !origin.has_value() || !host.has_value() ||
      (*origin != "http://" + *host && *origin != "https://" + *host)) {
    respond_(request, 403, "{\"error\":\"Reload this page to authorize configuration\"}"); return;
  }
  if (request->contentLength() > 8192) { respond_(request, 413, "{\"error\":\"Request too large\"}"); return; }
  // Keep the request's string fields off the HTTP server task stack.
  std::unique_ptr<Query> incoming(new (std::nothrow) Query);
  if (!incoming) {
    respond_(request, 429, "{\"error\":\"Configuration busy; retry shortly\"}");
    return;
  }
  Query &query = *incoming;
  query.clock_seconds_ring = request->arg("clock_seconds_ring");
  query.hold_cue = request->arg("hold_cue");
  query.assist_mute_media = request->arg("assist_mute_media");
  query.assist_satellite = request->arg("assist_satellite");
  query.assist_close = request->arg("assist_close");
  query.assist_countdown = request->arg("assist_countdown");
  query.clock_temperature = request->arg("clock_temperature");
  query.clock_humidity = request->arg("clock_humidity");
  query.clock_layout = request->arg("clock_layout");
  query.notifications_cover_timers = request->arg("notifications_cover_timers");
  query.gestures = request->arg("gestures");
  query.orientation = request->arg("orientation");
  query.idle_view = request->arg("idle_view");
  query.timer_hidden = request->arg("timer_hidden");
  query.playlists = request->arg("playlists"); query.rooms = request->arg("rooms");
  query.cover_presets_enabled = request->arg("cover_presets_enabled");
  query.cover_presets = request->arg("cover_presets");
  query.data = request->arg("data"); query.total = request->arg("total");
  query.op = request->arg("op"); query.entity = request->arg("entity"); query.action = request->arg("action");
  query.name = request->arg("name"); query.area = request->arg("area");
  query.action_name = request->arg("action_name"); query.type = request->arg("type");
  query.icon = request->arg("icon"); query.icon_override = request->arg("icon_override");
  query.search = request->arg("q"); query.domain = request->arg("domain");
  query.brightness = request->arg("brightness"); query.standby = request->arg("standby");
  query.sensitivity = request->arg("sensitivity"); query.sleep_enabled = request->arg("sleep_enabled");
  query.sleep_start = request->arg("sleep_start"); query.sleep_end = request->arg("sleep_end");
  query.sleep_timeout = request->arg("sleep_timeout");
  query.secondary=request->arg("secondary");query.secondary_text=request->arg("secondary_text");query.sensor_graph=request->arg("sensor_graph");
  query.show_ampm=request->arg("show_ampm");
  query.date_format = request->arg("date_format"); query.hour_format = request->arg("hour_format");
  query.background_color = request->arg("background_color");
  query.media_color = request->arg("media_color"); query.standby_scope = request->arg("standby_scope");
  unsigned slot = 0, offset = 0;
  if (query.rooms.size()>4096 || query.cover_presets_enabled.size()>1 || query.cover_presets.size()>31 || query.background_color.size()>7 || query.data.size()>16384 || query.total.size()>6 || query.clock_seconds_ring.size()>1 || query.hold_cue.size()>1 || query.assist_mute_media.size()>1 || query.assist_satellite.size()>128 || query.assist_close.size()>2 || query.assist_countdown.size()>1 || query.clock_temperature.size()>128 || query.clock_humidity.size()>128 || query.clock_layout.size()>2 || query.notifications_cover_timers.size()>1 || query.orientation.size()>3 || query.gestures.size()>1600 || query.idle_view.size()>5 || query.timer_hidden.size()>1 || query.playlists.size()>2048 || query.secondary.size()>128 || query.secondary_text.size()>160 || query.sensor_graph.size()>1 || query.show_ampm.size()>1 || query.date_format.size() > 11 || query.hour_format.size() > 2 || query.media_color.size() > 7 || query.standby_scope.size() > 5 || query.icon.size() > 80 || query.icon_override.size() > 1 || query.op.size() > 16 || query.entity.size() > 128 || query.action.size() > 128 ||
      query.search.size() > 128 || query.domain.size() > 32 ||
      query.brightness.size() > 3 || query.standby.size() > 3 || query.sensitivity.size() > 1 ||
      query.sleep_enabled.size() > 1 || query.sleep_start.size() > 5 || query.sleep_end.size() > 5 || query.sleep_timeout.size() > 4 ||
      query.name.size() > 192 || query.area.size() > 192 || query.action_name.size() > 192 || query.type.size() > 32 ||
      (request->hasArg("slot") && (!number(request->arg("slot"), slot) || slot >= 250)) ||
      (request->hasArg("offset") && (!number(request->arg("offset"), offset) || offset > 100000))) {
    respond_(request, 400, "{\"error\":\"Invalid configuration request\"}"); return;
  }
  query.slot = request->hasArg("slot") ? static_cast<int>(slot) : -1; query.offset = offset;
  LockGuard lock(mutex_);
  if (pending_.size() >= 4) { respond_(request, 429, "{\"error\":\"Configuration busy; retry shortly\"}"); return; }
  query.ticket = ++next_ticket_;
  pending_.push_back(std::move(incoming));
  respond_(request, 202, "{\"ticket\":" + std::to_string(next_ticket_) + "}");
}
void ConfigWeb::loop() {
  discovery_.poll();
  immich_discovery_.poll();
  std::unique_ptr<Query> pending;
  // One device-initiated request per loop, interleaved with web requests so the
  // page can poll progress while a preset applies.
  if (!internal_.empty() && handler_) {
    Query internal = std::move(internal_.front()); internal_.pop_front();
    Body body = take_result_(handler_(internal));
    // Internal requests (preset slot saves) return short status objects.
    if (internal_result_) internal_result_(internal, std::string(body.data(), std::min<size_t>(body.size(), 512)));
  }
  {
    LockGuard lock(mutex_);
    if (pending_.empty() || !handler_) return;
    pending = std::move(pending_.front()); pending_.pop_front();
  }
  // NVS, entity subscriptions, and LVGL always run in the ESPHome main task.
  const Query &query = *pending;
  Body body = take_result_(query.op == "ha_discover" ? discovery_.response(query.search == "refresh", millis())
                              : query.op == "if_discover" ? immich_discovery_.response(query.search == "refresh", millis())
                              : handler_(query));
  LockGuard lock(mutex_);
  results_.emplace_back(query.ticket, std::move(body));
  while (results_.size() > 4) results_.pop_front();
}
Body ConfigWeb::take_result_(std::string &&result) {
  if (result == LARGE_BODY_MARKER) {
    Body body;
    body.swap(large_body());
    return body;
  }
  return Body(result.data(), result.size());
}
}  // namespace esphome::onx_config_web
