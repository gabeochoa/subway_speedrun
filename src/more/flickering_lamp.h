#pragma once
// One lamp here and there that cannot quite stay on, with its light on the floor going with it. Each one is a real
// tube in the ceiling, and each one fails in its own way: one sputters often, one only now and then.

namespace flickering_lamp {
struct Tube { const char *zone; float x, d, y, dx, dz, every, phase; };
static constexpr Tube TUBES[] = {
    {"hall", -18.27f, 34.38f, 11.85f, -1.19f, .42f, 6, 0},
    {"strip", -35.61f, 103.92f, 14.34f, -1.19f, .42f, 9, 3},
    {"bway_down", -33.70f, 73.94f, 10.38f, -.64f, -1.8f, 7, 5},
    {"l", -56.34f, -2.84f, 3.09f, 1.91f, 0, 11, 2},
    {"link", 9.15f, 42.16f, 12.06f, -.5f, -1.16f, 8, 7},
    {"main", 63.55f, 9.26f, 10.62f, -1.04f, .61f, 13, 1},
    {"lex_down", 39.12f, 88.20f, 9.61f, -2.32f, .22f, 10, 6},
    {"west", -24.87f, -.29f, 8.04f, -1.76f, 0, 5, 4},
    {"out_15", 62.53f, 67.10f, 12.59f, -1.0f, .59f, 12, 8},
};

// Mostly on. Then a bad second or two, striking and dropping out faster than you can count.
static float level(const Tube &t, float time) {
  const float cycle = std::fmod(time + t.phase * 1.7f, t.every * 2.5f);
  if (cycle > .7f) return .96f + .04f * std::sin(time * 47);
  const auto step = static_cast<uint32_t>((time + t.phase * 31) * 9);
  const float luck = Crowd::share(Crowd::scramble(step * 2654435761u + static_cast<uint32_t>(t.phase * 977)), 0);
  const float easing = std::clamp(std::min(cycle, .7f - cycle) * 6, 0.f, 1.f);
  return 1 - easing * (luck < .38f ? .55f : luck < .62f ? .28f : .05f);
}
}  // namespace flickering_lamp

static Idea flickering_lamp_idea{{
    .name = "flickering_lamp",
    .about = "One lamp here and there that flickers", .part = true,
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          if (flickering_lights <= 0 || !g.riding() || g.station->name != "union_sq") return;  // these tubes are Union Sq tubes, by coordinate
          for (const flickering_lamp::Tube &t : flickering_lamp::TUBES) {
            const Game::Place p = g.place(t.zone, t.x, t.d);
            if (!seen[p.zone] || std::hypot(p.at.x - v.cam.position.x, p.at.z - v.cam.position.z) > 45) continue;
            const float out = 1 - flickering_lamp::level(t, g.you.time);
            if (out < .03f) continue;
            const float len = std::hypot(t.dx, t.dz), ux = t.dx / len, uz = t.dz / len;
            const float half = len / 2 + .38f;
            auto corner = [&](float along, float side, float y) { return raylib::Vector3{p.at.x + ux * along - uz * side, y, p.at.z + uz * along + ux * side}; };
            g.sprites.quad({corner(-half, -.12f, t.y - .055f), corner(half, -.12f, t.y - .055f), corner(half, .12f, t.y - .055f), corner(-half, .12f, t.y - .055f)}, {.10f, .10f, .09f, out / (out + .035f), 0}); // a lit tube is far brighter than white, so most of it has to go
            const float r = 2.1f;
            g.sprites.quad({{{p.at.x - r, p.at.y + .025f, p.at.z - r}, {p.at.x + r, p.at.y + .025f, p.at.z - r}, {p.at.x + r, p.at.y + .025f, p.at.z + r}, {p.at.x - r, p.at.y + .025f, p.at.z + r}}}, {0, 0, 0, .42f * out, 0}, Sprites::SOFT);
          }
        },
}};
