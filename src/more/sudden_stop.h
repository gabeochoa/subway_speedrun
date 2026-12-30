#pragma once
// Somebody ahead of you stops dead and looks round, the way somebody does when the signs stop making sense.
namespace sudden_stop_state {
inline float next = 3, until = -1;
inline uint32_t who = 0;
inline bool flat_at(Game &g, float x, float z) { if (!g.floor->walkable(x, z)) return false; const size_t c = static_cast<size_t>(g.floor->cell(x, z)); return !g.floor->steep[c] && !g.floor->lane[c] && !g.floor->door[c] && g.floor->car[g.floor->zone[c]] < 0; }
}  // namespace sudden_stop_state
static Idea sudden_stop(
    {.name = "sudden_stop",
     .about = "Somebody ahead stops and looks round",
     .start = [](Game &g) { g.by_hand = false; sudden_stop_state::next = 3 + Crowd::share(g.crowd.seed, 107) * 5, sudden_stop_state::until = -1; },
     .step =
         [](Game &g) {
           using namespace sudden_stop_state;
           if (!g.riding() || g.beat % 4) return;
           const float t = g.crowd.time();
           if (until > 0) {
             for (size_t i = 0; i < g.crowd.x.size(); i++)
               if (std::bit_cast<uint32_t>(g.crowd.luck[i]) == who) {
                 if (t < until) g.crowd.pause[i] = std::max(g.crowd.pause[i], .2f), g.crowd.looks[i] = Crowd::AROUND, g.crowd.vx[i] = g.crowd.vz[i] = 0;
                 else until = -1, next = t + 18 + Crowd::share(g.crowd.dice[i] ^ g.crowd.seed, 109) * 20;
               }
             return;
           }
           const std::string &zone=g.floor->zones[g.floor->zone[g.here()]]; if (t < next || !(zone=="hall"||zone=="link"||zone=="main"||zone=="link_e"||zone=="strip"||zone=="north") || !flat_at(g, g.you.x, g.you.z)) return;
           const float hx = std::sin(g.you.yaw), hz = std::cos(g.you.yaw);
           size_t best = SIZE_MAX; float score = 1e9f;
           for (size_t i = 0; i < g.crowd.x.size(); i++) {
             const float dx = g.crowd.x[i] - g.you.x, dz = g.crowd.z[i] - g.you.z, ahead = dx * hx + dz * hz, side = std::fabs(dx * hz - dz * hx);
             const float speed = std::hypot(g.crowd.vx[i], g.crowd.vz[i]), same = speed > .2f ? (g.crowd.vx[i] * hx + g.crowd.vz[i] * hz) / speed : 0;
             if (ahead < 4 || ahead > 9 || side > 1.6f || same < .55f || g.crowd.pause[i] > 0 || !flat_at(g, g.crowd.x[i], g.crowd.z[i])) continue;
             const float s = side + Crowd::share(g.crowd.dice[i] ^ g.crowd.seed, 111) * .5f;
             if (s < score) score = s, best = i;
           }
           if (best == SIZE_MAX) return;
           who = std::bit_cast<uint32_t>(g.crowd.luck[best]), until = t + 2.5f;
           g.crowd.pause[best] = 2.5f, g.crowd.looks[best] = Crowd::AROUND, g.crowd.vx[best] = g.crowd.vz[best] = 0;
         }, .usual = 0});
