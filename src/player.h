#pragma once
#include "crowd.h"
#include "gpu.h"

// You. Either on the keys, or finding your own way when nobody is driving.
// Moves in steps of a fixed length, so the same keys on the same seed always give the same run.
struct Player {
  static constexpr float STEP = Crowd::TICK / 4;
  static constexpr float HEIGHT = 1.38f;  // where the camera is held
  static constexpr float ARM = .36f;      // and how far in front of you
  static constexpr float WALK = 2.8f, HURRY = 4;  // metres a second
  static constexpr float PUFF = 20, REST = 7;     // seconds of hurrying in you, and seconds to get it all back
  static constexpr float GIRTH = .24f, SIDEWAYS = .15f;  // how wide you are, from the middle, and when nothing else gets you through
  static constexpr float SQUEEZED = .08f;  // and in a gap that is one cell of the floor plan wide, which everybody else walks through

  float x = 0, z = 0, vx = 0, vz = 0, yaw = 0, pitch = 0, steps = 0, time = 0;
  float last_x = 0, last_z = 0, last_steps = 0;
  float shaken = 0;             // 1 just after a hit, back to 0 over the next few seconds
  float since_hit = 9, hit_side = 0;
  float since_punch = 9, since_shove = 9;
  int punches = 0;
  float breath = 1;             // what is left for hurrying
  float jammed = 0;             // for how long nothing has got you any further
  float leaning = 0, stuck_for = 0, stuck_x = 1e9f, stuck_z = 1e9f; int leaned_on = -1;  // how long you have been leaning on the same person
  bool winded = false;
  float stopped = 1;            // arms down: 0 walking, 1 standing
  float back = ARM;             // how far behind the camera you are. With a wall at your back, the camera goes forward instead
  int hits = 0, goal = 0, want = -1;  // want: which of the trains at that platform
  std::vector<int> same_train;  // Trip's own rule: any of these is your train, because either shuttle will do
  bool alone = true;
  bool held = false;            // on a moving train, or before the doors open: look, but do not walk
  bool can_hurry = true;        // a mode can say nobody hurries, and the computer plays by it too
  struct Keys { float forward = 0, right = 0; bool hurry = false, tap = false; } keys;

  // Ways to play for a computer that is trying its best. A tool-assisted run is a list of these, one for every two seconds.
  struct Style { float room, ahead; bool save_breath; };  // how close it goes past people, how many seconds it looks ahead, and hurrying only on the stairs
  static constexpr std::array<Style, 6> STYLES{{{.60f, .8f, false}, {.50f, .7f, false}, {.70f, .9f, false}, {.58f, 1.3f, false}, {.55f, .8f, true}, {.60f, .5f, false}}};
  static constexpr unsigned STYLE_FOR = 240;  // in steps
  std::vector<uint8_t> moves;
  unsigned moved = 0;

  // Ticket gates. Tap in the last couple of steps before the bar and you never break stride.
  static constexpr float READER = 1.35f;
  int gate = -1;                // the one you are walking up to
  bool paid = false;
  float refused = 0;            // seconds before the reader will listen again
  enum Sound : uint8_t { BEEP = 1, NO = 2, CLUNK = 4 };
  uint8_t heard = 0;            // what the gates did since anyone last asked

  static float wobble(float t, float s) { return exact::sin(t * 1.3f + s) * .5f + exact::sin(t * 2.9f + s * 2.1f) * .3f + exact::sin(t * 5.3f + s * 3.7f) * .2f; }

  // Two steps, which get longer the faster you go.
  float stride() const { return .9f + .42f * exact::hypot(vx, vz); }

  // A hit stops you nearly dead, and you are not quite yourself for a while after.
  float legs() const { return (1 - .8f * exact::exp(-since_hit * 2.6f)) * (1 - .16f * shaken) * (since_punch < 1 ? .42f + .58f * since_punch : 1.f) * (since_shove < .8f ? .45f + .7f * since_shove : 1.f); }

  void step(Crowd &c, float between) {
    time += STEP, since_hit += STEP, since_punch += STEP, since_shove += STEP;
    if (c.punch_swung) {  // it landed: a step back, and not quite yourself for a second
      c.punch_swung = false, punches++, since_punch = 0, since_hit = std::min(since_hit, .35f), shaken = 1;
      hit_side = c.punch_x * exact::cos(yaw) - c.punch_z * exact::sin(yaw) > 0 ? 1.f : -1.f;
      vx = c.punch_x * 2.4f, vz = c.punch_z * 2.4f;
    }
    if (c.shoved) c.shoved = false, punches++, since_shove = 0, since_hit = std::min(since_hit, .55f), vx = c.punch_x * 3.0f, vz = c.punch_z * 3.0f;
    shaken = std::max(0.f, shaken - STEP / 6);
    last_x = x, last_z = z, last_steps = steps;
    if (held) vx = vz = 0;
    else if (alone && !moves.empty()) race(c);
    else if (alone) find_way(c);
    else drive(c);
    move(c, between);
    float room = ARM - .03f;
    while (room > 0 && !c.walkable(x - exact::sin(yaw) * (room + .12f), z - exact::cos(yaw) * (room + .12f))) room -= .05f;
    back += (std::max(room, 0.f) - back) * std::min(1.f, STEP * 8);
    stopped = std::clamp(stopped + (exact::hypot(vx, vz) < .5f ? STEP : -STEP) / .25f, 0.f, 1.f);
  }

  void notice(const Crowd &c, float reach) {
    close.clear();
    for (size_t i = 0; i < c.x.size(); i++) {
      auto add = [&](float sx, float sz) {
        if (std::fabs(c.x[i] + sx - x) < reach && std::fabs(c.z[i] + sz - z) < reach) close.push_back({i, sx, sz});
      };
      add(0, 0);
      if (uint8_t k = c.plan->twin_at(static_cast<size_t>(c.plan->cell(c.x[i], c.z[i])), c.doors)) add(c.plan->hops[k].x, c.plan->hops[k].z);
    }
  }

  // Held in one hand in front of the chest and tilted down, the way people film themselves walking.
  // where, up and turned: from the plan to the real station, plus however far the train has carried us.
  // moves is how much of the walking is in the camera: the bob and sway of steps, the hand's own wobble,
  // the lean into a sidestep, and the throw of a bump. 1 is the camera as it always was, 0 glides at chest
  // height, and 2 is twice as much. Nothing about the run itself changes, only where the picture is taken from.
  View eyes(float aspect, float between, const FloorPlan &f, Spot where, float higher = 0, float turned = 0, float moves = 1) const {
    const float facing = yaw + turned;
    float px = last_x + (x - last_x) * between, pz = last_z + (z - last_z) * between, st = (last_steps + (steps - last_steps) * between) * PI_F;
    float speed = std::min(1.f, exact::hypot(vx, vz) / 1.6f), loose = 1 + 1.3f * shaken, bob = (exact::sin(st) * .032f + std::fabs(exact::sin(st * .5f)) * .014f) * speed, sway = exact::sin(st * .5f) * .028f * speed;
    // The yellow strip is bumpy, and you feel it before you see it: the dots are a few centimetres apart, so
    // walking on them puts a small, fast judder into the camera that plain platform tile does not have.
    if (!f.edge.empty() && f.edge[static_cast<size_t>(f.cell(px, pz))] < .62f && f.car[f.zone[static_cast<size_t>(f.cell(px, pz))]] < 0) bob += exact::sin((px + pz) / .065f) * .007f * speed;
    float across = exact::cos(yaw) * vx - exact::sin(yaw) * vz, kick = (since_hit < 2 ? exact::exp(-since_hit * 4.2f) * exact::cos(since_hit * 10) : 0) + (since_punch < 1.5f ? 1.9f * std::min(1.f, since_punch / .05f) * exact::exp(-since_punch * 5.5f) * exact::cos(since_punch * 13) : 0) + (since_shove < 1.2f ? 1.2f * exact::exp(-since_shove * 4) * exact::cos(since_shove * 9) : 0);
    bool tall = aspect < 1;
    float a = facing + wobble(time, 1) * .026f * loose + exact::sin(st * .5f) * .014f * speed + hit_side * kick * .26f;
    float up = pitch - (tall ? .40f : .20f) + exact::sin(st + .8f) * .015f * speed + wobble(time * .8f, 5) * .013f * loose - kick * .16f;
    float roll = exact::sin(st * .5f + .4f) * .020f * speed + across * .03f + wobble(time, 9) * .010f * loose + hit_side * kick * .24f, ahead = std::max(tall ? .13f : 0.f, ARM - back);
    View v;
    v.aspect = aspect;
    raylib::Vector3 look{exact::sin(a) * exact::cos(up), exact::sin(up), exact::cos(a) * exact::cos(up)}, side = afterhours::vector3_normalize({-look.z, 0, look.x});
    v.cam.position = {px + where.x + side.x * sway + exact::sin(facing) * ahead, f.height(px, pz) + higher + HEIGHT + bob - std::fabs(kick) * .05f, pz + side.z * sway + exact::cos(facing) * ahead + where.z};
    v.cam.target = afterhours::vector3_add(v.cam.position, look);
    v.cam.up = {side.x * exact::sin(roll), exact::cos(roll), side.z * exact::sin(roll)};
    v.cam.fovy = tall ? 110 : 86;
    if (moves == 1) {
      v.aim();
      return v;  // exactly the picture there was before the setting, bit for bit
    }
    // The same camera with the walking taken out of it, and the real one is only that camera plus the
    // walking. Mixing between the two keeps every part of the motion in step with the others, which is
    // what the first version of this did and why it looks right at both ends.
    const raylib::Vector3 steady{px + where.x + exact::sin(facing) * ahead, f.height(px, pz) + higher + HEIGHT, pz + exact::cos(facing) * ahead + where.z};
    const float plain = pitch - (tall ? .40f : .20f);
    const raylib::Vector3 ahead_look{exact::sin(facing) * exact::cos(plain), exact::sin(plain), exact::cos(facing) * exact::cos(plain)};
    auto mix = [&](raylib::Vector3 from, raylib::Vector3 to) { return raylib::Vector3{from.x + (to.x - from.x) * moves, from.y + (to.y - from.y) * moves, from.z + (to.z - from.z) * moves}; };
    const raylib::Vector3 target = mix({steady.x + ahead_look.x, steady.y + ahead_look.y, steady.z + ahead_look.z}, v.cam.target);
    v.cam.position = mix(steady, v.cam.position), v.cam.target = target, v.cam.up = mix({0, 1, 0}, v.cam.up);
    v.aim();
    return v;
  }

