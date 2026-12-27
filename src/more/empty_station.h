#pragma once
// Twelve quiet pictures of the station with nobody in it, each held for two seconds. The trains still run and the
// escalators still go round, because the place does not stop just because it is empty.
namespace empty_station {
struct Picture { const char *zone; float x, d, yaw, pitch; };
static constexpr Picture PICTURES[] = {
    {"bway_down", -31.6f, 72.4f, 345, 0}, {"hall", -19.6f, 31.9f, 15, 0}, {"l", -58.1f, -1.6f, 90, 0},
    {"strip", -26.1f, 71.6f, 345, 0}, {"link_e", 20.1f, 51.4f, 105, 0}, {"lex_down", 38.1f, 89.6f, 0, 0},
    {"out_lw", -30.1f, -11.9f, 60, 0}, {"main", 91.1f, 4.9f, 270, 0}, {"gallery_u", 79.4f, 20.1f, 330, 0},
    {"west", -23.1f, .4f, 255, 0}, {"cut", 54.6f, 11.9f, 330, -.08f}, {"up_se", 109.6f, -11.4f, 0, 0},
};
static std::vector<float> was_x, was_last;

static void stand_at(Game &g, View &v, Zones &seen, const char *zone, float x, float d, float yaw_degrees, float pitch, float high, float fovy) {
  const Game::Place p = g.place(zone, x, d);
  const float yaw = PI_F - yaw_degrees * DEG2RAD;
  v.cam.position = {p.at.x, p.at.y + high, p.at.z};
  v.cam.target = {p.at.x + std::sin(yaw) * std::cos(pitch), p.at.y + high + std::sin(pitch), p.at.z + std::cos(yaw) * std::cos(pitch)};
  v.cam.up = {0, 1, 0}, v.cam.fovy = fovy;
  seen = g.floor->sees[p.zone];
  v.aim();
}
}
static Idea empty_station_idea{{
    .name = "empty_station",
    .about = "Twelve quiet pictures",
    .start = [](Game &g) { g.options.words = false; },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          empty_station::was_x = g.crowd.x, empty_station::was_last = g.crowd.last_x;
          for (float &x : g.crowd.x) x += 10000;
          for (float &x : g.crowd.last_x) x += 10000;
          const auto &p = empty_station::PICTURES[static_cast<size_t>(g.you.time / 2) % 12];
          empty_station::stand_at(g, v, seen, p.zone, p.x, p.d, p.yaw, p.pitch, 1.58f, 66);
        },
    .people = [](Game &g, std::vector<CrowdView::Seat> &sitters) { sitters.clear(), g.view.you.y -= 30; },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (empty_station::was_x.size() == g.crowd.x.size()) g.crowd.x = empty_station::was_x, g.crowd.last_x = empty_station::was_last;
          g.film.shutter = 0, g.film.bend1 = .08f, g.film.zoom = .94f;
        },
    .usual = 0,
}};
