#pragma once
// A heat camera. Tile and steel sit at the temperature of the room, and people glow white and yellow against them.

static Idea heat_camera_idea{{
    .name = "heat_camera",
    .about = "Heat camera",
    .things =
        [](Game &g, const View &v, const Zones &) {
          auto warm = [&](const CrowdView::Seat &s) {
            raylib::Vector3 at{s.x + s.sx, s.y + .92f, s.z + s.sz};
            const float far = std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z);
            if (far > 55 || far < .5f) return;
            at.x += (v.cam.position.x - at.x) / far * .42f, at.z += (v.cam.position.z - at.z) / far * .42f;  // in front of their own body, or the body hides it
            g.sprites.add(at, .20f, {3.4f, 3.4f, 3.4f, 1, 1}, Sprites::SOFT, 4.4f);
            g.sprites.add({at.x, s.y + 1.62f, at.z}, .10f, {3, 3, 3, 1, 1}, Sprites::SOFT, 1.2f);
          };
          for (const CrowdView::Seat &s : g.view.close_up()) warm(s);
          for (const CrowdView::Seat &s : g.view.sitters) warm(s);
          g.film.looks.push_back("heat_camera");
        },
    .usual = 0,
}};
