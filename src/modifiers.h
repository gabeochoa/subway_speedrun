#pragma once
#include <bit>
// What the crowd modifiers do to a run: rush hour, three in the morning, a train emptying
// in front of you, somebody stopping dead, and three friends walking abreast. This belongs
// to the run itself, not to the game around it, because the computer solves a trip by
// stepping a run on its own. When these lived in idea hooks on the game, it solved the
// ordinary station and then V played the run back through the rush-hour one, so the time
// it promised was a time nobody could get. The idea files keep the words and the look.
//
// The order here is the order the ideas always ran in, so a trip with several of these lit
// is the trip it always was. set_out_modifiers runs before the opening is taken, and the
// step runs at the end of Run::step, where the idea steps ran in the game tick.

inline void Run::set_out_modifiers(Modifiers lit) {
  modifiers = lit;
  if (modifiers.rush_hour) {
    const int was = crowd.count();
    crowd.seed ^= 0x51ab3u;
    crowd.add(was * 2);
    crowd.seed ^= 0x51ab3u;
    for (size_t i = 0; i < crowd.x.size(); i++) {
      crowd.pace[i] = std::max(crowd.pace[i] * 1.18f, 1.55f), crowd.pause[i] = 0;
      if (crowd.who[i] == TOURIST || crowd.who[i] == VISITOR) crowd.who[i] = HURRIED;
    }
  }
  modifiers.stop_next = 3 + Crowd::share(crowd.seed, 107) * 5, modifiers.stop_until = -1;
  if (modifiers.three_in_the_morning) {
    Crowd &c = crowd;
    for (size_t i = c.x.size(); i-- > 0;) {
      if (i % 11 == 0) continue;
      for (auto *v : c.floats()) v->erase(v->begin() + static_cast<long>(i));
      for (auto *v : c.bytes()) v->erase(v->begin() + static_cast<long>(i));
      c.group.erase(c.group.begin() + static_cast<long>(i)), c.dice.erase(c.dice.begin() + static_cast<long>(i)), c.escapes.erase(c.escapes.begin() + static_cast<long>(i));
    }
    for (size_t t = 0; t < trip.trains.size(); t++) {
      if (static_cast<int>(t) == trip.came || static_cast<int>(t) == trip.boards) continue;
      auto &visits = trip.trains[t].visits;
      std::erase_if(visits, [k = 0](const Train::Visit &) mutable { return k++ % 3 != 0; });
    }
  }
  if (modifiers.train_unloading && trip.came >= 0) {
    const Berth &t = floor->trains[size_t(trip.came)];
    size_t street = 0;
    while (floor->goals[street].train >= 0) street++;
    for (int n = 0; n < 90 && n < crowd.count(); n++) {
      const size_t i = size_t(n * 11 % crowd.count());
      const Spot d = t.doors[size_t(n) % t.doors.size()];
      crowd.from[i] = uint8_t(trip.from), crowd.goal[i] = crowd.heading[i] = uint8_t(street), crowd.group[i] = 0, crowd.pause[i] = float(n % 5) * .4f;
      Spot at{d.x + t.home.x, d.z + t.home.z};
      if (!floor->walkable(at.x, at.z)) at = you.x ? Spot{you.x, you.z} : at;
      if (floor->walkable(at.x, at.z)) crowd.x[i] = at.x, crowd.z[i] = at.z, crowd.part[i] = floor->zone[static_cast<size_t>(floor->cell(at.x, at.z))];
      crowd.last_x[i] = crowd.x[i], crowd.last_z[i] = crowd.z[i];
    }
  }
  modifiers.wall_until = -1;
}

namespace modifier_detail {
inline bool flat_at(const Run &r, float x, float z) {
  if (!r.floor->walkable(x, z)) return false;
  const size_t c = static_cast<size_t>(r.floor->cell(x, z));
  return !r.floor->steep[c] && !r.floor->lane[c] && !r.floor->door[c] && r.floor->car[r.floor->zone[c]] < 0;
}
inline bool concourse(const Run &r) {
  const std::string &zone = r.floor->zones[r.floor->zone[r.here()]];
  return zone == "hall" || zone == "link" || zone == "main" || zone == "link_e" || zone == "strip" || zone == "north";
}
}  // namespace modifier_detail