  // Whether there is room for all of you there and not only for the middle of you. Going (hx, hz), what is behind you is no
  // matter, so you can always get away from something you are too close to.
  static constexpr int ROUND = 16;
  inline static const std::array<Spot, ROUND> RING = [] {
    std::array<Spot, ROUND> all{};
    for (int k = 0; k < ROUND; k++) all[static_cast<size_t>(k)] = {exact::sin(static_cast<float>(k) * 2 * PI_F / ROUND), exact::cos(static_cast<float>(k) * 2 * PI_F / ROUND)};
    return all;
  }();
  static bool fits(const Crowd &c, float px, float pz, float hx, float hz, float wide, int every = 1) {
    if (!c.walkable(px, pz)) return false;
    const FloorPlan &f = *c.plan;
    if (f.wall[static_cast<size_t>(f.cell(px, pz))] > wide + 2 * FloorPlan::CELL) return true;
    const auto &over = f.hops[f.twin_at(static_cast<size_t>(f.cell(px, pz)), c.doors)];  // near an edge the floor goes on somewhere else
    for (size_t k = 0; k < RING.size(); k += static_cast<size_t>(every)) {
      if (RING[k].x * hx + RING[k].z * hz < -.01f) continue;
      const float x = px + RING[k].x * wide, z = pz + RING[k].z * wide;
      if (!c.walkable(x, z) && (!over.cells || !c.walkable(x + over.x, z + over.z))) return false;
    }
    return true;
  }
  // How far somebody gets from there who only pushes that way for so many steps. For the tests: you yourself stay where you are.
  float shove(Crowd &c, float px, float pz, float wx, float wz, int times) const {
    Player other = *this;
    other.x = px, other.z = pz, other.jammed = 0, other.alone = false;  // somebody pushing, not the computer. Its rule against other people's trains is not a wall in the station
    for (int i = 0; i < times; i++) other.vx = wx, other.vz = wz, other.close.clear(), other.move(c, 0);
    return exact::hypot(other.x - px, other.z - pz);
  }
  // Is what you touch from here behind you, going this way? Nothing on your way and everything on it are both no.
  static bool leads_away(const Crowd &c, float px, float pz, float hx, float hz) {
    float on = 0;
    int touched = 0;
    for (const Spot &r : RING)
      if (!c.walkable(px + r.x * SIDEWAYS, pz + r.z * SIDEWAYS)) on += r.x * hx + r.z * hz, touched++;
    return touched && on < 0;
  }

private:
  static constexpr std::array<float, 9> TURNS{0.f, .35f, -.35f, .7f, -.7f, 1.05f, -1.05f, 1.35f, -1.35f};  // straight on, or along whatever is in the way
  inline static const std::array<Spot, 9> TURNED = [] {
    std::array<Spot, 9> all{};
    for (size_t i = 0; i < TURNS.size(); i++) all[i] = {exact::cos(TURNS[i]), exact::sin(TURNS[i])};
    return all;
  }();
  struct Near { size_t who; float x, z; };  // and how far to move them, if they are across an edge from us
  std::vector<Near> close, seen;

  // Someone right behind somebody else is out of sight until it is nearly too late.
  void look_around(const Crowd &c) {
    seen.clear();
    for (const Near &i : close) {
      float ax = c.x[i.who] + i.x - x, az = c.z[i.who] + i.z - z, distance = exact::hypot(ax, az);
      bool hidden = false;
      for (const Near &j : close) {
        float bx = c.x[j.who] + j.x - x, bz = c.z[j.who] + j.z - z, close_by = exact::hypot(bx, bz);
        hidden |= close_by < distance - .45f && close_by > .3f && ax * bx + az * bz > 0 && std::fabs(ax * bz - az * bx) < .20f * distance;
      }
      if (!hidden) seen.push_back(i);
    }
  }

  float was_left = 0, waited = 0;  // how far it was the last time we got anywhere, and how long ago that is

  // The computer never steps into a train that is not its train. The distance to a seat cannot say where
  // the doors are, because the plan counts the inside of a car twice and keeps people off the walls, so
  // at some platforms a seat is still seven weighted metres away from the edge. What matters is real
  // metres to the doorway, which the plan knows exactly: a door sill, a piece of floor past the edge, or
  // the car itself.
  int bound_for(const Crowd &c) const { return c.plan->goals[static_cast<size_t>(goal)].train; }
  int riding(const Crowd &c) const {  // inside a car, not merely on a sill at the platform edge
    const size_t at = static_cast<size_t>(c.plan->cell(x, z));
    return c.plan->door[at] ? -1 : c.plan->car[c.plan->zone[at]];
  }
  bool yours(const Crowd &c, int train) const {  // open, at your track, and the letter you were told to catch
    return train >= 0 && train == bound_for(c) && !c.doors.shut[static_cast<size_t>(train)] && (want < 0 || c.doors.showing[static_cast<size_t>(train)] == want);
  }
  int train_at(const Crowd &c, size_t at) const {
    const FloorPlan &f = *c.plan;
    if (f.onto[at][0]) return static_cast<int>(f.leads_into(at, c.doors)) - 1;
    // A sill runs a little onto the platform, so crossing one is not boarding, and forbidding every
    // sill traps the computer in the strip between a stair cheek and the edge. Its own train's sill
    // is different: that is the doorway it is waiting at.
    if (f.door[at]) return f.door[at] - 1 == bound_for(c) ? bound_for(c) : -1;
    if (f.hop[at]) return -1;  // the strip that hops off a shared track. Nobody can reach it without already being on that train
    return f.car[f.zone[at]];
  }
  // Floor the computer may use. It may leave the train it is standing in, and it may board its own.
  bool fits(const Crowd &c, float px, float pz, int from) const {
    // Only a hard plan needs this, where shared tracks put the wrong letter in your doorway. The older stations keep the walker they were tuned with, to the step, or old trips and their sounds move for no reason. A person can board anything either way.
    if (!alone || !c.plan->hard.people) return true;
    if (!c.walkable(px, pz)) return false;
    const int train = train_at(c, static_cast<size_t>(c.plan->cell(px, pz)));
    return train < 0 || train == from || yours(c, train);
  }
  // Real metres along the way to the doorway of the train it wants, or a big number when the doors are
  // not the next thing on the way. Following the way itself is what keeps a door behind a wall, or on
  // another sheet that happens to lie nearby, from counting.
  float doors_ahead(const Crowd &c) const {
    const FloorPlan &f = *c.plan;
    const int bound = bound_for(c);
    if (bound < 0 || riding(c) >= 0) return 1e9f;
    float px = x, pz = z;
    for (float gone = 0; gone < 2; gone += .125f) {
      const size_t at = static_cast<size_t>(f.cell(px, pz));
      if (f.door[at] == bound + 1 || f.car[f.zone[at]] == bound || f.onto[at][0] == bound + 1 || f.onto[at][1] == bound + 1) return gone;
      const uint8_t to = f.way(static_cast<size_t>(goal) * f.tastes, at);
      if (to == FloorPlan::STUCK) break;
      const float a = static_cast<float>(to) / 254.f * 2 * PI_F;
      px += exact::sin(a) * .125f, pz += exact::cos(a) * .125f;
      if (const uint8_t k = f.hop[static_cast<size_t>(f.cell(px, pz))]) px += f.hops[k].x, pz += f.hops[k].z;  // over the edge of a sheet, never through a train
    }
    return 1e9f;
  }
  // At the doors with no train of its own to step into. A step and more back from the sill is where
  // somebody waits: close enough to board when it comes, out of the way of the people getting off.
  bool waiting(const Crowd &c) const { return !yours(c, bound_for(c)) && doors_ahead(c) < 1.4f; }

