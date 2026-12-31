#pragma once
// You made it, so stay on. Enter shuts the doors, the tunnel goes by, and at the next station the next trip starts from this
// very train. Everything you have caught without getting off is on the board while you ride.

namespace ride_between {

static Setting by_itself{"ride_by_itself", "Ride on to the next trip without being asked", 0};

enum Part { WAITING, LEAVING, TUNNEL, LIGHTS_OUT, COMING_IN };
struct Caught { Service train; float time; Trip::Medal medal; };
struct Ride {
  Part part = WAITING;
  float since = 0, went = 0, dark = 0;  // seconds in this part, metres into the tunnel, and how dark it is in the car
  bool goes_there = true;               // this very train stops at the next station
  std::vector<std::string> stops;       // from here to there
  std::vector<Caught> caught;
  std::future<Seed> next;
  int joints = 0;
};
static Ride ride;
static constexpr float LEAVE = 8, THROUGH = 13, FULL = 15;  // seconds until the platform is gone, seconds of tunnel, metres a second

// Where the trains really stop next.
struct Line { std::string_view station, letters, bound; std::vector<std::string> stops; };
static const std::vector<Line> &lines() {
  static const std::vector<Line> all{
      {"union_sq", "NQ", "Uptown", {"34 St-Herald Sq", "Times Sq-42 St"}},
      {"union_sq", "RW", "Uptown", {"23 St", "28 St", "34 St-Herald Sq", "Times Sq-42 St"}},
      {"union_sq", "NQ", "Downtown", {"Canal St"}},
      {"union_sq", "RW", "Downtown", {"8 St-NYU", "Prince St"}},
      {"union_sq", "L", "West Side", {"6 Av", "8 Av"}},
      {"union_sq", "L", "Brooklyn", {"3 Av", "1 Av"}},
      {"union_sq", "45", "Uptown", {"Grand Central-42 St"}},
      {"union_sq", "45", "Downtown", {"Brooklyn Bridge", "Fulton St"}},
      {"union_sq", "6", "Uptown", {"23 St", "28 St"}},
      {"union_sq", "6", "Downtown", {"Astor Pl", "Bleecker St"}},
      {"times_sq", "NQ", "Downtown", {"34 St-Herald Sq", "14 St-Union Sq"}},
      {"times_sq", "RW", "Downtown", {"34 St-Herald Sq", "28 St", "23 St", "14 St-Union Sq"}},
      {"times_sq", "NRW", "Uptown", {"49 St", "57 St-7 Av"}},
      {"times_sq", "Q", "Uptown", {"57 St-7 Av"}},
      {"times_sq", "1", "Uptown", {"50 St", "59 St-Columbus Circle"}},
      {"times_sq", "1", "Downtown", {"34 St-Penn Station", "28 St"}},
      {"times_sq", "23", "Uptown", {"72 St"}},
      {"times_sq", "23", "Downtown", {"34 St-Penn Station", "14 St", "Chambers St", "Park Place", "Fulton St"}},
      {"times_sq", "7", "Queens", {"5 Av", "Grand Central-42 St"}},
      {"times_sq", "7", "Hudson Yards", {"34 St-Hudson Yards"}},
      {"times_sq", "S", "Grand Central", {"Grand Central-42 St"}},
      {"fulton_st", "A", "Uptown", {"Chambers St", "Canal St"}},
      {"fulton_st", "C", "Uptown", {"Chambers St", "Canal St", "Spring St"}},
      {"fulton_st", "AC", "Brooklyn", {"High St", "Jay St"}},
      {"fulton_st", "JZ", "Brooklyn & Queens", {"Chambers St", "Bowery"}},
      {"fulton_st", "JZ", "Downtown", {"Broad St"}},
      {"fulton_st", "45", "Uptown", {"Brooklyn Bridge", "14 St-Union Sq"}},
      {"fulton_st", "45", "Downtown", {"Wall St", "Bowling Green"}},
      {"fulton_st", "23", "Uptown", {"Park Place", "Chambers St", "14 St", "34 St-Penn Station", "Times Sq-42 St"}},
      {"fulton_st", "23", "Brooklyn", {"Wall St", "Clark St"}},
  };
  return all;
}

static const Berth &berth(const Game &g) { return g.floor->trains[static_cast<size_t>(g.trip.boards)]; }
static const Service &mine(const Game &g) { return berth(g).services[static_cast<size_t>(g.trip.want)]; }
static bool can_ride(const Game &g) { return g.riding() && !g.mode().chains && g.trip.state == Trip::MADE_IT && g.trip.boards >= 0; }

// A trip that starts on a train at that station, and on the same one if it goes there.
static Seed find(const std::string &station, const std::string &letter, const std::string &bound) {
  const FloorPlan plan = FloorPlan::read("resources/rooms/" + station + ".plan");
  Seed spare = Seed::any_for(station);
  for (int i = 0; i < 3000; i++) {
    const Seed s = Seed::any_for(station);
    Trip t;
    t.plan(plan, s.number());
    if (t.came < 0) continue;
    const Service &off = plan.trains[static_cast<size_t>(t.came)].services[static_cast<size_t>(t.rode)];
    if (letter.empty() || (off.letter == letter && off.bound == bound)) return s;
    spare = s;
  }
  return spare;
}

static float fast() { return FULL * std::clamp(std::min((ride.since + 2.5f) / 5, (THROUGH - ride.since + 1.5f) / 4), 0.f, 1.f); }
static float reached(float t) {  // how far into the tunnel that is
  const float was = std::exchange(ride.since, 0.f);
  float distance = 0;
  for (; ride.since < t; ride.since += .05f) distance += fast() * .05f;
  ride.since = was;
  return distance;
}
static void turn_to(Part p) { ride.part = p, ride.since = 0; }

static void set_off(Game &g) {
  const Service &on = mine(g);
  const std::string here = g.station->name;
  const auto line = std::ranges::find_if(lines(), [&](const Line &l) { return l.station == here && l.letters.find(on.letter) != std::string_view::npos && l.bound == on.bound; });
  auto called = [](const std::string &station) { return station == "times_sq" ? "Times Sq-42 St" : station == "fulton_st" ? "Fulton St" : "14 St-Union Sq"; };
  // A train that really stops at another station in the game takes you there: the 4 5 between
  // Union Sq and Fulton St, the 2 3 between Times Sq and Fulton St, the broadway trains as
  // before. One that stops at none of them hands you the next station the old way, with
  // Fulton St handing you back to Union Sq.
  std::string there = here == Seed::STATIONS[0] ? std::string(Seed::STATIONS[1]) : std::string(Seed::STATIONS[0]);
  if (line != lines().end())
    for (const char *station : Seed::STATIONS)
      if (station != here && std::ranges::contains(line->stops, called(station))) there = station;
  if (!g.options.room.empty()) there = here;
  const std::string stops_at = called(there);
  ride.stops = {called(here)};
  if (line != lines().end()) ride.stops.insert(ride.stops.end(), line->stops.begin(), line->stops.end());
  ride.goes_there = here != there && ride.stops.back() == stops_at;
  if (!ride.goes_there) ride.stops.push_back(stops_at);
  if (g.trip.missed) ride.caught.clear();  // in a row means in a row
  ride.caught.push_back({on, g.trip.time, g.trip.medal()});
  ride.next = std::async(std::launch::async, find, there, ride.goes_there ? on.letter : "", on.bound);
  for (Train::Visit &v : g.trip.trains[static_cast<size_t>(g.trip.boards)].visits)
    if (g.trip.clock > v.due - 1 && g.trip.clock < v.leaves) v.leaves = std::min(v.leaves, g.trip.clock + 2.1f);
  ride.went = 0, ride.joints = 0;
  turn_to(LEAVING);
}

// Something along the tunnel, this far ahead of you and this far out from the middle of the track, drawn as long as it gets while the shutter is open.
struct Tunnel {
  Game &g;
  const Berth &b = berth(g);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
  const float me = b.how_far({g.you.x, g.you.z}) + g.gone[static_cast<size_t>(g.trip.boards)], smear = fast() / 45;

