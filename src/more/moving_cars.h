#pragma once
// Traffic on the streets: cars and taxis both ways, headlights on, slowing for nothing at all because it is New York.
struct CarStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr CarStreet CARSTREETS[] = {{"up_pw", -42.13f, 34.08f, -0.345f, 0.939f, -0.938f, -0.346f, 12.20f}, {"up_pk", 13.88f, 65.87f, 1.000f, -0.011f, 0.011f, 1.000f, 12.85f}, {"up_16w", -69.43f, 156.21f, -0.987f, 0.160f, -0.159f, -0.987f, 16.10f}, {"up_16", -66.10f, 185.02f, 0.993f, -0.119f, 0.120f, 0.993f, 16.40f}, {"up_lw", -41.76f, -14.59f, -0.012f, 1.000f, -1.000f, -0.013f, 11.30f}, {"up_sw", -10.45f, -13.30f, 0.025f, -1.000f, 1.000f, 0.025f, 11.30f}, {"up_4w", 50.99f, -8.56f, -0.005f, 1.000f, -1.000f, -0.005f, 11.40f}, {"up_4e", 65.89f, -8.59f, 0.000f, -1.000f, 1.000f, 0.000f, 11.40f}, {"up_se", 111.03f, -10.88f, -0.025f, 1.000f, -1.000f, -0.025f, 11.40f}, {"up_see", 124.27f, -10.60f, 0.000f, -1.000f, 1.000f, 0.001f, 11.40f}, {"up_zk", 118.07f, 18.98f, 0.005f, -1.000f, 1.000f, 0.006f, 12.10f}, {"up_15", 58.32f, 74.48f, 0.830f, 0.558f, -0.558f, 0.830f, 13.70f}};
static const char *MOVING_CAR_PIECES[] = {"car_taxi", "car_dark2", "car_suv", "car_white", "car_blue", "car_red"};
static std::vector<std::vector<Placed>> moving_car_parked;
static std::string moving_car_station;  // parked cars belong to the station they were read from
static float moving_car_at(float time, int i, int lane) {
  static constexpr float OFF[] = {0, 19, 41, 63, 82};
  const float fast = lane ? 7.4f : 8.6f;
  float x = std::fmod(time * fast + OFF[i] + (lane ? 31.0f : 0.0f), 96.0f) - 48.0f;
  return lane ? -x : x;
}
// A piece in a car's own frame: x across it, d along it toward its headlights, h up from the road.
static Placed on_car(const Placed &q, float x, float d, float h) {
  Placed out = q;
  const float c = std::cos(q.turn), s = std::sin(q.turn);
  out.x += c * x - s * d, out.z += -s * x - c * d, out.y += h, out.lean_x = out.lean_z = 0;
  return out;
}
static void car_wheels(Game &g, const Placed &q, float gone) {
  for (float x : {-.84f, .84f})
    for (float d : {-1.42f, 1.42f}) {
      Placed w = on_car(q, x, d, .34f);
      w.lean_x = gone / .34f;  // the shader turns a wheel round its axle by this
      g.station->rooms.piece("car_wheel").placed.push_back(w);
    }
}
static Idea moving_cars({.name = "moving_cars",
                         .about = "Cars and taxis drive past on the street", .part = true,
                         .things =
                             [](Game &g, const View &, const Zones &seen) {
                               if (!g.riding()) return;
                               if (moving_car_station != g.station->name) {
                                 moving_car_station = g.station->name, moving_car_parked.clear();
                                 for (const char *n : MOVING_CAR_PIECES) moving_car_parked.push_back(g.station->rooms.piece(n).placed);
                               }
                               for (size_t i = 0; i < std::size(MOVING_CAR_PIECES); i++) g.station->rooms.piece(MOVING_CAR_PIECES[i]).placed = moving_car_parked[i];
                               g.station->rooms.piece("car_wheel").placed.clear(), g.station->rooms.piece("car_driver").placed.clear();
                               for (const auto &parked : moving_car_parked)
                                 for (const Placed &q : parked) car_wheels(g, q, q.x);
                               for (const CarStreet &s : CARSTREETS) {
                                 const Game::Place base = g.place(s.zone, s.x, s.d);
                                 if (!seen[base.zone]) continue;
                                 const bool park = std::string_view(s.zone) == "up_pk" || std::string_view(s.zone) == "up_pw";
                                 for (int lane = 0; lane < 2; lane++)
                                   for (int i = 0; i < 5; i++) {
                                     const float x = moving_car_at(g.crowd.time(), i, lane);
                                     if (std::abs(x) > 23) continue;
                                     const float l = (park ? 11.2f : 6.1f) + static_cast<float>(lane) * 3.1f;
                                     Game::Place at = base;
                                     at.at = {s.x + x * s.ux + l * s.vx, s.y - .16f, -(s.d + x * s.ud + l * s.vd)};
                                     // the mesh has its headlights at the back of its own frame, so face it the way it is not going
                                     const float way = lane ? 1.0f : -1.0f;
                                     const float faces = std::atan2(way * s.ux, way * s.ud) * 180 / PI_F;
                                     const Placed q = Game::stands(at, faces);
                                     g.station->rooms.piece(MOVING_CAR_PIECES[(i + lane * 3) % 6]).placed.push_back(q);
                                     car_wheels(g, q, -x), g.station->rooms.piece("car_driver").placed.push_back(q);
                                     const float go = -way, hx = go * s.ux, hd = go * s.ud;
                                     for (float side : {-.62f, .62f}) {
                                       const float px = x + go * 2.42f, pl = l - go * side;
                                       g.sprites.add({s.x + px * s.ux + pl * s.vx, s.y + .50f, -(s.d + px * s.ud + pl * s.vd)}, .30f, {3.2f, 2.9f, 2.2f, .55f, 1}, Sprites::SOFT);
                                       const float tx = x - go * 2.42f;
                                       g.sprites.add({s.x + tx * s.ux + pl * s.vx, s.y + .52f, -(s.d + tx * s.ud + pl * s.vd)}, .16f, {3.0f, .25f, .15f, .6f, 1}, Sprites::SOFT);
                                     }
                                     (void)hx, (void)hd;
                                   }
                               }
                             },
                         .sound = [](Game &g, Sounds &snd, float) {
                           if (!g.riding()) return;
                           for (const CarStreet &s : CARSTREETS) {
                             const size_t zone = g.place(s.zone, s.x, s.d).zone, here = g.floor->zone[g.here()];
                             if (here != zone && !g.floor->sees[here][zone]) continue;
                             const Game::Ear ear = g.ear(s.x, -s.d, zone, 9);
                             if (ear.volume > .01f) snd.loop("traffic_pass", .45f * ear.volume, ear.pan);
                           }
                         }});
