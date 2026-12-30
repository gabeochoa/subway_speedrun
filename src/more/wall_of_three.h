#pragma once
// Three friends from the seed's own crowd walk in front of you abreast, 2.2 metres of conversation, for as long as there is room.
namespace wall_of_three_state {
inline std::array<uint32_t, 3> who{};
inline float until = -1, heading = 0;
inline size_t find_luck(Game &g, uint32_t luck) {
  for (size_t i = 0; i < g.crowd.x.size(); i++)
    if (std::bit_cast<uint32_t>(g.crowd.luck[i]) == luck) return i;
  return SIZE_MAX;
}
inline bool flat_at(Game &g, float x, float z) {
  if (!g.floor->walkable(x, z)) return false;
  const size_t c = static_cast<size_t>(g.floor->cell(x, z));
  return !g.floor->steep[c] && !g.floor->lane[c] && !g.floor->door[c] && g.floor->car[g.floor->zone[c]] < 0;
}
}  // namespace wall_of_three_state
static Idea wall_of_three(
    {.name = "wall_of_three",
     .about = "Three friends walk abreast in front of you",
     .start = [](Game &g) { g.by_hand = false; wall_of_three_state::until = -1; },
     .step =
         [](Game &g) {
           using namespace wall_of_three_state;
           if (!g.riding() || g.beat % 4) return;
           const float t = g.crowd.time();
           const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
           if (until < 0 && t > 2 && (zone == "hall" || zone == "link" || zone == "main" || zone == "link_e" || zone == "strip" || zone == "north") && flat_at(g, g.you.x, g.you.z)) {
             const float hx = std::sin(g.you.yaw), hz = std::cos(g.you.yaw);
             float ax = 0, az = 0;
             for (float d : {3.5f, 4.5f, 6.f, 8.f}) if (flat_at(g, g.you.x + hx * d, g.you.z + hz * d) && g.floor->wall[static_cast<size_t>(g.floor->cell(g.you.x + hx * d, g.you.z + hz * d))] >= 1.0f) { ax = g.you.x + hx * d, az = g.you.z + hz * d; break; }
             if (!ax && !az) return;
             // A real three-person group, preferably one you cannot see arrive, picked by the seed's dice.
             std::unordered_map<int, std::vector<size_t>> groups;
             for (size_t i = 0; i < g.crowd.x.size(); i++)
               if (g.crowd.group[i] && flat_at(g, g.crowd.x[i], g.crowd.z[i])) groups[g.crowd.group[i]].push_back(i);
             std::vector<size_t> best;
             float score = 1e9f;
             for (const auto &[id, people] : groups) {
               if (people.size() != 3) continue;
               const float d = std::hypot(g.crowd.x[people[0]] - g.you.x, g.crowd.z[people[0]] - g.you.z);
               const float s = Crowd::share(g.crowd.dice[people[0]] ^ g.crowd.seed, 101) + (d < 18 ? 2 : 0);
               if (s < score) score = s, best = people;
             }
             if (best.empty()) return;
             const size_t goal = static_cast<size_t>(g.you.goal);
             for (int k = 0; k < 3; k++) {
               const size_t i = best[static_cast<size_t>(k)];
               who[static_cast<size_t>(k)] = std::bit_cast<uint32_t>(g.crowd.luck[i]);
               g.crowd.x[i] = g.crowd.last_x[i] = ax, g.crowd.z[i] = g.crowd.last_z[i] = az;
               g.crowd.goal[i] = g.crowd.heading[i] = static_cast<uint8_t>(goal), g.crowd.pace[i] = 1.08f, g.crowd.pause[i] = 0, g.crowd.yaw[i] = g.you.yaw;
             }
             until = t + 30, heading = g.you.yaw;
           }
           if (t > until) return;
           const size_t leader = find_luck(g, who[1]);
           if (leader == SIZE_MAX) return;
           g.crowd.pause[leader] = 0;
           { float a = heading, nx = g.crowd.x[leader] + std::sin(a) * 1.08f * Crowd::TICK, nz = g.crowd.z[leader] + std::cos(a) * 1.08f * Crowd::TICK;
             if (!g.floor->walkable(nx, nz)) { const uint8_t w = g.floor->way(g.crowd.goal[leader] * g.floor->tastes, static_cast<size_t>(g.floor->cell(g.crowd.x[leader], g.crowd.z[leader]))); if (w != FloorPlan::STUCK) heading = a = w / 254.f * 2 * PI_F, nx = g.crowd.x[leader] + std::sin(a) * 1.08f * Crowd::TICK, nz = g.crowd.z[leader] + std::cos(a) * 1.08f * Crowd::TICK; }
             if (g.floor->walkable(nx, nz)) g.crowd.last_x[leader] = g.crowd.x[leader], g.crowd.last_z[leader] = g.crowd.z[leader], g.crowd.x[leader] = nx, g.crowd.z[leader] = nz, g.crowd.yaw[leader] = g.crowd.last_yaw[leader] = a, g.crowd.vx[leader] = std::sin(a) * 1.08f, g.crowd.vz[leader] = std::cos(a) * 1.08f, g.crowd.rest[leader] = 0, g.crowd.phase[leader] = std::fmod(g.crowd.phase[leader] + 1.08f * Crowd::TICK / g.crowd.kinds[g.crowd.kind[leader]].stride, 1.f), g.crowd.last_phase[leader] = g.crowd.phase[leader]; }
           const float yaw = g.crowd.yaw[leader], hx = std::sin(yaw), hz = std::cos(yaw);
           for (int k : {0, 2}) {
             const size_t i = find_luck(g, who[static_cast<size_t>(k)]);
             if (i == SIZE_MAX) continue;
             const float side = (k ? 1.1f : -1.1f);
             float x = g.crowd.x[leader] + hz * side, z = g.crowd.z[leader] - hx * side;
             if (!flat_at(g, x, z)) x = g.crowd.x[leader] - hx * (k ? 1.4f : .7f), z = g.crowd.z[leader] - hz * (k ? 1.4f : .7f);  // no room: single file, briefly
             g.crowd.last_x[i] = g.crowd.x[i], g.crowd.last_z[i] = g.crowd.z[i], g.crowd.x[i] = x, g.crowd.z[i] = z;
             g.crowd.vx[i] = g.crowd.vx[leader], g.crowd.vz[i] = g.crowd.vz[leader], g.crowd.yaw[i] = g.crowd.last_yaw[i] = yaw + (k ? -.12f : .12f);
             g.crowd.rest[i] = g.crowd.rest[leader], g.crowd.pause[i] = 0, g.crowd.phase[i] = std::fmod(g.crowd.phase[leader] + k * .37f, 1.f), g.crowd.last_phase[i] = g.crowd.phase[i];
           }
         }, .usual = 0});