  std::vector<Spot> escape;  // a way out the plan found, when going the way it points stopped working
  float anchor_x = 1e9f, anchor_z = 1e9f, stood = 0, out_for = 0;
  // The fan of directions only looks at a few spots ahead, and a few spots can all be open on the far side
  // of a stair cheek or a shut door sill while nothing between here and there is floor. So the computer and
  // the perfect driver notice what a person would, that they are still within a step of where they were a
  // second and a half ago, and follow a real way out cell by cell. Only floor they may use, and only floor a body fits on: backing out
  // never means boarding somebody else's train, or squeezing between a column and a door sill. Found again if the first one does not work either.
  const Spot *recovery(const Crowd &c, float dt) {
    if (exact::hypot(x - anchor_x, z - anchor_z) > .6f) anchor_x = x, anchor_z = z, stood = 0;
    else stood += dt;
    if (stood > 1.5f) {
      const FloorPlan &f = *c.plan;
      const int in = riding(c);
      // fits, not the car a zone belongs to. The strip past a platform edge belongs to the
      // platform and still leads into a train, and your own track can have the wrong letter
      // standing in it, so neither one is floor a way out may use. The train you are in and
      // an open train of your own are, which is exactly what fits already says everywhere else.
      const int car_here = f.car[f.zone[static_cast<size_t>(f.cell(x, z))]], bound = f.goals[static_cast<size_t>(goal)].train;
      escape = f.way_out(static_cast<size_t>(goal) * f.tastes, x, z, c.doors, [&](size_t cell, Spot at) {
        const int car = f.car[f.zone[cell]];
        return c.walkable(at.x, at.z) && fits(c, at.x, at.z, in) && (f.hard.people || car < 0 || car == car_here || car == bound) && solid_clear(c, at.x, at.z) > .19f && std::ranges::none_of(close, [&](const Near &n) { return exact::hypot(c.x[n.who] + n.x - at.x, c.z[n.who] + n.z - at.z) < .3f; });
      });
      out_for = 20, stood = -5;
    }
    if (out_for > 0 && (out_for -= dt) <= 0) escape.clear();
    return FloorPlan::next_step(escape, x, z);
  }
  void settled() { anchor_x = x, anchor_z = z, stood = 0, escape.clear(), out_for = 0; }  // waiting on purpose is not being trapped

  // Coming up to the ticket gates: pick a lane on the right with nobody in it, and line up with it.
  float gate_way(const Crowd &c, size_t route, size_t here, float to, float &snug) const {
    const FloorPlan &f = *c.plan;
    float least = 1e9f;
    for (const FloorPlan::Gate &g : f.gates) {
      const float gap = g.past(x, z), on = g.out.x * exact::sin(to) + g.out.z * exact::cos(to) > 0 ? 1.f : -1.f, off = g.aside(x, z);  // on: out or in
      if (std::fabs(off) > 7 || std::fabs(gap) > 4 || (gap * on > 0 && std::fabs(gap) > .9f)) continue;
      const float nearer = f.left(route, here) - f.left(route, static_cast<size_t>(f.cell(g.x, g.z)));
      if (nearer < -1.5f || nearer > exact::hypot(off, gap) * 1.5f + 1) continue;  // just the other side of a wall, or not on the way
      float busy = 0;
      for (const Near &i : close) busy += std::fabs(g.aside(c.x[i.who] + i.x, c.z[i.who] + i.z)) < .5f && std::fabs(g.past(c.x[i.who] + i.x, c.z[i.who] + i.z)) < 2.2f;
      const float cost = std::fabs(off) + busy * .8f + (c.wrong_half(static_cast<size_t>(f.cell(g.x, g.z)), g.out.x * on, g.out.z * on) ? 4.f : 0.f);
      if (cost < least) least = cost, to = exact::atan2(g.x + g.out.x * on * 1.1f - x, g.z + g.out.z * on * 1.1f - z), snug = std::fabs(gap) < 2 ? .1f : 1.f;
    }
    return to;
  }

  // How far the middle of somebody is from anything solid: the nearest cell with no floor, measured
  // to the cell itself rather than to its middle, and across a sheet edge where the floor goes on
  // somewhere else. Inside a train there is nothing to keep clear of.
public:
  static float solid_clear(const Crowd &c, float px, float pz) {
    const FloorPlan &f = *c.plan;
    const size_t here = static_cast<size_t>(f.cell(px, pz));
    if (f.car[f.zone[here]] >= 0 || f.wall[here] > GIRTH + .06f + 2 * FloorPlan::CELL) return 1;
    const auto &over = f.hops[f.twin_at(here, c.doors)];
    const auto sheet = [&](float sx, float sz) {
      float best = 1;
      const int cx = static_cast<int>((sx - f.x0) / FloorPlan::CELL), cz = static_cast<int>((sz - f.z0) / FloorPlan::CELL);
      for (int j = cz - 2; j <= cz + 2; j++)
        for (int i = cx - 2; i <= cx + 2; i++) {
          if (i < 0 || j < 0 || i >= f.w || j >= f.h) continue;
          const float ax = f.x0 + static_cast<float>(i) * FloorPlan::CELL, az = f.z0 + static_cast<float>(j) * FloorPlan::CELL;
          const size_t cell = static_cast<size_t>(j * f.w + i);
          const auto floor = [&](size_t n) { return f.open[n] && (f.onto[n][0] ? f.leads_into(n, c.doors) > 0 : !f.door[n] || !c.doors.shut[f.door[n] - 1u]); };
          if (floor(cell) || (over.cells && c.walkable(ax + FloorPlan::CELL / 2 + over.x, az + FloorPlan::CELL / 2 + over.z))) continue;  // solid on both sheets, or it is the edge itself
          best = std::min(best, exact::hypot(std::max({ax - sx, 0.f, sx - ax - FloorPlan::CELL}), std::max({az - sz, 0.f, sz - az - FloorPlan::CELL})));
        }
      return best;
    };
    float best = sheet(px, pz);
    // A turnstile lane is 72 cm of room between the bodies, but the plan is quarter-metre cells
    // and a diagonal row of them leaves a staircase 28 cm wide, which nobody could walk through.
    // In a lane the room is the lane's own, measured from its middle.
    if (best < .35f) for (const FloorPlan::Gate &g : f.gates)
      if (std::fabs(g.x - px) < 1.5f && std::fabs(g.z - pz) < 1.5f && std::fabs(g.aside(px, pz)) < .475f && std::fabs(g.past(px, pz)) < .9f) best = std::max(best, .36f - std::fabs(g.aside(px, pz)));
    return best;
  }
private:

