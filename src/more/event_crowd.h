#pragma once
// An event lets out: 150 real people from the crowd, all in the same red scarf and some with flags, pour from the
// Broadway stair through the hall. Off until switched on, because it changes a run completely.
namespace event_crowd_state {
inline std::unordered_map<uint32_t, int> rank;
inline float started = 0;
inline const float ROUTE[][2] = {{-21, 38}, {-16, 38}, {-10, 40}, {-3, 41.5f}, {5, 43.5f}, {14, 46}, {24, 49}};
inline std::pair<float, float> at(float metres) {
  float left = metres;
  for (int i = 0; i < 6; i++) {
    const float dx = ROUTE[i + 1][0] - ROUTE[i][0], dd = ROUTE[i + 1][1] - ROUTE[i][1], len = std::hypot(dx, dd);
    if (left <= len || i == 5) return {ROUTE[i][0] + dx * std::clamp(left / len, 0.f, 1.f), ROUTE[i][1] + dd * std::clamp(left / len, 0.f, 1.f)};
    left -= len;
  }
  return {24, 49};
}
inline float length() {
  float n = 0;
  for (int i = 0; i < 6; i++) n += std::hypot(ROUTE[i + 1][0] - ROUTE[i][0], ROUTE[i + 1][1] - ROUTE[i][1]);
  return n;
}
}  // namespace event_crowd_state
static Idea event_crowd(
    {.name = "event_crowd",
     .about = "An event lets out into the hall",
     .start =
         [](Game &g) {
           using namespace event_crowd_state;
           rank.clear(), started = g.crowd.time();
           std::vector<size_t> all;
           for (size_t i = 0; i < g.crowd.x.size(); i++)
             if (g.floor->car[g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))]] < 0) all.push_back(i);
           std::ranges::sort(all, {}, [&](size_t i) { return Crowd::share(g.crowd.dice[i] ^ g.crowd.seed, 91) + g.crowd.luck[i] * .001f; });
           for (int i = 0; i < std::min(150, (int)all.size()); i++) rank[std::bit_cast<uint32_t>(g.crowd.luck[all[static_cast<size_t>(i)]])] = i;
         },
     .step =
         [](Game &g) {
           using namespace event_crowd_state;
           if (!g.riding() || g.beat % 4 || rank.empty()) return;
           const float t = g.crowd.time() - started;
           for (size_t i = 0; i < g.crowd.x.size(); i++) {
             const auto found = rank.find(std::bit_cast<uint32_t>(g.crowd.luck[i]));
             if (found == rank.end()) continue;
             const int r = found->second, row = r / 6, lane = r % 6;
             const float metres = (t - 4 - row * 1.35f) * 1.28f;
             if (metres < 0 || metres > length()) continue;
             const auto [x, d] = at(metres);
             const auto [nx, nd] = at(metres + 1);
             const float dx = nx - x, dd = nd - d, len = std::hypot(dx, dd) + 1e-5f, side = (lane - 2.5f) * .62f + .12f * std::sin(r * 2.7f);
             const float widen = std::clamp(metres / 8, .35f, 1.f);  // single file off the stair, then the hall fills
             const Game::Place p = g.place(metres > 27 ? "link" : "hall", x - dd / len * side * widen, d + dx / len * side * widen);
             g.crowd.last_x[i] = g.crowd.x[i], g.crowd.last_z[i] = g.crowd.z[i];
             g.crowd.x[i] = p.at.x - p.to.x, g.crowd.z[i] = p.at.z - p.to.z;
             g.crowd.vx[i] = dx / len * 1.28f, g.crowd.vz[i] = -dd / len * 1.28f;
             g.crowd.yaw[i] = g.crowd.last_yaw[i] = std::atan2(dx, -dd), g.crowd.rest[i] = 0, g.crowd.pause[i] = 0, g.crowd.looks[i] = Crowd::AHEAD;
             g.crowd.phase[i] = std::fmod(metres / g.crowd.kinds[g.crowd.kind[i]].stride + g.crowd.luck[i], 1.f), g.crowd.last_phase[i] = g.crowd.phase[i];
           }
         },
     .things =
         [](Game &g, const View &, const Zones &) {
           using namespace event_crowd_state;
           for (const char *c : {"event_crowd", "event_flag"}) g.station->rooms.piece(c).placed.clear();
           if (!g.riding()) return;
           const float t = g.crowd.time() - started;
           // Seats carry kind plus luck, which is how a scarf finds the same person the step is steering.
           std::unordered_map<int, int> by_luck;
           for (const auto &[luck, r] : rank) by_luck[int(std::bit_cast<float>(luck) * 100000)] = r;
           for (const CrowdView::Seat &s : g.view.close_up()) {
             const float luck = (s.who - std::floor(s.who)) / .99f;
             const auto found = by_luck.find(int(luck * 100000));
             const int r = found == by_luck.end() ? -1 : found->second;
             if (r < 0) continue;
             const float metres = (t - 4 - (r / 6) * 1.35f) * 1.28f;
             if (metres < 0 || metres > length()) continue;
             const CrowdView::Hold h = g.view.hold(s, false);
             const float si = std::sin(s.yaw), co = std::cos(s.yaw);
             Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
             p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
             g.station->rooms.piece(r % 9 == 4 ? "event_flag" : "event_crowd").placed.push_back(p);
           }
         },
     .usual = 0});
