#pragma once
// A blackout. The tubes are dead, and the station is lit by battery lamps every so often, the red Exit signs, and
// the phones of people finding their way.

static Idea blackout_idea{{
    .name = "blackout",
    .about = "A blackout",
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          // Battery lamps hang in a rough grid over the floor you are on.
          for (float cx = std::floor((g.you.x - 36) / 9) * 9; cx < g.you.x + 36; cx += 9)
            for (float cz = std::floor((g.you.z - 36) / 9) * 9; cz < g.you.z + 36; cz += 9) {
              if (!g.floor->walkable(cx, cz)) continue;
              const size_t cell = static_cast<size_t>(g.floor->cell(cx, cz)), zone = g.floor->zone[cell];
              if (!seen[zone] || g.floor->zones[zone].starts_with("up_") || g.floor->car[zone] >= 0) continue;
              const Spot to = g.floor->shift[zone];
              const raylib::Vector3 at{cx + to.x, g.floor->rise[cell] + 2.58f, cz + to.z};
              if (std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z) > 44) continue;
              g.sprites.add(at, .16f, {10, 1.6f, .8f, 1, 1}, Sprites::SOFT);
              g.sprites.add(at, .55f, {2.4f, .7f, .45f, .55f, 1}, Sprites::SOFT);
              g.sprites.add({at.x, at.y - 1.3f, at.z}, 1.5f, {.55f, .30f, .22f, .35f, 1}, Sprites::SOFT, 1.5f);
            }
          // Phones, held up to light the way.
          auto phone = [&](const CrowdView::Seat &s) {
            if (s.who - std::floor(s.who) > .58f) return;
            raylib::Vector3 at{s.x + s.sx + std::sin(s.yaw) * .38f, s.y + 1.22f, s.z + s.sz + std::cos(s.yaw) * .38f};
            const float far = std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z);
            if (far > 40 || far < .5f) return;
            at.x += (v.cam.position.x - at.x) / far * .12f, at.z += (v.cam.position.z - at.z) / far * .12f;
            g.sprites.add(at, .055f, {1.5f, 3.5f, 10, 1, 1}, Sprites::SOFT, 1.8f);
            g.sprites.add(at, .30f, {.7f, .85f, 1.2f, .45f, 1}, Sprites::SOFT);
          };
          for (const auto &s : g.view.close_up()) phone(s);
          for (const auto &s : g.view.sitters) phone(s);
          g.film.looks.push_back("blackout");
        },
    .usual = 0,
}};
