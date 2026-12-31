#pragma once
// The way you went, drawn on the plan of each floor you walked, with the perfect run in gold.
// Each plan is cropped to the part of the station the trip used, so the lines stay readable
// instead of becoming a thread across the whole complex.

namespace route_map {

struct Dot { float x, z, y; };
std::vector<Dot> mine, perfect, floors;
std::future<std::vector<Dot>> soon;
float next = 0;
bool asked = false;
std::string whose, laid_for;

int layer(float y) { return y < 2.5f ? 0 : y < 7 ? 1 : y < 11.2f ? 2 : 3; }
Dot at(const Run &r) {
  const Spot to = r.floor->shift[r.floor->zone[r.here()]];
  return {r.you.x + to.x, r.you.z + to.z, r.floor->height(r.you.x, r.you.z)};
}
void lay_floors(const FloorPlan &f) {
  const std::string here = f.trains.empty() ? "" : f.trains[0].stop;
  if (here == laid_for && !floors.empty()) return;
  laid_for = here, floors.clear();
  for (int z = 0; z < f.h; z += 4)
    for (int x = 0; x < f.w; x += 4) {
      const size_t c = static_cast<size_t>(z * f.w + x);
      if (!f.open[c] || f.car[f.zone[c]] >= 0) continue;
      const Spot to = f.shift[f.zone[c]];
      floors.push_back({f.x0 + (static_cast<float>(x) + .5f) * FloorPlan::CELL + to.x, f.z0 + (static_cast<float>(z) + .5f) * FloorPlan::CELL + to.z, f.rise[c]});
    }
}

inline Idea idea{{
    .name = "route_map",
    .about = "the way you went, on the plan of each floor", .part = true,
    .settle = [](Game &) { if (soon.valid()) soon.wait(); },
    .start =
        [](Game &g) {
          mine.clear(), next = 0;
          const std::string trip = std::format("{}:{}:{}:{}:{}", g.options.seed.name, g.mode().id, g.options.people, g.trip.from, g.trip.to);
          if (trip != whose) whose = trip, perfect.clear(), soon = {}, asked = false;
        },
    .step =
        [](Game &g) {
          if (!asked && !g.perfect.moves.empty()) {
            asked = true;
            soon = std::async(std::launch::async, [run = g.opening, moves = g.perfect.moves, plan = *g.floor]() mutable {
              std::vector<Dot> out;
              run.floor = &plan, run.crowd.plan = &plan;
            Workers none(2);
              run.you.alone = true, run.you.moves = moves;
              float next_ = 0;
              while (run.trip.state < Trip::MADE_IT && run.trip.clock < 600) {
                run.step(none);
                if (run.trip.state == Trip::WALKING && run.inside() < 0 && run.trip.lasted() >= next_) next_ = run.trip.lasted() + .1f, out.push_back(at(run));
              }
              return out;
            });
          }
          if (soon.valid() && soon.wait_for(std::chrono::seconds(0)) == std::future_status::ready) perfect = soon.get();
          if (g.trip.state == Trip::WALKING && g.inside() < 0 && g.trip.lasted() >= next) next = g.trip.lasted() + .1f, mine.push_back(at(g));
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (soon.valid() && soon.wait_for(std::chrono::seconds(0)) == std::future_status::ready) perfect = soon.get();
          if (g.mode().chains || g.trip.state != Trip::MADE_IT || mine.size() < 20) return;
          lay_floors(*g.floor);
          bool used[4]{};
          for (const Dot &p : mine) used[layer(p.y)] = true;
          std::vector<int> layers;
          for (int i = 3; i >= 0; i--)
            if (used[i]) layers.push_back(i);
          if (layers.empty()) return;
          (void)w, (void)high;
          const float each = std::min(220.f, 640 / static_cast<float>(layers.size())), total = 92 + each * static_cast<float>(layers.size());
          const auto at = h.board(total);
          if (!at) return;
          const float wide = Hud::BOARD_WIDE, x = at->x, y = at->y;
          h.write(h.bold, "The way you went", x + 22, y + 20, 36, Hud::CHALK);
          h.box(x + 22, y + 72, 30, 6, Hud::CHALK), h.write(h.plain, "you", x + 62, y + 60, 26, Hud::SOFT);
          if (!perfect.empty()) h.box(x + 140, y + 72, 30, 6, {246, 190, 40, 255}), h.write(h.plain, "perfect run", x + 180, y + 60, 26, Hud::SOFT);
          const char *NAME[] = {g.station->name == "fulton_st" ? "A C" : laid_for.starts_with("Times") ? "Lower" : "L", "Platforms", "Mezzanine", "Street"};
          float top = y + 92;
          for (int lay : layers) {
            float ax = 1e9, az = 1e9, bx = -1e9, bz = -1e9;
            for (const Dot &p : mine)
              if (layer(p.y) == lay) ax = std::min(ax, p.x), az = std::min(az, p.z), bx = std::max(bx, p.x), bz = std::max(bz, p.z);
            ax -= 7, az -= 7, bx += 7, bz += 7;
            h.write(h.bold, NAME[lay], x + 22, top + 4, 27, Hud::SOFT);
            const float room_x = x + 18, room_y = top + 40, room_w = wide - 36, room_h = each - 48;
            const float scale = std::min(room_w / (bx - ax), room_h / (bz - az));
            const float ox = room_x + (room_w - (bx - ax) * scale) / 2, oy = room_y + (room_h - (bz - az) * scale) / 2;
            auto put = [&](const Dot &p) { return raylib::Vector2{(ox + (p.x - ax) * scale) * h.u, (oy + (p.z - az) * scale) * h.u}; };
            for (const Dot &p : floors)
              if (layer(p.y) == lay && p.x >= ax && p.x <= bx && p.z >= az && p.z <= bz) {
                const raylib::Vector2 q = put(p);
                raylib::DrawRectangleV(q, {std::max(2.f, scale * h.u), std::max(2.f, scale * h.u)}, {98, 102, 112, 255});
              }
            auto line = [&](const std::vector<Dot> &route, raylib::Color c, float thick) {
              for (size_t i = 1; i < route.size(); i++)
                if (layer(route[i].y) == lay && layer(route[i - 1].y) == lay && std::hypot(route[i].x - route[i - 1].x, route[i].z - route[i - 1].z) < 6) raylib::DrawLineEx(put(route[i - 1]), put(route[i]), thick * h.u, c);
            };
            line(perfect, {246, 190, 40, 255}, 4), line(mine, Hud::CHALK, 4.5f);
            for (const Dot &p : {mine.front(), mine.back()})
              if (layer(p.y) == lay) raylib::DrawCircleV(put(p), 8 * h.u, {28, 160, 98, 255});
            top += each;
          }
        },
}};

}  // namespace route_map
