#pragma once
// The station's own cameras, for anybody who wants to watch somebody through them. The domes
// that already hang in the station are where the pictures come from, nowhere else. A camera
// holds its picture: it does not follow you about, and at most a motor turns it slowly and
// evenly when you are getting to the edge. The cut comes when you leave the picture, and the
// camera you just left is not picked straight back, so it never goes back and forth.
#include "daily.h"
#include "more.h"

#include <ctime>

namespace station_cameras {

struct Subject {
  raylib::Vector3 at;  // where they really are, at their feet
  float x = 0, z = 0;  // and on the plan
  size_t zone = 0;
  float vx = 0, vz = 0;
};

struct Cameras {
  int at = -1, was = -1;             // which dome, counting the station's own list
  float yaw = 0, pitch = 0;          // where it is looking. It stays there
  float last = -999, hint = 0, cut_at = -999;
  Subject who{{}, 0, 0, 0, 0, 0};
  std::map<int, float> blind_until;  // domes the depth said could not see them, and until when
  float checked = -999;
  bool visible = true, checked_cut = false;
  int settled = 0, rejected = 0, blind_run = 0;  // cuts a body stood in, and domes thrown away for a floor in the way
  std::string date;

  void cut() { at = was = -1, last = -999, blind_until.clear(), settled = rejected = 0; }
  bool showing() const { return at >= 0; }

  // Puts the view in a dome that can see them, or says no if none can. clock is the trip's, so
  // winding a replay a long way is a cut and not a long slow turn.
  template <class G> bool frame(G &g, View &v, Zones &seen, const Subject &who, float clock) {
    const FloorPlan &f = *g.floor;
    const auto &domes = g.station->rooms.piece("dome_cam").placed;
    if (domes.empty() || who.zone >= f.zones.size()) return false;
    {  // New York's day, and asked every time: localtime made the same on_day another date in another time zone
      const std::string day = daily::today().seed();
      date = day.substr(0, 4) + "-" + day.substr(4, 2) + "-" + day.substr(6, 2);
    }
    // Right under the ceiling the dome hangs from, as the plan measured it.
    auto eye = [&](int i) { const Placed &q = domes[static_cast<size_t>(i)]; return raylib::Vector3{q.x, q.y - .40f, q.z}; };
    auto zone_of = [&](int i) { return static_cast<size_t>(domes[static_cast<size_t>(i)].own) - 1; };
    auto angles = [](raylib::Vector3 from, raylib::Vector3 to) {
      const float dx = to.x - from.x, dz = to.z - from.z;
      return std::pair{std::atan2(dx, dz), std::atan2(to.y - from.y, std::hypot(dx, dz))};
    };
    this->who = who;
    const raylib::Vector3 body{who.at.x, who.at.y + .85f, who.at.z};
    const float dt = clock - last;
    last = clock, hint = std::max(0.f, hint - std::clamp(dt, 0.f, .2f));

    auto lost = [&] {
      if (at < 0 || at >= static_cast<int>(domes.size()) || dt < -.01f || dt > 1) return true;
      if (!f.sees[zone_of(at)][who.zone] && zone_of(at) != who.zone) return true;
      const raylib::Vector3 from = eye(at);
      const float distance = std::hypot(body.x - from.x, body.z - from.z);
      const auto [want_yaw, want_pitch] = angles(from, body);
      return distance < 2.8f || distance > 36 || std::fabs(std::remainder(want_yaw - yaw, 2 * PI_F)) > .80f || std::fabs(want_pitch - pitch) > .45f;
    };
    if (lost()) {
      int best = -1;
      float score = 1e9f;
      const float speed = std::hypot(who.vx, who.vz);
      for (int i = 0; i < static_cast<int>(domes.size()); i++) {
        const Placed &q = domes[static_cast<size_t>(i)];
        if (q.own <= 0 || blind_until[i] > clock) continue;
        const size_t zone = zone_of(i);
        if (zone >= f.zones.size() || (!f.sees[zone][who.zone] && zone != who.zone)) continue;
        const raylib::Vector3 from = eye(i);
        const float distance = std::hypot(body.x - from.x, body.z - from.z), over = from.y - who.at.y;
        if (distance < 4 || distance > 32 || over < 1.4f || over > 6.5f) continue;
        // In its own part of the station the plan can say whether a wall is in the way. A column
        // or two along the line is what a station looks like, a wall is not.
        float blocked = 0;
        if (zone == who.zone) {
          const int steps = std::max(1, static_cast<int>(distance / .4f));
          for (int k = 1; k < steps; k++) blocked += !f.walkable((q.x - q.sx) + (who.x - (q.x - q.sx)) * static_cast<float>(k) / steps, (q.z - q.sz) + (who.z - (q.z - q.sz)) * static_cast<float>(k) / steps);
          blocked /= static_cast<float>(steps);
          if (blocked > .35f) continue;
        }
        const float ahead = speed > .3f ? ((from.x - body.x) * who.vx + (from.z - body.z) * who.vz) / (distance * speed) : 0;
        const float want = std::fabs(distance - 7.5f) * 1.2f + (zone == who.zone ? 0 : 18) + blocked * 22 - ahead * 3 + (i == was || i == at ? 30 : 0) + std::max(0.f, 2.4f - over) * 4;
        if (want < score) score = want, best = i;
      }
      if (best < 0 && at < 0) return false;
      was = at;
      if (best >= 0) at = best;
      // Aimed so they are near the middle as it cuts in, a step ahead of them and no more, and
      // then it holds still while they walk across it.
      raylib::Vector3 aim{body.x + who.vx * .6f, body.y, body.z + who.vz * .6f};
      if (std::hypot(aim.x - eye(at).x, aim.z - eye(at).z) < 5) aim = body;
      std::tie(yaw, pitch) = angles(eye(at), aim);
      pitch = std::clamp(pitch, -40 * DEG2RAD, -25 * DEG2RAD);  // down at the tops of heads, never level like a held phone
      g.fresh = true, cut_at = clock, checked = -999, checked_cut = false, visible = true, blind_run = 0;  // a cut, so nothing smears across it
    }

    if (dt > 0 && dt <= .2f) {
      // The motor, and only near the edge: a fixed rate, a wide dead middle, no catching up.
      const auto [want_yaw, want_pitch] = angles(eye(at), body);
      auto turn = [](float &angle, float err, float dead, float rate, float dt) {
        if (std::fabs(err) > dead) angle += std::copysign(std::min(std::fabs(err) - dead, rate * dt), err);
      };
      turn(yaw, std::remainder(want_yaw - yaw, 2 * PI_F), .20f, .07f, dt);
      turn(pitch, std::clamp(want_pitch, -40 * DEG2RAD, -25 * DEG2RAD) - pitch, .12f, .035f, dt);
    }
    const raylib::Vector3 from = eye(at);
    v.cam.position = from;
    v.cam.target = {from.x + std::sin(yaw) * std::cos(pitch), from.y + std::sin(pitch), from.z + std::cos(yaw) * std::cos(pitch)};
    v.cam.up = {0, 1, 0}, v.cam.fovy = 68;  // wide, so a steep look still shows where they go
    v.aim();
    seen = f.sees[zone_of(at)];
    seen.set(who.zone);
    g.view.whole = true;
    return true;
  }

