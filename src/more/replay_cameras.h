#pragma once
// A replay through the station's own cameras, on F7. The domes that hang there, a wide lens,
// a picture a little soft and gray with the camera, the date and the time burnt into it, and a
// cut only when you leave the picture. Nothing else is on the screen, and your own footsteps
// are not on a station camera either.
#include "station_cameras.h"

namespace replay_cameras {

bool on = false, mine = false;
station_cameras::Cameras cameras;

bool showing(Game &g) { return on && g.watching && g.trip.state != Trip::RIDING; }

inline Idea idea{{
    .name = "replay_cameras",
    .about = "F7 watches a replay from the station cameras", .part = true,
    .start = [](Game &) { cameras.cut(); },
    .keys =
        [](Game &g) {
          if (!controls::pressed("cameras")) return;
          on = !on, cameras.cut(), cameras.hint = 3.5f, g.fresh = true;
        },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          if (!showing(g)) {
            if (mine) g.hud.instead = nullptr, mine = false;
            return;
          }
          const Berth::Moved real = g.where();
          const station_cameras::Subject who{{g.you.x + real.at.x, g.floor->height(g.you.x, g.you.z) + real.up, g.you.z + real.at.z}, g.you.x, g.you.z, g.floor->zone[g.here()], g.you.vx, g.you.vz};
          if (!cameras.frame(g, v, seen, who, g.trip.clock)) {
            if (mine) g.hud.instead = nullptr, mine = false;
            return;
          }
          mine = true;
          g.hud.instead = [&g](float w, float high) { cameras.burnt(g, g.hud, w, high, (controls::prompt("cameras") + "  your own eyes").c_str()); };
        },
    .people =
        [](Game &g, std::vector<CrowdView::Seat> &) {
          if (mine && showing(g)) g.view.you.rest = CrowdView::BUSY + g.you.stopped, g.view.you.idle = 13;  // phone at the chest, the way it was filmed
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (!mine || !showing(g)) return;
          g.film.shutter = .12f;  // a station camera does not smear the way a phone in a hand does
          g.film.looks.push_back("replay_cameras");
          if (const auto held = g.view.phone(g.view.you)) {  // and the phone itself, in that hand
            const CrowdView::Seat &s = g.view.you;
            const float si = std::sin(s.yaw), co = std::cos(s.yaw);
            Placed p{s.x + s.sx + held->at.x * co + held->at.z * si, s.y + held->at.y, s.z + s.sz - held->at.x * si + held->at.z * co, s.yaw + held->twist};
            p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
            g.station->rooms.piece("phone").placed.push_back(p);
          }
        },
    .heard =
        [](Game &g, Sounds &, Sounds::Moment &m) {
          if (!mine || !showing(g)) return;
          m.mine = 0, m.crowds *= .35f, m.trains *= .45f, m.count = m.go = m.made_it = false;
        },
}};

}  // namespace replay_cameras
