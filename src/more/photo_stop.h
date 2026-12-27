#pragma once
// Two friends stop dead in the hall for a photo, one posing and one lining up the phone, while the crowd parts round them.
namespace photo_stop_state {
inline std::array<uint32_t, 2> who{};
inline float until = -1, yaw = 0, cx = 0, cz = 0;
inline uint8_t persona = 0;
inline size_t find_luck(Game &g, uint32_t luck) { for (size_t i = 0; i < g.crowd.x.size(); i++) if (std::bit_cast<uint32_t>(g.crowd.luck[i]) == luck) return i; return SIZE_MAX; }
inline bool flat_at(Game &g, float x, float z) { if (!g.floor->walkable(x, z)) return false; const size_t c = static_cast<size_t>(g.floor->cell(x, z)); return !g.floor->steep[c] && !g.floor->lane[c] && !g.floor->door[c] && g.floor->car[g.floor->zone[c]] < 0; }
}  // namespace photo_stop_state
static Idea photo_stop(
    {.name = "photo_stop",
     .about = "Two friends stop for a photo",
     .start = [](Game &) { photo_stop_state::until = -1; },
     .step =
         [](Game &g) {
           using namespace photo_stop_state;
           if (!g.riding() || g.beat % 4) return;
           const float t = g.crowd.time();
           const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
           if (until < 0 && t > 2 && (zone == "hall" || zone == "link" || zone == "main" || zone == "link_e" || zone == "strip" || zone == "north") && flat_at(g, g.you.x, g.you.z)) {
             const float hx = std::sin(g.you.yaw), hz = std::cos(g.you.yaw);
             float ax = 0, az = 0;
             for (float d : {6.f, 7.5f, 5.f, 9.f}) if (flat_at(g, g.you.x + hx * d, g.you.z + hz * d) && g.floor->wall[static_cast<size_t>(g.floor->cell(g.you.x + hx * d, g.you.z + hz * d))] >= 1.2f) { ax = g.you.x + hx * d, az = g.you.z + hz * d; break; }
             if (!ax && !az) return;
             std::unordered_map<int, std::vector<size_t>> groups;
             for (size_t i = 0; i < g.crowd.x.size(); i++) if (g.crowd.group[i] && flat_at(g, g.crowd.x[i], g.crowd.z[i])) groups[g.crowd.group[i]].push_back(i);
             std::vector<size_t> best; float score = 1e9f;
             for (const auto &[id, people] : groups) {
               if (people.size() != 2) continue;
               if (!(g.view.kinds[g.crowd.kind[people[0]]].clothes & HAS_PHONE) && !(g.view.kinds[g.crowd.kind[people[1]]].clothes & HAS_PHONE)) continue;
               const float d = std::hypot(g.crowd.x[people[0]] - g.you.x, g.crowd.z[people[0]] - g.you.z), s = Crowd::share(g.crowd.dice[people[0]] ^ g.crowd.seed, 103) + (d < 18 ? 2 : 0);
               if (s < score) score = s, best = people;
             }
             if (best.empty()) return;
             if (!(g.view.kinds[g.crowd.kind[best[0]]].clothes & HAS_PHONE)) std::swap(best[0], best[1]);
             cx = ax, cz = az, yaw = g.you.yaw + PI_F / 2, persona = g.crowd.who[best[0]];
             for (int k = 0; k < 2; k++) who[static_cast<size_t>(k)] = std::bit_cast<uint32_t>(g.crowd.luck[best[static_cast<size_t>(k)]]);
             g.crowd.who[best[0]] = PHONE;
             until = t + 6;
           }
           if (until < 0) return;
           if (t > until) { const size_t i = find_luck(g, who[0]); if (i != SIZE_MAX) g.crowd.who[i] = persona; until = -2; return; }
           const float hx = std::sin(yaw), hz = std::cos(yaw);
           for (int k = 0; k < 2; k++) {
             const size_t i = find_luck(g, who[static_cast<size_t>(k)]); if (i == SIZE_MAX) continue;
             const float along = k ? 1.15f : -1.15f, side = k ? .25f : -.15f;
             g.crowd.last_x[i] = g.crowd.x[i], g.crowd.last_z[i] = g.crowd.z[i];
             g.crowd.x[i] = cx + hx * along + hz * side, g.crowd.z[i] = cz + hz * along - hx * side;
             g.crowd.vx[i] = g.crowd.vz[i] = 0, g.crowd.pause[i] = .2f, g.crowd.rest[i] = 1, g.crowd.looks[i] = Crowd::AHEAD;
             g.crowd.yaw[i] = g.crowd.last_yaw[i] = k ? yaw + PI_F : yaw;
           }
         }, .usual = 0});