  raylib::Vector3 at(float ahead, float out, float up) const {
    const Stand on = b.track(me + ahead * b.drives);
    const Spot p = on.at.at(out, 0);
    return {p.x + shift.x, on.y + up, p.z + shift.z};
  }
  void upright(float from, float to, float out, float low, float high, const Sprites::Color &c) const {
    for (float s = from; s < to - .01f; s += 6) {
      const float e = std::min(to, s + 6);
      g.sprites.quad({at(s, out, low), at(e, out, low), at(e, out, high), at(s, out, high)}, c);
    }
  }
  void flat(float from, float to, float close_by, float distance, float up, const Sprites::Color &c) const {
    for (float s = from; s < to - .01f; s += 6) {
      const float e = std::min(to, s + 6);
      g.sprites.quad({at(s, close_by, up), at(e, close_by, up), at(e, distance, up), at(s, distance, up)}, c);
    }
  }
  // One every so many metres, all the way along: draw gets how far ahead it is, and a number of its own.
  template <class Draw> void every(float metres, Draw &&draw) const {
    const int first = static_cast<int>(std::floor((ride.went - 32) / metres));
    for (int i = first; static_cast<float>(i) * metres < ride.went + 32; i++) draw(static_cast<float>(i) * metres - ride.went, Crowd::scramble(static_cast<uint32_t>(i + 5000)));
  }
};

static void go_past(Game &g) {
  const Tunnel t{g};
  const float side = t.b.side;
  // An upright thing that you go past fast is wide and thin, and thinner still at its edges.
  auto passing = [&](float ahead, float half, float out, float low, float high, const Sprites::Color &c) {
    for (float k : {0.f, .5f, 1.f}) t.upright(ahead - half - t.smear * k / 2, ahead + half + t.smear * k / 2, out, low, high, {c.r, c.g, c.b, c.a * half * 2 / (half * 2 + t.smear) * .62f + .02f, c.glow});
  };
  for (float s : {-1.f, 1.f}) {
    t.upright(-34, 34, s * 2.75f, -1.2f, 3.6f, {.010f, .010f, .009f, 1, 0});
    for (float up : {.55f, 1.2f, 1.32f, 2.5f}) t.upright(-34, 34, s * 2.7f, up, up + .035f, {.030f, .028f, .025f, 1, 0});  // cables
    t.every(3.05f, [&](float ahead, uint32_t) { passing(ahead, .12f, s * 2.66f, -1.2f, 3.6f, {.034f, .031f, .027f, 1, 0}); });
  }
  // The stations it runs through on the way.
  for (size_t i = 1; i + 1 < ride.stops.size(); i++) {
    const float middle = reached(THROUGH * static_cast<float>(i) / static_cast<float>(ride.stops.size() - 1)) - ride.went, from = std::max(middle - 19, -34.f), to = std::min(middle + 19, 34.f);
    if (from >= to) continue;
    const Sprites::Color band = i % 2 ? Sprites::Color{.05f, .15f, .12f, 1, 0} : Sprites::Color{.20f, .07f, .035f, 1, 0};
    const float wall = side * 5.4f;
    auto here = [&](float ahead) { return ahead > from && ahead < to; };
    t.flat(from, to, side * 1.6f, wall, 3.1f, {.10f, .10f, .09f, 1, 0});
    t.upright(from, to, wall, 0, 3.1f, {.44f, .43f, .40f, 1, 0}), t.upright(from, to, wall, 0, .32f, {.10f, .09f, .08f, 1, 0});
    t.upright(from, to, wall, 2.2f, 2.52f, band), t.upright(from, to, wall, 2.52f, 2.55f, {.5f, .42f, .20f, 1, 0}), t.upright(from, to, wall, 2.17f, 2.2f, {.5f, .42f, .20f, 1, 0});
    t.every(1.2f, [&](float ahead, uint32_t) { if (here(ahead)) passing(ahead, .02f, wall, .32f, 2.17f, {.18f, .17f, .16f, 1, 0}); });
    t.every(7.4f, [&](float ahead, uint32_t dice) {
      if (!here(ahead)) return;
      const float c = Crowd::share(dice, 1), d = Crowd::share(dice, 2);
      passing(ahead, .62f, wall, .75f, 2.0f, {.06f, .06f, .06f, 1, 0}), passing(ahead, .55f, wall, .82f, 1.93f, {.15f + .8f * c, .12f + .5f * d, .15f + .7f * (1 - c), 1, 0});
    });
    t.flat(from, to, side * 1.6f, wall, 0, {.20f, .195f, .18f, 1, 0}), t.flat(from, to, side * 1.6f, side * 1.95f, .01f, {.62f, .36f, .04f, 1, 0});
    t.every(1.9f, [&](float ahead, uint32_t dice) {
      if (!here(ahead) || Crowd::share(dice, 1) > .6f) return;
      const float out = side * (2.8f + 2.1f * Crowd::share(dice, 2)), tall = 1.38f + .2f * Crowd::share(dice, 3), c = .015f + .16f * Crowd::share(dice, 4);
      passing(ahead, .22f, out, .78f, tall, {c, c * (.45f + .7f * Crowd::share(dice, 5)), c * (.4f + .9f * Crowd::share(dice, 6)), 1, 0}), passing(ahead, .17f, out, 0, .8f, {.02f, .022f, .035f, 1, 0});
      passing(ahead, .09f, out, tall, tall + .24f, {.16f, .10f, .07f, 1, 0});
    });
    t.every(4.6f, [&](float ahead, uint32_t) { if (here(ahead)) passing(ahead, .16f, side * 2.45f, 0, 3.1f, {.04f, .11f, .07f, 1, 0}); });
    t.upright(from, to, side * 3.3f, 2.84f, 2.92f, {8.5f, 8.4f, 7.8f, 1, 0});
  }
  // Lamps last, because they are the brightest. A blue one now and then is where the emergency phone hangs.
  for (float s : {-1.f, 1.f})
    t.every(s == side ? 9.2f : 11.6f, [&](float ahead, uint32_t dice) {
      const bool blue = Crowd::share(dice, 1) < .16f;
      const Sprites::Color lamp = blue ? Sprites::Color{.5f, 1.4f, 7.5f, 1, 0} : Sprites::Color{8.6f, 7.2f, 4.8f, 1, 0};
      const float half = .09f + t.smear / 2, up = blue ? 1.5f : 2.05f;
      t.upright(ahead - half, ahead + half, s * 2.6f, up, up + .11f, lamp);
      g.sprites.add(t.at(ahead, s * 2.55f, up + .05f), .9f, {lamp.r * .035f, lamp.g * .035f, lamp.b * .035f, 1, 1}, Sprites::SOFT);
    });
}

static raylib::Color disc(Trip::Medal m) {
  static constexpr raylib::Color ALL[] = {{84, 84, 82, 255}, {196, 116, 60, 255}, {186, 196, 204, 255}, {246, 190, 40, 255}, {28, 160, 98, 255}};
  return ALL[m];
}

// The strip over the doors, as wide as the picture allows, with you on it.
static void strip(const Hud &h, float w, float high) {
  const Service &on = ride.caught.back().train;
  const float wide = std::min(w - 72, 1300.f), x = (w - wide) / 2, y = high - 206, left = x + 120, right = x + wide - 120, line = y + 102;
  const raylib::Color paint = Hud::paint(on.color);
  h.box(x, y, wide, 170, Hud::BOARD), h.box(x, y + 8, wide, 3, Hud::CHALK);
  h.bullet(on, x + 44, y + 46, 22), h.write(h.bold, "to " + on.toward, x + 78, y + 28, 34, Hud::CHALK);
  const std::string skip = controls::prompt("start") + "  skip the ride";
  h.write(h.plain, skip, x + wide - 28 - h.wide(h.plain, skip, 28), y + 32, 28, Hud::FAR);
  const size_t last = ride.stops.size() - 1;
  const float share = ride.part == LEAVING ? 0.f : ride.part == TUNNEL ? std::clamp(ride.since / THROUGH, 0.f, 1.f) : 1.f, you = left + (right - left) * share;
  for (size_t i = 0; i < last; i++) {
    const float a = left + (right - left) * static_cast<float>(i) / static_cast<float>(last), b = left + (right - left) * static_cast<float>(i + 1) / static_cast<float>(last);
    if (i + 1 < last || ride.goes_there) h.box(a, line - 4, b - a, 8, paint);
    else {
      for (float s = a + 14; s < b - 20; s += 22) h.box(s, line - 4, 11, 8, Hud::FAR);
      const char *later = "a few trains later";
      h.write(h.plain, later, (a + b - h.wide(h.plain, later, 24)) / 2, line - 36, 24, Hud::FAR);
    }
  }
  for (size_t i = 0; i <= last; i++) {
    const float at = left + (right - left) * static_cast<float>(i) / static_cast<float>(last);
    const bool next = at >= you - 1 && (i == 0 || left + (right - left) * static_cast<float>(i - 1) / static_cast<float>(last) < you);
    raylib::DrawCircleV({at * h.u, line * h.u}, 13 * h.u, Hud::BOARD), raylib::DrawCircleV({at * h.u, line * h.u}, 10 * h.u, at < you ? Hud::FAR : Hud::CHALK);
    const raylib::Font &f = next ? h.bold : h.plain;
    h.write(f, ride.stops[i], std::clamp(at - h.wide(f, ride.stops[i], 27) / 2, x + 16, x + wide - 16 - h.wide(f, ride.stops[i], 27)), line + 20, 27, at < you ? Hud::FAR : Hud::CHALK);
  }
  raylib::DrawCircleV({you * h.u, line * h.u}, 17 * h.u, paint), raylib::DrawCircleV({you * h.u, line * h.u}, 9 * h.u, Hud::CHALK);
}

static void caught(const Hud &h) {
  const size_t rows = std::min<size_t>(ride.caught.size(), 8), first = ride.caught.size() - rows;
  float total = 0;
  for (const Caught &c : ride.caught) total += c.time;
  h.box(36, 36, 460, 104 + 46 * static_cast<float>(rows), Hud::BOARD), h.box(36, 44, 460, 3, Hud::CHALK);
  h.write(h.bold, ride.caught.size() == 1 ? "1 train caught" : std::format("{} trains in a row", ride.caught.size()), 58, 60, 38, Hud::CHALK);
  for (size_t i = 0; i < rows; i++) {
    const Caught &c = ride.caught[first + i];
    const float y = 116 + 46 * static_cast<float>(i);
    std::string to = c.train.toward;
    while (h.wide(h.plain, to, 28) > 226) to.pop_back();
    h.bullet(c.train, 76, y + 15, 17), h.write(h.plain, to, 104, y, 28, Hud::SOFT);
    const std::string t = Hud::timer(c.time);
    h.write(h.bold, t, 446 - h.wide(h.bold, t, 28), y, 28, Hud::CHALK), raylib::DrawCircleV({466 * h.u, (y + 15) * h.u}, 10 * h.u, disc(c.medal));
  }
  const float y = 118 + 46 * static_cast<float>(rows);
  const std::string t = Hud::timer(total);
  if (rows > 1) h.write(h.plain, "together", 58, y - 22 + 24, 26, Hud::FAR), h.write(h.bold, t, 446 - h.wide(h.bold, t, 26), y + 2, 26, Hud::SOFT);
}

static Idea idea{{
    .name = "ride_between",
    .about = "Ride on to the next trip after you made it", .part = true,
    .start =
        [](Game &g) {
          g.hud.instead = nullptr;
          // Somebody pressed another key, so that was it with the ride.
          if (ride.part != LIGHTS_OUT) ride.caught.clear(), ride.dark = 0, turn_to(WAITING);
          else turn_to(COMING_IN);
        },
    .step =
        [](Game &g) {
          if (ride.part == WAITING || ride.part == COMING_IN) return;
          // You step back from the door, to where every trip starts.
          const Berth &b = berth(g);
          const Spot door = *std::ranges::min_element(b.doors, {}, [&](Spot d) { return std::hypot(d.x - g.you.x, d.z - g.you.z); }), out = b.out(door);
          const float k = Player::STEP * 2.6f;
          g.you.x += (door.x - out.x * 1.05f - g.you.x) * k, g.you.z += (door.z - out.z * 1.05f - g.you.z) * k;
          // In the tunnel the train stands still, well away from the platform, and everything else goes past.
          if (ride.part != TUNNEL && ride.part != LIGHTS_OUT) return;
          const float me = b.how_far({g.you.x, g.you.z}), middle = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch / 2, now = g.trip.clock;
          const Train::Visit gone{now - 1000, now - 13.9f, g.trip.want}, coming{now + 13.9f, now + 1000, g.trip.want};
          g.trip.trains[static_cast<size_t>(g.trip.boards)].visits.assign(1, (me - middle) * b.drives > 0 ? gone : coming);
        },
    .keys =
        [](Game &g) {
          if (!controls::pressed("start")) return;
          if (ride.part == TUNNEL) ride.since = std::max(ride.since, THROUGH - 1.2f), ride.went = std::max(ride.went, reached(ride.since));
          else if ((ride.part == WAITING || ride.part == COMING_IN) && can_ride(g)) set_off(g);
        },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          if (ride.part != TUNNEL && ride.part != LIGHTS_OUT) return;
          seen = Zones{}.set(static_cast<size_t>(berth(g).zone));
          const float t = g.you.time, k = fast() / FULL * menu::steps_in_camera_setting;  // the rumble goes with the steps: none means none
          v.cam.position.y += k * (.007f * std::sin(t * 11.3f) + .010f * std::sin(t * 4.1f)), v.cam.target.y += k * .016f * std::sin(t * 3.3f + 1);
          v.cam.up = {.012f * k * std::sin(t * 2.1f), 1, .012f * k * std::sin(t * 1.7f + 2)};
          v.aim();
        },
    .things = [](Game &g, const View &, const Zones &) { if (ride.part == TUNNEL) go_past(g); },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (ride.dark > 0) h.box(0, 0, w, high, {0, 0, 0, static_cast<unsigned char>(255 * ride.dark)});
          if (!can_ride(g)) {
            if (ride.caught.empty()) return;
            if (const auto at = h.board(60)) h.write(h.plain, ride.caught.size() == 1 ? "1 train in a row so far" : std::format("{} trains in a row so far", ride.caught.size()), at->x + 22, at->y + 20, 28, Hud::SOFT);
            return;
          }
          const std::string words = controls::prompt("start") + "  stay on for the next trip";
          const float wide = h.wide(h.bold, words, 32), x = w < 1460 ? w / 2 : std::min(w / 2, w - 545 - Card::W / 2), y = high - (g.watching ? 164 : 92);  // a replay has its own bar down there
          h.box(x - wide / 2 - 24, y, wide + 48, 58, Hud::BOARD), h.box(x - wide / 2 - 24, y, 5, 58, Hud::CHALK), h.write(h.bold, words, x - wide / 2, y + 13, 32, Hud::CHALK);
        },
    .heard =
        [](Game &, Sounds &, Sounds::Moment &m) {
          if (ride.part != TUNNEL && ride.part != LIGHTS_OUT) return;
          m.inside_train = 1, m.train = std::max(m.train, .5f * fast() / FULL), m.crowds *= .55f;
        },
    .sound =
        [](Game &g, Sounds &s, float dt) {
          ride.since += dt;
          if (ride.part == WAITING || ride.part == COMING_IN) {
            ride.dark = std::max(0.f, ride.dark - dt * 2.2f);
            if (by_itself > 0 && can_ride(g) && g.trip.lasted() > g.trip.time + 3.5f) set_off(g);
          }
          if (ride.part == LEAVING) {
            if (ride.since <= dt * 1.5f) s.once("chime", .5f);
            if (!g.hud.instead) g.hud.instead = [&h = g.hud](float w, float high) {
              strip(h, w, high), caught(h);
              if (ride.dark > 0) h.box(0, 0, w, high, {0, 0, 0, static_cast<unsigned char>(255 * ride.dark)});
            };
            // The lights go out for a moment where the third rail has a gap, and then you are in the tunnel.
            ride.dark = ride.since > LEAVE - .16f ? 1.f : ride.since > LEAVE - .5f && ride.since < LEAVE - .42f ? .7f : 0.f;
            if (ride.since > LEAVE) g.fresh = true, turn_to(TUNNEL);
          } else if (ride.part == TUNNEL) {
            ride.went += fast() * dt, ride.dark = std::max(0.f, ride.dark - dt * 5);
            s.loop("night_train_rolling", .16f + .30f * fast() / FULL, .5f, .82f + .22f * fast() / FULL);
            if (const int n = static_cast<int>(ride.went / 11.9f); n != ride.joints) ride.joints = n, s.once("night_train_joint", .38f, .92f + .05f * static_cast<float>(n % 4));
            // The first time you go somewhere, finding all the ways there takes a while. The tunnel is as long as that.
            if (!g.window) ride.next.wait();
            if (ride.since > THROUGH - 2 && ride.next.wait_for(std::chrono::seconds(0)) != std::future_status::ready) ride.since = THROUGH - 2;
            if (ride.since > THROUGH - .4f) ride.dark = std::min(1.f, ride.dark + dt * 12);
            if (ride.since > THROUGH) s.once("brake", .3f), turn_to(LIGHTS_OUT);
          } else if (ride.part == LIGHTS_OUT && ride.since > dt * 1.5f && ride.next.valid()) {
            // Getting the other station takes a second, and nobody sees it in the dark.
            ride.dark = 1, g.options.seed = ride.next.get(), g.people(g.options.people);
          }
        },
}};

}  // namespace ride_between