  // Tries a fan of directions and takes the one that costs least: off course, near a wall, or into somebody.
  void find_way(const Crowd &c) {
    const FloorPlan &f = *c.plan;
    look_around(c);
    const uint8_t edge = f.twin_at(static_cast<size_t>(f.cell(x, z)), c.doors);
    size_t here = static_cast<size_t>(f.cell(x, z));
    if (f.trains.empty() && f.left(static_cast<size_t>(goal) * f.tastes, here) < 6) goal = (goal * 5 + 3) % static_cast<int>(f.goals.size());
    if (bound_for(c) >= 0) {
      if (f.left(static_cast<size_t>(goal) * f.tastes, here) < .6f) return void((vx *= .9f, vz *= .9f));  // arrived, inside it
      const float left = f.left(static_cast<size_t>(goal) * f.tastes, here), doors = f.hard.people ? doors_ahead(c) : left - 4.6f;
      const bool wait = f.hard.people ? doors < 1.4f && !yours(c, bound_for(c)) : left < 6 && (c.doors.shut[static_cast<size_t>(bound_for(c))] || (want >= 0 && c.doors.showing[static_cast<size_t>(bound_for(c))] != want)) && (f.car[f.zone[here]] < 0 || f.door[here]);
      if (wait) {  // wait for it, but not in the doorway
        const float a = static_cast<float>(f.way(static_cast<size_t>(goal) * f.tastes, here)) / 254.f * 2 * PI_F, back = (f.hard.people ? doors < 1.1f : left < 5.5f) ? -1.f : 0.f;
        waited = 0, settled();
        return void((vx += (exact::sin(a) * back - vx) * .1f, vz += (exact::cos(a) * back - vz) * .1f));
      }
    }
    if (const Spot *step = recovery(c, STEP)) {
      const float a = exact::atan2(step->x - x, step->z - z), pace = WALK * legs() * (f.steep[here] ? .72f : 1.f), k = std::min(1.f, STEP * 5);
      vx += (exact::sin(a) * pace - vx) * k, vz += (exact::cos(a) * pace - vz) * k;
      if (exact::hypot(vx, vz) > .15f) yaw += std::remainder(exact::atan2(vx, vz) - yaw, 2 * PI_F) * std::min(1.f, STEP * 2.2f);
      return;
    }
    float to = static_cast<float>(f.way(static_cast<size_t>(goal) * f.tastes, here)) / 254.f * 2 * PI_F, best = 1e9f, take = to, pace = 0;
    float now = exact::atan2(vx, vz), snug = 1;
    to = gate_way(c, static_cast<size_t>(goal) * f.tastes, here, to, snug);
    if (const float left = f.left(static_cast<size_t>(goal) * f.tastes, here); std::fabs(left - was_left) > .5f) was_left = left, waited = 0;
    waited += STEP;
    const float manners = 5.5f / (1 + 2 * std::max(0.f, waited - 1.5f));  // nobody dances round somebody for ever
    best = 1e9f, take = to;
    for (int k = -9; k <= 9; k++)
      for (float speed : {WALK, WALK * .65f, WALK * .3f}) {
        float a = to + static_cast<float>(k) * .16f, hx = exact::sin(a) * speed, hz = exact::cos(a) * speed;
        float cost = std::fabs(static_cast<float>(k)) * .10f + std::fabs(std::remainder(a - now, 2 * PI_F)) * .28f + (1 - speed / WALK) * 1.7f;
        for (float t : {.3f, .7f, 1.2f}) {
          float px = x + hx * t, pz = z + hz * t;
          if (edge && !c.walkable(px, pz)) px += f.hops[edge].x, pz += f.hops[edge].z;  // over the edge ahead
          const size_t there = static_cast<size_t>(f.cell(px, pz));
          cost += !c.walkable(px, pz) || !fits(c, px, pz, riding(c)) ? 5.f : std::max(0.f, .55f - f.wall[there]) * 3 * snug + std::max(0.f, -f.right_side(there, exact::sin(to), exact::cos(to))) * .25f;
        }
        for (const Near &i : seen) {
          size_t j = i.who;
          float dx = c.x[j] + i.x - x, dz = c.z[j] + i.z - z, wx = hx - c.vx[j], wz = hz - c.vz[j], t = std::clamp((dx * wx + dz * wz) / (wx * wx + wz * wz + .03f), 0.f, 2.6f), miss = exact::hypot(dx - wx * t, dz - wz * t);
          if (miss < .72f) cost += (.72f - miss) * manners * (1.f - t / 3.2f);
        }
        if (cost < best) best = cost, take = a, pace = speed;
      }
    float k = std::min(1.f, STEP * 5);
    pace *= legs() * (f.steep[here] ? .72f : 1.f);
    vx += (exact::sin(take) * pace - vx) * k, vz += (exact::cos(take) * pace - vz) * k;
    if (exact::hypot(vx, vz) > .15f) yaw += std::remainder(exact::atan2(vx, vz) - yaw, 2 * PI_F) * std::min(1.f, STEP * 2.2f);
  }


