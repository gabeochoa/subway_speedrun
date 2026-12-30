#pragma once
// Candy is always a little kid, and usually on a train: a ten year old with a clear tub of it and a school backpack,
// walking the aisle of one car, stopping, turning round and working back. Not every train, and never in the hall.
namespace candy_kid { inline float x = 0, y = 0, z = 0, yaw = 0; inline size_t zone = 0; inline bool have = false; inline size_t train = SIZE_MAX; }
static Idea candy_seller({
    .name = "candy_seller",
    .about = "A kid selling candy on the train", .part = true,
    .people =
        [](Game &g, std::vector<CrowdView::Seat> &out) {
          if (!g.riding()) return;
          for (size_t t = 0; t < g.floor->trains.size(); t++) {
            const Berth &b = g.floor->trains[t];
            const Train::Visit *v = g.trip.trains[t].visit(g.trip.clock);
            if (!v || std::fabs(g.gone[t]) > 400) continue;
            const uint32_t dice = Crowd::scramble(g.options.seed.number() * 104729 + static_cast<uint32_t>(t * 64 + static_cast<size_t>(v - g.trip.trains[t].visits.data())) + 8477);
            if (Crowd::share(dice, 3) > .25f) continue;  // a quarter of the trains
            const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
            const int k = static_cast<int>(dice % static_cast<uint32_t>(b.cars));
            const Stand stopped = b.car_at(k, car), now = b.car_at(k, car, g.gone[t]);
            const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
            const float since = g.trip.clock - (v->due - 14) + Crowd::share(dice, 4) * 30, u = std::sin(since * .16f);
            const float ahead = car.pitch / 2 + u * (car.pitch / 2 - 2.2f);
            const Spot a = stopped.at.at(.12f, ahead), c = now.at.at(.12f, ahead);
            const float going = std::cos(since * .16f);
            if (g.gone[t] == 0 && (candy_kid::train == SIZE_MAX || candy_kid::train == t)) candy_kid::train = t, candy_kid::x = c.x + shift.x, candy_kid::y = now.y + now.tilt * ahead, candy_kid::z = c.z + shift.z, candy_kid::yaw = now.at.turn + (going >= 0 ? PI_F : 0.f), candy_kid::zone = static_cast<size_t>(b.zone), candy_kid::have = true;
            out.push_back({a.x, now.y + now.tilt * ahead, a.z, now.at.turn + (going >= 0 ? PI_F : 0.f), std::fmod(std::fabs(since) * 2.2f, 1.f) * 24, 0, CrowdView::KEYS,
                           static_cast<float>(g.view.named("Zzz_Child_01")) + .550096f, c.x - a.x + shift.x, c.z - a.z + shift.z});
          }
        },
    .things = [](Game &g, const View &, const Zones &) {
      g.station->rooms.piece("candy_seller").placed.clear();
      if (!g.riding()) return;
      for (const CrowdView::Seat &s : g.view.close_up()) {
        if (std::fabs(s.who - (static_cast<float>(g.view.named("Zzz_Child_01")) + .550096f)) > .00001f) continue;
        const CrowdView::Hold h = g.view.hold(s, false);
        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
        g.station->rooms.piece("candy_seller").placed.push_back(p);
      }
    }});

// For looking at the kid: a seat's eye view down the aisle. Off unless somebody asks.
static Idea candy_camera({.name = "candy_camera",
                          .about = "A camera down the aisle from the candy kid", .terminal = true,
                          .camera = [](Game &g, View &v, Zones &seen) {
                            if (!candy_kid::have) return;
                            seen = g.floor->sees[candy_kid::zone];
                            const float si = std::sin(candy_kid::yaw), co = std::cos(candy_kid::yaw);
                            v.cam.position = {candy_kid::x + si * 1.9f + co * .45f, candy_kid::y + 1.25f, candy_kid::z + co * 1.9f - si * .45f};
                            v.cam.target = {candy_kid::x, candy_kid::y + .75f, candy_kid::z};
                            v.cam.up = {0, 1, 0};
                            v.aim();
                          },
                          .usual = 0});
