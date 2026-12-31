#pragma once
// E makes a short vertical clip of your run. The chest camera fills the top, the plan draws your
// path underneath, as loud as the game. The game, your name and the seed
// are in a corner the whole way through, so they are there wherever somebody cuts it, and the end
// says Subway Speedrun big over your card. clip.h is the maker, this is only the look.

namespace share_clip {

struct Dot { float x, z, y; };
std::vector<Dot> route, floors;
float next = 0;
raylib::Texture2D card;  // made before the picture starts, because making it unbinds whatever was being drawn
int layer(float y) { return y < 2.5f ? 0 : y < 7 ? 1 : y < 11.2f ? 2 : 3; }

void frame(Game &g, Hud &h, float w, float high, raylib::Texture2D card) {
  const bool out_to = g.trip.boards < 0;
  const Service street{"", "#FFFFFF", "", "#000000", g.floor->goals[g.trip.to].label, "Up to the street"}, &to = out_to ? street : g.floor->trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
  if (g.trip.clock < 2) {  // only the train you want, big, at the start
    h.box(0, 184, w, 182, {10, 10, 11, 235}), h.box(0, 362, w, 4, Hud::CHALK);
    h.bullet(to, 96, 275, 62);
    float size = 76;
    while (h.wide(h.bold, to.toward, size) > w - 220) size -= 2;
    h.write(h.bold, to.toward, 190, 238 - size * .2f, size, Hud::CHALK);
    h.write(h.plain, out_to ? "Be out by 7:05" : "Make it to the 7:05", 194, 312, 36, Hud::SOFT);
  }
  if (g.trip.state >= Trip::MADE_IT && card.id) {
    // The end of the clip, and the part somebody screenshots: the game big, then the card.
    const float scene = high - 500, in = std::clamp((g.trip.lasted() - g.trip.time) / .45f, 0.f, 1.f);
    h.box(0, 0, w, scene, {5, 6, 9, static_cast<unsigned char>(196 * in)});
    auto faded = [in](raylib::Color c) { c.a = static_cast<unsigned char>(static_cast<float>(c.a) * in); return c; };
    float size = 112;
    while (h.wide(h.bold, "Subway Speedrun", size) > w - 90) size -= 2;
    const float wide = h.wide(h.bold, "Subway Speedrun", size);
    h.box((w - wide) / 2, 168, wide, 6, faded(Hud::CHALK));
    h.write(h.bold, "Subway Speedrun", (w - wide) / 2, 192, size, faded(Hud::CHALK));
    const std::string whose = std::format("{}   Seed {}", your_name(), g.options.seed.name);
    h.write(h.plain, whose, (w - h.wide(h.plain, whose, 40)) / 2, 196 + size + 26, 40, faded(Hud::SOFT));
    const float grow = std::min(1.06f, (w - 70) / Card::W), rise = (1 - in) * (1 - in) * 180;
    raylib::DrawTexturePro(card, {0, 0, static_cast<float>(card.width), -static_cast<float>(card.height)}, {w / 2 * h.u, (scene / 2 + 190 + rise) * h.u, Card::W * grow * h.u, Card::H * grow * h.u}, {Card::W * grow / 2 * h.u, Card::H * grow / 2 * h.u}, -2.4f, faded({255, 255, 255, 255}));
  }
  // The clip itself: the station above, your path and the numbers below.
  if (floors.empty()) {
    const FloorPlan &f = *g.floor;
    for (int z = 0; z < f.h; z += 6)
      for (int x = 0; x < f.w; x += 6) {
        const size_t c = static_cast<size_t>(z * f.w + x);
        if (!f.open[c] || f.car[f.zone[c]] >= 0) continue;
        int near = 0;
        for (int dz : {-6, 0, 6}) for (int dx : {-6, 0, 6}) if (x + dx >= 0 && z + dz >= 0 && x + dx < f.w && z + dz < f.h && f.open[static_cast<size_t>((z + dz) * f.w + x + dx)]) near++;
        if (near < 5) continue;  // no crumbs that are not part of a hall
        const Spot to = f.shift[f.zone[c]];
        floors.push_back({f.x0 + (static_cast<float>(x) + .5f) * FloorPlan::CELL + to.x, f.z0 + (static_cast<float>(z) + .5f) * FloorPlan::CELL + to.z, f.rise[c]});
      }
  }
  const float y = high - 500;
  h.box(0, y, w, 500, {10, 10, 11, 255}), h.box(0, y, w, 5, Hud::CHALK);
  const int lay = layer(g.floor->height(g.you.x, g.you.z));
  const Spot here = g.floor->shift[g.floor->zone[g.here()]];
  const float ax = g.you.x + here.x - 29, az = g.you.z + here.z - 17, scale = 12.2f, ox = 24, oy = y + 72;
  const char *NAME[] = {!g.floor->trains.empty() && g.floor->trains[0].stop.starts_with("Times") ? "Lower" : "L", "Platforms", "Mezzanine", "Street"};
  h.write(h.bold, NAME[lay], 36, y + 22, 36, Hud::SOFT);
  for (const Dot &p : floors)
    if (layer(p.y) == lay && p.x > ax && p.x < ax + 58 && p.z > az && p.z < az + 34) h.box(ox + (p.x - ax) * scale, oy + (p.z - az) * scale, std::max(2.f, scale * 1.5f), std::max(2.f, scale * 1.5f), {86, 90, 100, 255});
  if (g.trip.state == Trip::WALKING) {  // the part to go, faint
    float px = g.you.x, pz = g.you.z;
    for (int i = 0; i < 240; i++) {
      const size_t c = static_cast<size_t>(g.floor->cell(px, pz));
      const uint8_t way = g.floor->way(g.trip.to * g.floor->tastes, c);
      if (way == FloorPlan::STUCK || g.floor->left(g.trip.to * g.floor->tastes, c) < 1) break;
      const float a = static_cast<float>(way) / 254.f * 2 * PI_F, qx = px, qz = pz;
      px += std::sin(a), pz += std::cos(a);
      if (const uint8_t hop = g.floor->hop_at(static_cast<size_t>(g.floor->cell(px, pz)), g.crowd.doors)) px += g.floor->hops[hop].x, pz += g.floor->hops[hop].z;
      if (layer(g.floor->height(px, pz)) != lay || std::hypot(px - qx, pz - qz) > 6) continue;
      const Spot sh = g.floor->shift[g.floor->zone[static_cast<size_t>(g.floor->cell(px, pz))]];
      raylib::DrawLineEx({(ox + (qx + sh.x - ax) * scale) * h.u, (oy + (qz + sh.z - az) * scale) * h.u}, {(ox + (px + sh.x - ax) * scale) * h.u, (oy + (pz + sh.z - az) * scale) * h.u}, 7 * h.u, {120, 125, 135, 160});
    }
  }
  for (size_t i = 1; i < route.size(); i++)
    if (layer(route[i].y) == lay && layer(route[i - 1].y) == lay && std::hypot(route[i].x - route[i - 1].x, route[i].z - route[i - 1].z) < 6)
      raylib::DrawLineEx({(ox + (route[i - 1].x - ax) * scale) * h.u, (oy + (route[i - 1].z - az) * scale) * h.u}, {(ox + (route[i].x - ax) * scale) * h.u, (oy + (route[i].z - az) * scale) * h.u}, 18 * h.u, Hud::CHALK);
  if (!route.empty() && layer(route.back().y) == lay) raylib::DrawCircleV({(ox + (route.back().x - ax) * scale) * h.u, (oy + (route.back().z - az) * scale) * h.u}, 26 * h.u, {28, 190, 110, 90}), raylib::DrawCircleV({(ox + (route.back().x - ax) * scale) * h.u, (oy + (route.back().z - az) * scale) * h.u}, 14 * h.u, {60, 255, 165, 255});
  const float x = 760;
  h.write(h.bold, Hud::timer(std::max(0.f, g.trip.state >= Trip::MADE_IT ? g.trip.time : g.trip.lasted())), x, y + 44, 72, Hud::CHALK);
  h.write(h.bold, your_name(), x + 4, y + 150, 40, Hud::CHALK);
  h.write(h.plain, std::format("Seed {}", g.options.seed.name), x + 4, y + 202, 38, Hud::SOFT);
  h.write(h.plain, g.floor->trains.empty() ? "" : g.floor->trains[0].stop, x + 4, y + 256, 33, Hud::FAR);
  if (g.trip.state == Trip::MADE_IT && g.trip.perfect > 0) {
    static constexpr const char *MEDAL[] = {"No medal", "Bronze", "Silver", "Gold", "Top time"};
    static constexpr raylib::Color COLOR[] = {{110, 110, 106, 255}, {196, 116, 60, 255}, {186, 196, 204, 255}, {246, 190, 40, 255}, {28, 160, 98, 255}};
    h.box(x + 4, y + 330, 42, 42, COLOR[g.trip.medal()]);
    h.write(h.bold, MEDAL[g.trip.medal()], x + 64, y + 318, 58, Hud::CHALK);
  }
  clip::sign(g, h);  // last, so nothing the clip does ever covers it
}

inline Idea idea{{
    .name = "share_clip",
    .about = "E makes a vertical clip of your run, with the game and your name on it",
    .start = [](Game &g) { route.clear(), floors.clear(), next = 0; if (!clip::filming(g)) clip::said.clear(); },
    .step =
        [](Game &g) {
          if (g.trip.lasted() >= next) {
            next = g.trip.lasted() + .1f;
            const Spot to = g.floor->shift[g.floor->zone[g.here()]];
            route.push_back({g.you.x + to.x, g.you.z + to.z, g.floor->height(g.you.x, g.you.z)});
          }
          clip::keep(g);
        },
    .keys = [](Game &g) { if (!clip::filming(g) && !g.mode().chains && afterhours::graphics::is_key_pressed(raylib::KEY_E) && g.trip.state == Trip::MADE_IT) clip::make(g, "share"); },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (!clip::filming(g, "share")) return;
          card = {};
          if (g.trip.state >= Trip::MADE_IT) {
            const Service none{}, &from = g.trip.came < 0 ? none : g.floor->trains[static_cast<size_t>(g.trip.came)].services[static_cast<size_t>(g.trip.rode)];
            const Service street{"", "#FFFFFF", "", "#000000", g.floor->goals[g.trip.to].label, "Up to the street"}, &dest = g.trip.boards < 0 ? street : g.floor->trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
            card = g.hud.ticket(g.trip, *g.floor, g.options.seed.name, 0, nullptr, from, dest);
          }
          if (!g.hud.instead) g.hud.instead = [&g](float w, float high) { frame(g, g.hud, w, high, card); };
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (clip::filming(g) || g.mode().chains || g.trip.state != Trip::MADE_IT) return;
          const auto at = h.board(72);
          if (!at) return;
          const std::string words = clip::line().empty() ? "E  make a vertical clip" : clip::line();
          float size = 29;
          while (h.wide(h.plain, words, size) > 356) size -= 1;
          h.write(h.plain, words, at->x + 22, at->y + 23, size, Hud::CHALK);
        },
}};

}  // namespace share_clip