inline void Run::step_modifiers() {
  using namespace modifier_detail;
  if (modifiers.rush_hour && beat % 120 == 0)
    for (size_t i = 0; i < crowd.x.size(); i++) crowd.pace[i] = std::max(crowd.pace[i], 1.55f), crowd.pause[i] = 0;
  if (!riding() || beat % 4) return;
  const float t = crowd.time();
  if (modifiers.sudden_stop) {
    if (modifiers.stop_until > 0) {
      for (size_t i = 0; i < crowd.x.size(); i++)
        if (std::bit_cast<uint32_t>(crowd.luck[i]) == modifiers.stop_who) {
          if (t < modifiers.stop_until) crowd.pause[i] = std::max(crowd.pause[i], .2f), crowd.looks[i] = Crowd::AROUND, crowd.vx[i] = crowd.vz[i] = 0;
          else modifiers.stop_until = -1, modifiers.stop_next = t + 18 + Crowd::share(crowd.dice[i] ^ crowd.seed, 109) * 20;
        }
    } else if (t >= modifiers.stop_next && concourse(*this) && flat_at(*this, you.x, you.z)) {
      const float hx = std::sin(you.yaw), hz = std::cos(you.yaw);
      size_t best = SIZE_MAX;
      float score = 1e9f;
      for (size_t i = 0; i < crowd.x.size(); i++) {
        const float dx = crowd.x[i] - you.x, dz = crowd.z[i] - you.z, ahead = dx * hx + dz * hz, side = std::fabs(dx * hz - dz * hx);
        const float speed = std::hypot(crowd.vx[i], crowd.vz[i]), same = speed > .2f ? (crowd.vx[i] * hx + crowd.vz[i] * hz) / speed : 0;
        if (ahead < 4 || ahead > 9 || side > 1.6f || same < .55f || crowd.pause[i] > 0 || !flat_at(*this, crowd.x[i], crowd.z[i])) continue;
        const float s = side + Crowd::share(crowd.dice[i] ^ crowd.seed, 111) * .5f;
        if (s < score) score = s, best = i;
      }
      if (best != SIZE_MAX) {
        modifiers.stop_who = std::bit_cast<uint32_t>(crowd.luck[best]), modifiers.stop_until = t + 2.5f;
        crowd.pause[best] = 2.5f, crowd.looks[best] = Crowd::AROUND, crowd.vx[best] = crowd.vz[best] = 0;
      }
    }
  }
  if (!modifiers.wall_of_three) return;
  auto find_luck = [&](uint32_t luck) {
    for (size_t i = 0; i < crowd.x.size(); i++)
      if (std::bit_cast<uint32_t>(crowd.luck[i]) == luck) return i;
    return SIZE_MAX;
  };
  if (modifiers.wall_until < 0 && t > 2 && concourse(*this) && flat_at(*this, you.x, you.z)) {
    const float hx = std::sin(you.yaw), hz = std::cos(you.yaw);
    float ax = 0, az = 0;
    for (float d : {3.5f, 4.5f, 6.f, 8.f})
      if (flat_at(*this, you.x + hx * d, you.z + hz * d) && floor->wall[static_cast<size_t>(floor->cell(you.x + hx * d, you.z + hz * d))] >= 1.0f) { ax = you.x + hx * d, az = you.z + hz * d; break; }
    if (!ax && !az) return;
    // A real three-person group, preferably one you cannot see arrive, picked by the seed's dice.
    std::unordered_map<int, std::vector<size_t>> groups;
    for (size_t i = 0; i < crowd.x.size(); i++)
      if (crowd.group[i] && flat_at(*this, crowd.x[i], crowd.z[i])) groups[crowd.group[i]].push_back(i);
    std::vector<size_t> best;
    float score = 1e9f;
    for (const auto &[id, people] : groups) {
      if (people.size() != 3) continue;
      const float d = std::hypot(crowd.x[people[0]] - you.x, crowd.z[people[0]] - you.z);
      const float s = Crowd::share(crowd.dice[people[0]] ^ crowd.seed, 101) + (d < 18 ? 2 : 0);
      if (s < score) score = s, best = people;
    }
    if (best.empty()) return;
    const size_t goal = static_cast<size_t>(you.goal);
    for (int k = 0; k < 3; k++) {
      const size_t i = best[static_cast<size_t>(k)];
      modifiers.wall_who[static_cast<size_t>(k)] = std::bit_cast<uint32_t>(crowd.luck[i]);
      crowd.x[i] = crowd.last_x[i] = ax, crowd.z[i] = crowd.last_z[i] = az;
      crowd.goal[i] = crowd.heading[i] = static_cast<uint8_t>(goal), crowd.pace[i] = 1.08f, crowd.pause[i] = 0, crowd.yaw[i] = you.yaw;
    }
    modifiers.wall_until = t + 30, modifiers.wall_heading = you.yaw;
  }
  if (t > modifiers.wall_until) return;
  const size_t leader = find_luck(modifiers.wall_who[1]);
  if (leader == SIZE_MAX) return;
  crowd.pause[leader] = 0;
  { float a = modifiers.wall_heading, nx = crowd.x[leader] + std::sin(a) * 1.08f * Crowd::TICK, nz = crowd.z[leader] + std::cos(a) * 1.08f * Crowd::TICK;
    if (!floor->walkable(nx, nz)) { const uint8_t w = floor->way(crowd.goal[leader] * floor->tastes, static_cast<size_t>(floor->cell(crowd.x[leader], crowd.z[leader]))); if (w != FloorPlan::STUCK) modifiers.wall_heading = a = w / 254.f * 2 * PI_F, nx = crowd.x[leader] + std::sin(a) * 1.08f * Crowd::TICK, nz = crowd.z[leader] + std::cos(a) * 1.08f * Crowd::TICK; }
    if (floor->walkable(nx, nz)) crowd.last_x[leader] = crowd.x[leader], crowd.last_z[leader] = crowd.z[leader], crowd.x[leader] = nx, crowd.z[leader] = nz, crowd.yaw[leader] = crowd.last_yaw[leader] = a, crowd.vx[leader] = std::sin(a) * 1.08f, crowd.vz[leader] = std::cos(a) * 1.08f, crowd.rest[leader] = 0, crowd.phase[leader] = std::fmod(crowd.phase[leader] + 1.08f * Crowd::TICK / crowd.kinds[crowd.kind[leader]].stride, 1.f), crowd.last_phase[leader] = crowd.phase[leader]; }
  const float yaw = crowd.yaw[leader], hx = std::sin(yaw), hz = std::cos(yaw);
  for (int k : {0, 2}) {
    const size_t i = find_luck(modifiers.wall_who[static_cast<size_t>(k)]);
    if (i == SIZE_MAX) continue;
    const float side = (k ? 1.1f : -1.1f);
    float x = crowd.x[leader] + hz * side, z = crowd.z[leader] - hx * side;
    if (!flat_at(*this, x, z)) x = crowd.x[leader] - hx * (k ? 1.4f : .7f), z = crowd.z[leader] - hz * (k ? 1.4f : .7f);  // no room: single file, briefly
    crowd.last_x[i] = crowd.x[i], crowd.last_z[i] = crowd.z[i], crowd.x[i] = x, crowd.z[i] = z;
    crowd.vx[i] = crowd.vx[leader], crowd.vz[i] = crowd.vz[leader], crowd.yaw[i] = crowd.last_yaw[i] = yaw + (k ? -.12f : .12f);
    crowd.rest[i] = crowd.rest[leader], crowd.pause[i] = 0, crowd.phase[i] = std::fmod(crowd.phase[leader] + k * .37f, 1.f), crowd.last_phase[i] = crowd.phase[i];
  }
}