  // How long the rest of the trip takes at best, in seconds, for every cell: the shortest
  // way at hurrying speed for the surface under it, with nobody there. The plan's own field
  // is for a crowd, and it charges up to double near a wall, 1.7 times for the wrong half
  // of the stairs, eight times at a gate and twice through a train, which is good manners
  // and a poor speedrun. This one only keeps a little room from the walls, so a narrow
  // passage still guides you down its middle. Found once for a floor and a goal and kept,
  // because the search warms it long before anybody watches the run.
public:
  const std::vector<float> &seconds_field(const Crowd &c) {
    if (field && field_goal == goal) return *field;
    const FloorPlan &f = *c.plan;
    uint64_t hash = 1469598103934665603u ^ static_cast<uint64_t>(f.w * 131 + f.h);
    auto mix = [&](const auto &v) { for (size_t i = 0; i < v.size(); i++) hash = (hash ^ v[i]) * 1099511628211u; hash ^= v.size(); };
    mix(f.open), mix(f.door), mix(f.steep), mix(f.belt), mix(f.hop), mix(f.zone);
    for (const auto &g : f.goals) for (char ch : g.name) hash = (hash ^ static_cast<uint8_t>(ch)) * 1099511628211u;
    for (int t : same_train) hash = (hash ^ static_cast<uint64_t>(t + 17)) * 1099511628211u;
    static std::mutex lock;
    static std::vector<std::tuple<uint64_t, int, std::shared_ptr<const std::vector<float>>>> kept;
    std::lock_guard held(lock);
    for (auto &[h, g, it] : kept)
      if (h == hash && g == goal) return field_goal = goal, *(field = it);
    auto out = std::make_shared<std::vector<float>>(f.cells(), 1e9f);
    using Item = std::pair<float, int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<>> q;
    const int bound = f.goals[static_cast<size_t>(goal)].train;
    const std::vector<int> mine = same_train.empty() ? std::vector<int>{bound} : same_train;
    auto is_mine = [&](int t) { return std::ranges::contains(mine, t); };
    for (size_t i = 0; i < f.cells(); i++)
      if (f.open[i] && (bound >= 0 ? is_mine(f.car[f.zone[i]]) && !f.door[i] : static_cast<int>(f.zone[i]) == f.goals[static_cast<size_t>(goal)].street)) (*out)[i] = 0, q.push({0, static_cast<int>(i)});
    std::vector<int> hop_head(f.cells(), -1), hop_from, hop_next;
    auto add_hop = [&](int to, int from) { if (to >= 0 && to < static_cast<int>(f.cells())) hop_from.push_back(from), hop_next.push_back(hop_head[static_cast<size_t>(to)]), hop_head[static_cast<size_t>(to)] = static_cast<int>(hop_from.size()) - 1; };
    for (size_t i = 0; i < f.cells(); i++) {
      if (!f.open[i]) continue;
      if (f.hop[i]) add_hop(static_cast<int>(i) + f.hops[f.hop[i]].cells, static_cast<int>(i));
      for (uint8_t t : f.onto[i])
        if (t && is_mine(t - 1)) add_hop(static_cast<int>(i) + f.hops[f.trains[t - 1].into].cells, static_cast<int>(i));  // into your train; every other train is a wall with doors that may be shut
    }
    while (!q.empty()) {
      auto [d, cell] = q.top();
      q.pop();
      if (d > (*out)[static_cast<size_t>(cell)]) continue;
      auto relax = [&](int n, float v) { if (v < (*out)[static_cast<size_t>(n)]) (*out)[static_cast<size_t>(n)] = v, q.push({v, n}); };
      for (int e = hop_head[static_cast<size_t>(cell)]; e >= 0; e = hop_next[static_cast<size_t>(e)]) relax(hop_from[static_cast<size_t>(e)], d);
      const int cx = cell % f.w, cz = cell / f.w;
      for (int dz = -1; dz <= 1; dz++)
        for (int dx = -1; dx <= 1; dx++) {
          if (!dx && !dz) continue;
          const int nx = cx - dx, nz = cz - dz;  // the predecessor walks this step to get here
          if (nx < 0 || nz < 0 || nx >= f.w || nz >= f.h) continue;
          const size_t n = static_cast<size_t>(nz * f.w + nx);
          if (!f.open[n] || f.hop[n] || f.onto[n][0]) continue;
          if (dx && dz && (!f.open[static_cast<size_t>(cz * f.w + nx)] || !f.open[static_cast<size_t>(nz * f.w + cx)])) continue;
          const int here_car = f.car[f.zone[static_cast<size_t>(cell)]], there_car = f.car[f.zone[n]];
          if (here_car != there_car && ((here_car >= 0 && there_car >= 0) || (here_car >= 0 && !is_mine(here_car)) || (f.door[static_cast<size_t>(cell)] != std::max(here_car, there_car) + 1 && f.door[n] != std::max(here_car, there_car) + 1))) continue;  // out of any train, into only yours
          const float len = FloorPlan::CELL * (dx && dz ? 1.4142f : 1.f), ux = static_cast<float>(dx) * FloorPlan::CELL / len, uz = static_cast<float>(dz) * FloorPlan::CELL / len;
          const Spot carry = f.belts[f.belt[n]];
          const float speed = HURRY * (f.steep[n] ? .85f : 1.f) + carry.x * ux + carry.z * uz;
          if (speed < .3f) continue;
          relax(static_cast<int>(n), d + len / speed + std::max(0.f, .5f - f.wall[n]) * .05f);
        }
    }
    kept.push_back({hash, goal, out});
    if (kept.size() > 6) kept.erase(kept.begin());
    return field_goal = goal, *(field = out);
  }
  float seconds_left(const Crowd &c, float px, float pz) {
    const FloorPlan &f = *c.plan;
    const std::vector<float> &all = seconds_field(c);
    const float v = all[static_cast<size_t>(f.cell(px, pz))];
    if (v < 1e8f) return v;
    float best = 1e9f;  // a cell the field never reached: the nearest one it did
    const int cx = static_cast<int>((px - f.x0) / FloorPlan::CELL), cz = static_cast<int>((pz - f.z0) / FloorPlan::CELL);
    for (int z = cz - 3; z <= cz + 3; z++)
      for (int x = cx - 3; x <= cx + 3; x++)
        if (x >= 0 && z >= 0 && x < f.w && z < f.h) best = std::min(best, all[static_cast<size_t>(z * f.w + x)]);
    return best < 1e8f ? best + 1 : 400.f;
  }

private:
  // Plays to win, on the same keys, legs and breath as you. A move is one of these ways
  // for a second: how much room to give people, how far ahead to look, which side to lean
  // to when two lines are as good, what to do with its breath, and which gate of a row to
  // take. The search picks a way a second, so a walk to get its breath back, a squeeze
  // past somebody and another gate are all things it can actually choose.
  struct Way { Style style; float lean; int breath; int gate; int field; float turn; bool narrow; };  // breath: 0 planned, 1 hurry, 2 walk
  static constexpr std::array<Way, 16> WAYS{{
      {{.60f, .8f, false}, -.9f, 1, -1, 0, 0, false}, {{.50f, .7f, false}, -.45f, 1, 0, 0, 0, false}, {{.70f, .9f, false}, 0, 1, -1, 0, 0, false}, {{.58f, 1.3f, false}, .45f, 1, 1, 0, 0, false},
      {{.55f, .8f, true}, .9f, 3, -1, 0, 0, false},  {{.60f, .5f, false}, -1.4f, 1, -1, 0, 0, false}, {{.60f, .8f, false}, 1.4f, 0, 0, 2, 0, false}, {{.55f, .8f, false}, 0, 2, -1, 0, 0, false},
      {{.60f, .8f, false}, 0, 1, -1, 0, -.6f, false}, {{.60f, .8f, false}, 0, 1, -1, 0, .6f, false},
      // The narrow ways the computer always had, exactly as they were. The search runs them
      // first, so nothing it finds later can be worse than what it used to find.
      {{.60f, .8f, false}, 0, 1, -1, 0, 0, true}, {{.50f, .7f, false}, 0, 1, -1, 0, 0, true}, {{.70f, .9f, false}, 0, 1, -1, 0, 0, true},
      {{.58f, 1.3f, false}, 0, 1, -1, 0, 0, true}, {{.55f, .8f, true}, 0, 3, -1, 0, 0, true}, {{.60f, .5f, false}, 0, 1, -1, 0, 0, true},
  }};
  void race(const Crowd &c) {
    const Way &w = WAYS[moves[std::min(moves.size() - 1, static_cast<size_t>(moved / 120))] % WAYS.size()];
    if (moved++ % 4 == 0) decide(c, w), take += w.turn;
    yaw += std::remainder(take - yaw, 2 * PI_F) * std::min(1.f, STEP * 7);
    keys.forward = exact::cos(take - yaw) * push, keys.right = -exact::sin(take - yaw) * push;
    drive(c);
  }
  float take = 0, push = 0, boxed = 0;  // which way it is going, how hard, and how many seconds it has been hemmed in
  std::shared_ptr<const std::vector<float>> field;
  int field_goal = -1;
  int chosen_gate = -1;
  float chosen_dir = 0;