  // What the recorder burns into the picture: which camera, the date, and the time. The time is
  // the station's, worked back from the 7:05, so it says 19:05:00 as your train goes.
  template <class G> void burnt(G &g, Hud &h, float w, float high, const char *way_back = "") {
    if (at < 0) return;
    const FloorPlan &f = *g.floor;
    const auto &domes = g.station->rooms.piece("dome_cam").placed;
    if (at >= static_cast<int>(domes.size())) return;
    const size_t zone = static_cast<size_t>(domes[static_cast<size_t>(at)].own) - 1;
    std::string where = zone < f.place.size() && f.place[zone] >= 0 ? f.places[static_cast<size_t>(f.place[zone])] : zone < f.zones.size() ? f.zones[zone] : "";
    for (char &c : where) c = c == '_' || c == '(' || c == ')' ? ' ' : static_cast<char>(std::toupper(c));
    const std::string station = g.station->name == "times_sq" ? "TIMES SQ-42 ST" : g.station->name == "union_sq" ? "14 ST-UNION SQ" : g.station->name == "fulton_st" ? "FULTON ST" : "STATION";
    const int seconds = std::max(0, 19 * 3600 + 5 * 60 + static_cast<int>(std::floor(g.trip.clock - g.trip.leaves)));
    const std::string which = std::format("{}  CAM {:03}  {}", station, at + 1, where);
    const std::string when = std::format("{}  {:02}:{:02}:{:02}", date, seconds / 3600 % 24, seconds / 60 % 60, seconds % 60);
    auto say = [&](const std::string &words, float x, float y, float size) {
      h.write(h.plain, words, x + 2, y + 2, size, {0, 0, 0, 220});
      h.write(h.plain, words, x, y, size, {238, 240, 238, 255});
    };
    say(which, 34, 28, 31);
    say(when, w - 34 - h.wide(h.plain, when, 31), 28, 31);
    {
      auto on_screen = [&](raylib::Vector3 q) {
        const View &v = g.menu.view;
        const raylib::Matrix &m = v.vp;
        const float depth = m.m3 * q.x + m.m7 * q.y + m.m11 * q.z + m.m15;
        const float x = (m.m0 * q.x + m.m4 * q.y + m.m8 * q.z + m.m12) / depth * .5f * v.aspect, y = (m.m1 * q.x + m.m5 * q.y + m.m9 * q.z + m.m13) / depth * .5f, r = std::hypot(x, y);
        float s = r;
        for (int k = 0; k < 8; k++) s -= (s * (1 + g.film.bend1 * s * s + g.film.bend2 * s * s * s * s) * g.film.zoom - r) / ((1 + 3 * g.film.bend1 * s * s + 5 * g.film.bend2 * s * s * s * s) * g.film.zoom);
        const float k = r > 1e-5f ? s / r : 1 / g.film.zoom;
        return std::tuple{raylib::Vector2{(x * k / v.aspect + .5f) * w, (1 - (y * k + .5f)) * high}, depth, raylib::Vector2{x / v.aspect + .5f, y + .5f}};
      };
      const auto [feet, depth, raw] = on_screen(who.at);
      const auto [head, _d, _r] = on_screen({who.at.x, who.at.y + 1.82f, who.at.z});
      if ((!checked_cut || g.trip.clock - checked >= .5f) && depth > .5f) {
        // The plan says a dome is in a part of the station that can be seen from another. The
        // depth of the picture just drawn says whether this dome can see this body, or only the
        // floor over it. Blind as it cuts in, or blind for a second after, and it is thrown away
        // for a while and the next frame cuts. Walking behind a column is briefer than that.
        checked = g.trip.clock, visible = false;
        GLint was_read = 0, was_draw = 0;
        glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &was_read), glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING, &was_draw);
        glBindFramebuffer(GL_READ_FRAMEBUFFER, g.film.scene.read);
        int seen_at = 0;
        for (float up : {.3f, .8f, 1.3f, 1.65f}) {
          bool this_high = false;
          const auto [at_px, want, uv] = on_screen({who.at.x, who.at.y + up, who.at.z});
          (void)at_px;
          for (int dx : {-24, -16, -8, 0, 8, 16, 24}) {  // across the body, not just its middle line
            float d = 1;
            const int px = std::clamp(static_cast<int>(uv.x * g.film.scene.w) + dx, 0, g.film.scene.w - 1), py = std::clamp(static_cast<int>(uv.y * g.film.scene.h), 0, g.film.scene.h - 1);
            glReadPixels(px, py, 1, 1, GL_DEPTH_COMPONENT, GL_FLOAT, &d);
            const float distance = 2 * View::FAR * View::NEAR / ((View::FAR + View::NEAR) - (2 * d - 1) * (View::FAR - View::NEAR));
            this_high |= distance > want - 1.1f && distance < want + 1.6f;
          }
          seen_at += this_high;
        }
        visible = seen_at >= 3;  // a head in a stair well is not a body in the picture
        glBindFramebuffer(GL_READ_FRAMEBUFFER, static_cast<GLuint>(was_read)), glBindFramebuffer(GL_DRAW_FRAMEBUFFER, static_cast<GLuint>(was_draw));
        if (visible) blind_run = 0;
        else if (!checked_cut || ++blind_run >= 2) blind_until[at] = g.trip.clock + 8, rejected++, at = -1;
        if (visible && !checked_cut) checked_cut = true, settled++;
      }
      if (at < 0) return;
      if (g.trip.clock - cut_at < 1.5f && depth > .5f && visible) {
        const float fade = std::clamp((1.5f - (g.trip.clock - cut_at)) / .35f, 0.f, 1.f);
        const raylib::Color ink{238, 240, 238, static_cast<unsigned char>(235 * fade)};
        const float half = std::max(26.f, std::fabs(feet.y - head.y) * .24f), top = head.y - 14, bottom = feet.y + 12, x = (feet.x + head.x) / 2, arm = std::min(34.f, half * .8f);
        for (const auto &[cx, cy, sx, sy] : {std::array{x - half, top, 1.f, 1.f}, {x + half, top, -1.f, 1.f}, {x - half, bottom, 1.f, -1.f}, {x + half, bottom, -1.f, -1.f}})
          raylib::DrawLineEx({cx * h.u, cy * h.u}, {(cx + sx * arm) * h.u, cy * h.u}, 2.5f * h.u, ink), raylib::DrawLineEx({cx * h.u, cy * h.u}, {cx * h.u, (cy + sy * arm) * h.u}, 2.5f * h.u, ink);
        const std::string name = g.watching && std::string_view(g.watching).contains("perfect") ? "Tool-assisted" : "YOU";
        h.write(h.plain, name, x - half + 2, top - 36, 27, {0, 0, 0, static_cast<unsigned char>(220 * fade)});
        h.write(h.plain, name, x - half, top - 38, 27, ink);
      }
    }
    if (hint > 0 && *way_back) say(way_back, 34, high - 66, 27);
  }
};

}  // namespace station_cameras