  // Of all the ways it could go for the next second or two, the one that ends up nearest without touching anybody.
  void decide(const Crowd &c, const Way &way) {
    const Style &s = way.style;
    const int use_field = way.field, use_gate = way.gate >= 0 ? 1 : 0;
    const FloorPlan &f = *c.plan;
    const size_t route = static_cast<size_t>(goal) * f.tastes, here = static_cast<size_t>(f.cell(x, z));
    push = 0;
    const int bound = bound_for(c);
    const float remaining = seconds_left(c, x, z);
    const std::vector<int> mine = same_train.empty() ? std::vector<int>{bound} : same_train;
    if (f.hard.people && waiting(c)) return settled();  // at the doors, and what is in is not its train
    if (!f.hard.people && way.narrow && bound >= 0 && f.car[f.zone[here]] != bound && f.left(route, here) < 4.7f && (c.doors.shut[static_cast<size_t>(bound)] || c.doors.showing[static_cast<size_t>(bound)] != want)) return settled();
    if (!f.hard.people && !way.narrow && bound >= 0 && !std::ranges::contains(mine, static_cast<int>(f.car[f.zone[here]])) && remaining < 1.1f &&
        std::ranges::none_of(mine, [&](int t) { return !c.doors.shut[static_cast<size_t>(t)] && (t != bound || c.doors.showing[static_cast<size_t>(t)] == want); }))
      return settled();
    // Breath over the whole trip, not by style: the stairs and the last stretch always get
    // it, a clear hall gets it while there is some, and a crowd is where it comes back,
    // because hurrying into somebody's back buys nothing. A way can still say hurry or
    // walk for this second, and the search keeps whichever really was faster.
    const bool crowded = std::ranges::any_of(close, [&](const Near &i) { return exact::hypot(c.x[i.who] + i.x - x, c.z[i.who] + i.z - z) < 1.4f; });
    keys.hurry = can_hurry && way.breath != 2 && (way.breath == 1 || (way.breath == 3 && f.steep[here]) || (way.breath == 0 && f.steep[here]) || (way.breath == 0 && (remaining <= breath * PUFF + 1 || breath > .45f || (breath > .15f && !crowded))));
    const Spot *recovery_out = recovery(c, 4 * STEP);
    const Spot *out = !way.narrow && f.car[f.zone[here]] >= 0 ? nullptr : recovery_out;  // in a car the door is the way out; a cell path can point through its wall
    boxed = exact::hypot(vx, vz) < .6f ? boxed + 4 * STEP : 0.f;
    const float care = 3 / (1 + 2 * boxed);  // nobody waits for ever
    float to = out ? exact::atan2(out->x - x, out->z - z) : static_cast<float>(f.way(route, here)) / 254 * 2 * PI_F;
    float snug = 1;
    // The whole body only has to be played out where something solid could reach it before the
    // next decision or two. In an open hall this is the old fan, at the old price.
    const bool careful = out || f.wall[here] < 1.4f || std::ranges::any_of(close, [&](const Near &i) { return (c.x[i.who] + i.x - x) * (c.x[i.who] + i.x - x) + (c.z[i.who] + i.z - z) * (c.z[i.who] + i.z - z) < .64f; });
    if (use_gate != 1 && (use_gate == 2 || f.wall[here] < 1.4f) && !out) to = gate_way(c, route, here, to, snug);
    // A turnstile is chosen once, from several metres away, and then committed to. Picking
    // again thirty times a second, only once a wall was within 1.4m, meant arriving at
    // whichever cabinet happened to be there and stopping in it. The choice counts who is
    // in the channel and how badly the lane's own cells snag a body, because a diagonal
    // lane is a staircase of quarter-metre cells and some of them a body simply fits
    // through better than others. Then it lines up with the middle before the cabinet
    // begins, and the reader is tapped by the ordinary gate code on the way through.
    const FloorPlan::Gate *aim_gate = nullptr;
    float gate_dir = 0;
    if (chosen_gate >= 0) {
      const auto &g = f.gates[static_cast<size_t>(chosen_gate)];
      if (-chosen_dir * g.past(x, z) < -2.2f || exact::hypot(g.x - x, g.z - z) > 14) chosen_gate = -1;
    }
    if (use_gate == 1 && chosen_gate < 0 && !out) {
      std::vector<std::pair<float, int>> row;
      for (size_t gi = 0; gi < f.gates.size(); gi++) {
        const auto &g = f.gates[gi];
        const float dist = exact::hypot(g.x - x, g.z - z), past = g.past(x, z), dir = past > 0 ? -1.f : 1.f, along = -dir * past;
        if (dist > 9 || along < .4f || along > 8 || std::fabs(g.aside(x, z)) > 7) continue;
        const float there = seconds_left(c, g.x, g.z);
        if (remaining - there < dist / 6 || remaining > there + dist / 2.5f + 1) continue;  // a gate on the way is about as much closer as it is far
        float busy = 0, snag = 0;
        for (const Near &i : close) busy += std::fabs(g.aside(c.x[i.who] + i.x, c.z[i.who] + i.z)) < .55f && std::fabs(g.past(c.x[i.who] + i.x, c.z[i.who] + i.z)) < 2.4f;
        for (float d = -1; d <= 1; d += .1f) snag += !fits(c, g.x + g.out.x * d, g.z + g.out.z * d, g.out.x * dir, g.out.z * dir, SIDEWAYS, 2);
        row.push_back({there * 4 + dist + busy * 3.f + snag * .7f + std::fabs(g.aside(x, z)) * .3f, static_cast<int>(gi)});
      }
      std::ranges::sort(row);
      if (!row.empty()) chosen_gate = row[static_cast<size_t>(std::min<int>(way.gate, static_cast<int>(row.size()) - 1))].second, chosen_dir = f.gates[static_cast<size_t>(chosen_gate)].past(x, z) > 0 ? -1.f : 1.f;
    }
    if (chosen_gate >= 0 && !out) {
      aim_gate = &f.gates[static_cast<size_t>(chosen_gate)], gate_dir = chosen_dir;
      const float along = -gate_dir * aim_gate->past(x, z), point = along > 3.5f ? -2.0f : 1.8f;  // line up first, then through
      to = exact::atan2(aim_gate->x + aim_gate->out.x * gate_dir * point - x, aim_gate->z + aim_gate->out.z * gate_dir * point - z);
    }
    if (const int car = f.car[f.zone[here]]; !way.narrow && car >= 0 && !std::ranges::contains(mine, car) && !out && boxed > .3f) {
      // Get off through a door that is actually there. Following a field through a car
      // wall, with somebody in the doorway, is how a whole trip used to find no run at all.
      float least = 1e9f;
      for (Spot d : f.trains[static_cast<size_t>(car)].doors) {
        const Spot o = f.trains[static_cast<size_t>(car)].out(d);
        const float cost = exact::hypot(d.x - x, d.z - z) + seconds_left(c, d.x + o.x, d.z + o.z) * 2;
        if (cost < least) least = cost, to = exact::atan2(d.x + o.x * .8f - x, d.z + o.z * .8f - z);
      }
    }
    if (!way.narrow && boxed > 2.f) {  // stuck fast: go somewhere else for a second, and the search keeps whichever way out worked
      take = to + way.lean + static_cast<float>(static_cast<int>(moved / 120) % 3 - 1) * .8f, push = 1;
      return;
    }
    std::array<Near, 64> near_close; size_t near_n = 0;
    if (careful) for (const Near &i : close) if (near_n < near_close.size() && (c.x[i.who] + i.x - x) * (c.x[i.who] + i.x - x) + (c.z[i.who] + i.z - z) * (c.z[i.who] + i.z - z) < 6.25f) near_close[near_n++] = i;
    const float legs_now = legs(), ease = 1 - std::pow(1 - STEP * 8, 4.f);
    const float now = exact::atan2(vx, vz), climb = f.steep[here] ? .85f : 1.f, top = (keys.hurry && !winded && breath > .03f ? HURRY : WALK) * legs() * climb;
    float best = 1e9f;
    const std::array<float, 3> shares = !way.narrow && boxed > .8f ? std::array<float, 3>{1.f, 1.f, 1.f} : careful ? std::array<float, 3>{1.f, .75f, .5f} : std::array<float, 3>{1.f, .5f, 0};  // hemmed in for a while: push, do not dawdle
    for (int k = careful ? -18 : -13; k <= (careful ? 18 : 13); k++)
      for (int si = 0; si < (careful ? 3 : 2); si++) {
        const float share = shares[static_cast<size_t>(si)];
        const float a = to + static_cast<float>(k) * (careful ? .09f : .13f), sa = exact::sin(a), ca = exact::cos(a), ux = sa * top * share, uz = ca * top * share;
        float px = x, pz = z, wx = vx, wz = vz, cost = std::fabs(std::remainder(a - now, 2 * PI_F)) * .12f + (share < 1 ? .1f : 0.f);
        // The way it would really go, with the legs it really has: still carrying the speed it came
        // in with, carried by an escalator, and shoved by whoever is right there. Every place along
        // it is charged for how much of the body would be inside something solid, and the worst
        // place most of all, so a corner is laid wide enough for the whole body and a little over.
        // People are only in the crowd cost below, so squeezing past somebody stays allowed.
        const float horizon = std::max(s.ahead, .8f), dt = 4 * STEP;
        float worst = 1;
        if (!careful) {
          const Spot carry = f.belts[f.belt[here]];
          const int steps = 1 + static_cast<int>(top * share * s.ahead / .2f);
          for (int i = 0; i < steps; i++) {
            const float nx = px + (ux + carry.x) * s.ahead / static_cast<float>(steps), nz = pz + (uz + carry.z) * s.ahead / static_cast<float>(steps);
            if (fits(c, nx, pz, nx - px, 0, SIDEWAYS, 2) && fits(c, nx, pz, riding(c))) px = nx;
            if (fits(c, px, nz, 0, nz - pz, SIDEWAYS, 2) && fits(c, px, nz, riding(c))) pz = nz;
            if (const uint8_t e = f.hop_at(static_cast<size_t>(f.cell(px, pz)), c.doors)) px += f.hops[e].x, pz += f.hops[e].z;
          }
        }
        for (float t = dt; careful && t <= horizon + 1e-4f; t += dt) {
          const size_t cell = static_cast<size_t>(f.cell(px, pz));
          const Spot carry = f.belts[f.belt[cell]];
          const float speed = (keys.hurry && !winded && breath > .03f ? HURRY : WALK) * legs_now * (f.steep[cell] ? keys.hurry ? .85f : .72f : 1.f) * share;
          wx += (sa * speed - wx) * ease, wz += (ca * speed - wz) * ease;
          float nx = px + (wx + carry.x) * dt, nz = pz + (wz + carry.z) * dt;
          for (size_t ni = 0; ni < near_n; ni++) { const Near &i = near_close[ni];
            float dx = nx - (c.x[i.who] + i.x + c.vx[i.who] * t), dz = nz - (c.z[i.who] + i.z + c.vz[i.who] * t);
            if (dx * dx + dz * dz < .25f) if (const float d = exact::hypot(dx, dz); d > 1e-4f) nx += dx / d * (.5f - d) * .27f, nz += dz / d * (.5f - d) * .27f;
          }
          // And sliding along whatever is in the way, the way moving does it, because that slide
          // is where most of the cutting through colliders came from.
          const float dx = nx - px, dz = nz - pz, step = exact::hypot(dx, dz);
          bool free = step <= 1e-6f;
          for (float wide : {GIRTH, SIDEWAYS})
            for (const Spot turn : TURNED) {
              const float co = turn.x, si = turn.z, ux2 = (dx * co + dz * si) / step, uz2 = (dz * co - dx * si) / step, rx = ux2 * step * co, rz = uz2 * step * co;
              if (free || !fits(c, px + rx, pz + rz, ux2, uz2, wide, 2) || !fits(c, px + rx, pz + rz, riding(c)) || (f.hard.people && !f.through_the_doors(px, pz, px + rx, pz + rz, c.doors))) continue;
              if (const float along = wx * ux2 + wz * uz2; si != 0) wx = ux2 * along, wz = uz2 * along;
              px += rx, pz += rz, free = true;
            }
          if (!free) wx = wz = 0;
          if (const uint8_t e = f.hop_at(static_cast<size_t>(f.cell(px, pz)), c.doors)) px += f.hops[e].x, pz += f.hops[e].z;
          const float clear = solid_clear(c, px, pz);
          if (t < .55f) worst = std::min(worst, clear);
          cost += std::max(0.f, GIRTH + .06f - clear) * (t < .5f ? 120.f : 16.f) * dt + std::max(0.f, GIRTH - clear) * (t < .5f ? 1600.f : 120.f) * dt;
        }
        cost += (use_field == 2 ? f.left_from(route, px, pz) + seconds_left(c, px, pz) * 6 : use_field ? seconds_left(c, px, pz) * 12 : f.left_from(route, px, pz)) - way.lean * .06f * ((px - x) * exact::cos(to) - (pz - z) * exact::sin(to)) + (aim_gate ? std::fabs(aim_gate->aside(px, pz)) * (-gate_dir * aim_gate->past(px, pz) < 3 ? .4f : .1f) : 0.f) + (careful ? std::max(0.f, GIRTH + .03f - worst) * 35.f : std::max(0.f, .30f - f.wall[static_cast<size_t>(f.cell(px, pz))]) * 1.5f);
        for (const Near &i : close) {
          const float dx = c.x[i.who] + i.x - x, dz = c.z[i.who] + i.z - z, wx = ux - c.vx[i.who], wz = uz - c.vz[i.who], fast = wx * wx + wz * wz, t = std::clamp((dx * wx + dz * wz) / (fast + .03f), 0.f, s.ahead + .3f), miss = exact::hypot(dx - wx * t, dz - wz * t), soon = 1 - t / (s.ahead + 1);
          if (miss < s.room) cost += (s.room - miss) * care * soon;
          if (miss < .43f && fast > 2) cost += care * .3f * soon;  // that would be a stumble
        }
        if (cost < best) best = cost, take = a, push = share;
      }
  }

  void drive(const Crowd &c) {
    keys.hurry &= can_hurry;
    const float climb = c.plan->steep[static_cast<size_t>(c.plan->cell(x, z))] ? (keys.hurry ? .85f : .72f) : 1.f;  // hurrying takes them two at a time
    winded = breath <= 0 || (winded && breath < .3f);  // out of puff: no more until some of it is back
    const bool burst = keys.hurry && !winded && (keys.forward != 0 || keys.right != 0);
    breath = std::clamp(breath + (burst ? -STEP / PUFF : STEP / REST), 0.f, 1.f);
    float len = std::max(1.f, exact::hypot(keys.forward, keys.right)), speed = (burst ? HURRY : WALK) * legs() * climb, s = exact::sin(yaw), co = exact::cos(yaw), k = std::min(1.f, STEP * 8);
    vx += ((s * keys.forward - co * keys.right) / len * speed - vx) * k, vz += ((co * keys.forward + s * keys.right) / len * speed - vz) * k;
  }

  void gates(const FloorPlan &f, float &nx, float &nz) {
    int close_by = -1;
    for (size_t i = 0; i < f.gates.size(); i++)
      if (std::fabs(f.gates[i].aside(x, z)) < .5f && std::fabs(f.gates[i].past(x, z)) < READER * 2.4f) close_by = static_cast<int>(i);
    if (close_by != gate) gate = close_by, paid = false;
    refused = std::max(0.f, refused - STEP);
    if (gate < 0) return void(keys.tap = false);
    const FloorPlan::Gate &g = f.gates[static_cast<size_t>(gate)];
    const float gap = g.past(x, z), then = g.past(nx, nz), going = vx * g.out.x + vz * g.out.z;
    if (going > .2f && !paid) {  // leaving is free
      paid = true;
      if (std::fabs(gap) < .5f) heard |= CLUNK;
    }
    if (alone && std::fabs(gap) < READER * .8f) keys.tap = true;
    if (keys.tap && !paid && refused <= 0) {
      paid = std::fabs(gap) < READER;
      heard |= paid ? BEEP : NO;
      if (!paid) refused = .7f;
    }
    keys.tap = false;
    if (gap * then < 0 || std::fabs(then) < .16f) {
      if (paid) return;
      if (std::fabs(going) > .8f) heard |= CLUNK;
      nx -= g.out.x * (then - gap), nz -= g.out.z * (then - gap), vx -= g.out.x * going, vz -= g.out.z * going;
    }
    if (paid && std::fabs(gap) > READER && gap * going > 0) paid = false;
  }

  // Caught in closing doors: out to whichever side is nearer.
  void squeeze_out(const Crowd &c, float &nx, float &nz) {
    for (float r = FloorPlan::CELL; r < 1.2f; r += FloorPlan::CELL)
      for (int k = 0; k < 8; k++) {
        float a = static_cast<float>(k) * PI_F / 4, dx = exact::sin(a), dz = exact::cos(a);
        if (!c.walkable(x + dx * r, z + dz * r) || !fits(c, x + dx * r, z + dz * r, riding(c))) continue;
        x += dx * 2 * STEP, z += dz * 2 * STEP, nx = x, nz = z;
        return;
      }
  }

  void move(Crowd &c, float between) {
    const FloorPlan &f = *c.plan;
    const int from = riding(c);  // the computer may leave this one. No other train but its own is floor to it
    const Spot carry = f.belts[f.belt[static_cast<size_t>(f.cell(x, z))]];
    float nx = x + (vx + carry.x) * STEP, nz = z + (vz + carry.z) * STEP;
    // Somebody you lean on for a quarter of a second takes a half step to whichever side
    // has room, the way a real commuter does, and you slide past their shoulder. Only onto
    // floor in the same part of the station, clear of walls, the platform edge and everybody
    // else, so nobody is ever pushed anywhere they couldn't have walked.
    if (c.parts && !held && !alone) {  // a person on the keys; the computer already picks its line
      int touching = -1; float td = .58f, tdx = 0, tdz = 0;
      for (const Near &i : close) {
        const float dx = c.x[i.who] + i.x - x, dz = c.z[i.who] + i.z - z, d = exact::hypot(dx, dz);
        if (d < td && vx * dx + vz * dz > .1f && !c.bumps[i.who]) touching = static_cast<int>(i.who), td = d, tdx = dx / std::max(d, .05f), tdz = dz / std::max(d, .05f);
      }
      leaning = touching < 0 || exact::hypot(vx, vz) > 1.2f ? 0 : touching == leaned_on ? leaning + STEP : STEP, leaned_on = touching;
      if (touching >= 0 && leaning > .25f) {
        const size_t j = static_cast<size_t>(touching);
        float best = -1; Spot to{c.x[j], c.z[j]};
        for (float side : {1.f, -1.f}) {
          const float sx = -tdz * side, sz = tdx * side, px = c.x[j] + sx * .5f, pz = c.z[j] + sz * .5f;
          const size_t at = static_cast<size_t>(f.cell(px, pz));
          if (!c.walkable(px, pz) || f.zone[at] != f.zone[static_cast<size_t>(f.cell(c.x[j], c.z[j]))] || f.wall[at] < .32f || (!f.edge.empty() && f.edge[at] < .55f && f.car[f.zone[at]] < 0)) continue;
          float room = f.wall[at];
          for (size_t k = 0; k < c.x.size() && room > .38f; k++) if (k != j) room = std::min(room, exact::hypot(c.x[k] - px, c.z[k] - pz));
          if (room > best && room > .38f) best = room, to = {px, pz};
        }
        if (best > 0) {
          const float dx = to.x - c.x[j], dz = to.z - c.z[j], d = exact::hypot(dx, dz), step = std::min(d, 1.7f * STEP);
          if (d > .01f && c.walkable(c.x[j] + dx / d * step, c.z[j] + dz / d * step)) c.x[j] += dx / d * step, c.z[j] += dz / d * step, c.looks[j] = Crowd::AT_YOU;
        }
        // And you turn a shoulder to them. On an escalator nobody has room to step aside,
        // so this half is the one that gets you past a standing file.
        float room_best = -1; Spot nudge{};
        for (float side : {1.f, -1.f}) {
          const float sx = -tdz * side, sz = tdx * side, px = x + sx * .4f, pz = z + sz * .4f;
          if (!fits(c, px, pz, sx, sz, SQUEEZED)) continue;
          const float room = f.wall[static_cast<size_t>(f.cell(px, pz))];
          if (room > room_best) room_best = room, nudge = {sx, sz};
        }
        nx += nudge.x * .85f * STEP, nz += nudge.z * .85f * STEP;
      }
    }
    for (const Near &i : close) {
      size_t j = i.who;
      float dx = nx - i.x - (c.last_x[j] + (c.x[j] - c.last_x[j]) * between), dz = nz - i.z - (c.last_z[j] + (c.z[j] - c.last_z[j]) * between), d = exact::hypot(dx, dz);
      if (d > .5f || d < 1e-4f || held) continue;  // nobody shoves you before it has started
      dx /= d, dz /= d;
      float rx = vx - c.vx[j], rz = vz - c.vz[j], fast = exact::hypot(rx, rz);
      if (d < .41f && fast > 1.5f && since_hit > .9f && rx * dx + rz * dz < .2f) {
        hits++, since_hit = 0, shaken = 1;
        hit_side = dx * exact::cos(yaw) - dz * exact::sin(yaw) > 0 ? 1.f : -1.f;
        c.bump(j, -dx * .9f + vx * .2f, -dz * .9f + vz * .2f, !alone && -(vx * dx + vz * dz) > .85f);  // only a bump you caused by walking into them counts, and the computer never earns one
        vx = vx * .2f + dx * .55f, vz = vz * .2f + dz * .55f;
      }
      nx += dx * (.5f - d) * std::min(1.f, STEP * 9), nz += dz * (.5f - d) * std::min(1.f, STEP * 9);
      float into = -(vx * dx + vz * dz);
      if (into > 0) vx += dx * into * std::min(1.f, STEP * 7), vz += dz * into * std::min(1.f, STEP * 7);
    }
    if (!f.gates.empty()) gates(f, nx, nz);
    if (!c.walkable(x, z)) squeeze_out(c, nx, nz);
    // Straight on if there is room, or along whatever is in the way.
    const float dx = nx - x, dz = nz - z, step = exact::hypot(dx, dz);
    if (step > 1e-6f) {
      bool free = false;
      for (float wide : {GIRTH, SIDEWAYS})
        for (float turn : TURNS) {
          const float co = exact::cos(turn), si = exact::sin(turn), ux = (dx * co + dz * si) / step, uz = (dz * co - dx * si) / step, rx = ux * step * co, rz = uz * step * co;
          if (free || !fits(c, x + rx, z + rz, ux, uz, wide) || !fits(c, x + rx, z + rz, from) || !fits(c, x + rx + ux * GIRTH, z + rz + uz * GIRTH, from) || !f.through_the_doors(x, z, x + rx, z + rz, c.doors)) continue;
          if (const float along = vx * ux + vz * uz; turn != 0) vx = ux * along, vz = uz * along;
          x += rx, z += rz, free = true;
        }
      // Still nothing, and not for the first moment. Then slowly, sideways through a gap with floor behind it, or away from whatever you touch: there is always a way back out. A train is not one of those gaps, whatever the plan's cells do beside its sills: holding forward at a few curved doors used to squeeze you through the side of a car that was not there, and out onto the tracks.
      const bool squeeze = !free && jammed > .4f;
      jammed = std::clamp(jammed + (free ? -2 : 1) * STEP, 0.f, 1.f);
      for (float turn : TURNS) {
        if (free || !squeeze) break;
        const float co = exact::cos(turn), si = exact::sin(turn), ux = (dx * co + dz * si) / step, uz = (dz * co - dx * si) / step, rx = ux * step * co * .5f, rz = uz * step * co * .5f;
        const bool gap = c.walkable(x + ux * .3f, z + uz * .3f) && fits(c, x + rx, z + rz, ux, uz, SQUEEZED);
        if (!fits(c, x + rx, z + rz, from)) continue;  // a gap into somebody else's train is not a way out for the computer
        if (!f.through_the_doors(x, z, x + rx, z + rz, c.doors) || (!gap && !(c.walkable(x + rx, z + rz) && leads_away(c, x, z, ux, uz)))) continue;
        x += rx, z += rz, free = true;
      }
      if (!free) vx = vz = 0;
    }
    // A railing end or a column can leave every turned step technically free and the body
    // still in the same place, because a diagonal edge is a staircase of cells and the
    // turns cancel each other. What counts is getting anywhere. After a third of a second
    // of trying and staying put, the body slides along whatever it touches.
    if (c.parts && !alone && step > 1e-6f && exact::hypot(keys.forward, keys.right) > .2f) {
      if (exact::hypot(x - stuck_x, z - stuck_z) > .25f) stuck_x = x, stuck_z = z, stuck_for = 0;
      else stuck_for += STEP;
      if (stuck_for > .3f && std::ranges::none_of(close, [&](const Near &i) { return exact::hypot(c.x[i.who] + i.x - x, c.z[i.who] + i.z - z) < .7f; }) && (from >= 0 || f.edge.empty() || f.edge[static_cast<size_t>(f.cell(x, z))] > 1.1f)) {
        float best = -9; Spot go{};
        for (int k = 0; k < 16; k++) {
          const float a = static_cast<float>(k) * PI_F / 8, ux = exact::sin(a), uz = exact::cos(a), along = (ux * dx + uz * dz) / step;
          if (along < -.1f) continue;
          const float px = x + ux * .8f, pz = z + uz * .8f;
          bool tracks = false;
          for (float q = .1f; q <= .8f; q += .1f) { const size_t cell = static_cast<size_t>(f.cell(x + ux * q, z + uz * q)); tracks |= from < 0 && (f.car[f.zone[cell]] >= 0 || f.door[cell] || f.onto[cell][0] || !f.open[cell]); }
          if (tracks) continue;  // never onto the tracks
          if (!fits(c, px, pz, ux, uz, SQUEEZED) || !fits(c, px, pz, from) || !f.through_the_doors(x, z, px, pz, c.doors)) continue;
          const float score = along * .4f + f.wall[static_cast<size_t>(f.cell(px, pz))];
          if (score > best) best = score, go = {ux * 1.6f * STEP, uz * 1.6f * STEP};
        }
        if (best > -9) x += go.x, z += go.z;
      }
    }
    const bool east = c.walkable(x + GIRTH, z) && fits(c, x + GIRTH, z, from), west = c.walkable(x - GIRTH, z) && fits(c, x - GIRTH, z, from), south = c.walkable(x, z + GIRTH) && fits(c, x, z + GIRTH, from), north = c.walkable(x, z - GIRTH) && fits(c, x, z - GIRTH, from);
    if (east != west && f.through_the_doors(x, z, x + (east ? .8f : -.8f) * STEP, z, c.doors)) x += (east ? .8f : -.8f) * STEP;  // brushing along a wall eases you off it
    if (south != north && f.through_the_doors(x, z, x, z + (south ? .8f : -.8f) * STEP, c.doors)) z += (south ? .8f : -.8f) * STEP;
    if (const size_t at = static_cast<size_t>(f.cell(x, z)); !alone || !f.hard.people || !f.onto[at][0] || train_at(c, at) == from || yours(c, train_at(c, at)))
      if (uint8_t k = f.hop_at(at, c.doors)) x += f.hops[k].x, z += f.hops[k].z, last_x += f.hops[k].x, last_z += f.hops[k].z;
    steps += exact::hypot(vx, vz) * STEP / stride() * 2;
  }
};
