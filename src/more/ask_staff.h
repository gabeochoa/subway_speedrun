#pragma once
// Station staff in yellow customer service vests stand by the machines, the turnstiles and on the mezzanines, outside their booths as station agents work now. Stand still next to one for two seconds and they point the way to your
// train. They are never wrong, and those two seconds are yours to lose. resources/things/STATION/ask_staff.txt keeps people off their toes.

namespace ask_staff {

static constexpr float NEAR = 2.8f, TAKES = 2, POINTS_FOR = 7;

struct Post {
  const char *zone;
  float x, d, faces, who;
  float still = 0;  // when they last began to stand around, in their own slow way
};
static Post posts[] = {
    {"hall", -15.6f, 51.6f, 334, 29.203425f},
    {"main", 54.4f, 9.9f, 303, 2.209864f},
    {"main", 88.1f, 5.4f, 96, 33.213426f},
    {"link_e", 35.4f, 45.4f, 96, 33.266308f},
    {"north", -52.9f, 157.6f, 112, 29.203562f},
    {"hall42", 50.9f, 56.1f, 45, 29.211782f},
    {"hall42", 6.6f, 66.6f, 152, 10.203562f},
    {"upper_41", -30.4f, 4.9f, 213, 2.223701f},
    {"upper_41", 6.4f, -20.1f, 123, 33.278501f},
    {"upper_bway", 30.9f, 12.4f, 6, 2.229318f},
    {"upper_7ave", -8.6f, 31.6f, 12, 29.213152f},
    {"north_ent", 45.4f, 71.4f, 348, 2.230688f},
};

static std::vector<Post *> here;            // the ones in this station
static Post *asked = nullptr;               // the one who is telling you, or did last
static float listens = 0, since = -99;      // how much of their attention you have, and when they began to talk
static float points = 0, arm = 0;           // which way, and with which arm
static float stood = 0;
static std::string says;

static Post *beside(const Game &g) {
  for (Post *p : here)
    if (const Game::Place at = g.place(p->zone, p->x, p->d); std::hypot(at.at.x - at.to.x - g.you.x, at.at.z - at.to.z - g.you.z) < NEAR) return p;
  return nullptr;
}

// Which way that is from here, and what they say about it.
static void tell(const Game &g, const Post &p) {
  const FloorPlan &f = *g.floor;
  const size_t route = g.trip.to * f.tastes;
  const Game::Place here = g.place(p.zone, p.x, p.d);
  const Spot from{here.at.x - here.to.x, here.at.z - here.to.z};
  Spot at{g.you.x, g.you.z};
  float far = 0, first = 0, bottom = 0, top = 0, flight = 0;
  bool turned = false, gates = false, moving = false;
  auto look = [&] { points = std::atan2(at.x - from.x, at.z - from.z), turned = true; };
  for (; far < 400; far += .25f) {
    const size_t c = static_cast<size_t>(f.cell(at.x, at.z));
    const uint8_t way = f.way(route, c);
    if (way == FloorPlan::STUCK || f.left(route, c) < .6f) break;
    if (f.steep[c]) {
      if (flight == 0) first = far, bottom = f.rise[c];
      flight += .25f, top = f.rise[c], moving |= f.belt[c] > 0;
    } else if (flight > 1.5f) break;
    else gates |= f.lane[c] > 0;
    const float a = static_cast<float>(way) / 254 * 2 * PI_F;
    if (!turned && (far > 8 || f.hop[c] || f.steep[c])) look();
    at.x += std::sin(a) * .25f, at.z += std::cos(a) * .25f;
    if (const uint8_t k = f.hop[static_cast<size_t>(f.cell(at.x, at.z))]) at.x += f.hops[k].x, at.z += f.hops[k].z;
  }
  if (!turned) look();
  // the arm that lets them keep looking at you
  const float you = std::atan2(g.you.x - from.x, g.you.z - from.z), left = std::fabs(std::remainder(points - 1.16f - you, 2 * PI_F)), right = std::fabs(std::remainder(points + 1.16f - you, 2 * PI_F));
  arm = left < right ? 0.f : 1.f;
  const std::string to = g.trip.boards < 0 ? f.goals[g.trip.to].label + "?" : "The (" + f.trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)].letter + ")?";
  const std::string through = gates ? " Through the gates, then" : first > 45 ? " All the way along, then" : first > 8 ? " That way, then" : " Right there,";
  if (flight > 1.5f) says = std::format("{}{} {} the {}.", to, through, top > bottom ? "up" : "down", moving ? "escalator" : "stairs");
  else says = to + (g.trip.boards < 0 ? " That way, and you are out." : " This is the platform.");
}

static CrowdView::Seat standing(const Game &g, const Post &p) {
  const Game::Place at = g.place(p.zone, p.x, p.d);
  const float told = g.trip.clock - since, up = &p == asked ? std::clamp(std::min(told, POINTS_FOR - told) / .5f, 0.f, 1.f) : 0.f, raised = up * up * (3 - 2 * up);
  const float mine = &p == asked || (&p == beside(g)) ? listens * listens * (3 - 2 * listens) : 0.f, you = std::atan2(g.you.x - (at.at.x - at.to.x), g.you.z - (at.at.z - at.to.z));
  float yaw = (180 - p.faces) * DEG2RAD, idle = 7 + std::sin(g.crowd.time() * .35f + p.still) * 1.5f;  // one stance, weight on one leg, not the crowd idle
  const float far = std::hypot(g.you.x - (at.at.x - at.to.x), g.you.z - (at.at.z - at.to.z));
  yaw += std::remainder(you - yaw, 2 * PI_F) * std::max(mine * .9f, far < 6 ? .28f * (1 - far / 6) : 0.f);  // turns a little to whoever comes near
  yaw += std::remainder(points + (arm > 0 ? 1.16f : -1.16f) - yaw, 2 * PI_F) * raised;
  const uint32_t seed = Crowd::scramble(g.options.seed.number() * 7919 + static_cast<uint32_t>(&p - posts) * 131);
  CrowdView::Seat s = g.somebody(at, 0, Crowd::share(seed, 2) < .45f ? static_cast<float>(g.view.kinds.size() - 1) + .717399f : static_cast<float>(g.view.kinds.size() - 2) + .717399f);  // uniform colours, a woman or a man by the seed
  s.yaw = yaw, s.idle = std::min(idle, 23.99f);
  if (up > 0) s.rest = CrowdView::POINTING + arm, s.idle = raised * (.94f + .06f * std::cos(told * 5));
  return s;
}

static Idea idea{{
    .name = "ask_staff",
    .about = "Station agents in yellow vests point the way when you ask",
    .start = [](Game &g) {
      asked = nullptr, listens = stood = 0, since = -99, here.clear();
      for (Post &p : posts)
        if (std::ranges::contains(g.floor->zones, p.zone)) here.push_back(&p), p.still = -static_cast<float>(here.size()) * 7.3f;
    },
    .step =
        [](Game &g) {
          if (!g.riding() || g.trip.state != Trip::WALKING) return void(stood = 0);
          Post *near = beside(g);
          const bool telling = g.trip.clock < since + POINTS_FOR;
          stood = near && !telling && std::hypot(g.you.vx, g.you.vz) < .25f ? stood + Player::STEP : 0;
          listens = std::clamp(listens + (stood > 0 || (telling && near == asked) ? 1.f : -1.f) * Player::STEP / .9f, 0.f, 1.f);
          if (stood < TAKES) return;
          asked = near, since = g.trip.clock, stood = 0, near->still = g.crowd.time() + POINTS_FOR, tell(g, *near);
        },
    .people =
        [](Game &g, std::vector<CrowdView::Seat> &out) {
          for (const Post *p : here) out.push_back(standing(g, *p));
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          g.station->rooms.piece("ask_staff").placed.clear();
          g.station->rooms.piece("ask_staff_woman").placed.clear();
          for (const Post *post : here) {
            const CrowdView::Seat s = standing(g, *post);
            const CrowdView::Hold h = g.view.hold(s, false);
            const float si = std::sin(s.yaw), co = std::cos(s.yaw);
            Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
            p.sx = s.sx, p.floor = s.y, p.sz = s.sz, g.station->rooms.piece(s.who >= static_cast<float>(g.view.kinds.size() - 1) ? "ask_staff_woman" : "ask_staff").placed.push_back(p);
          }
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (!g.riding() || g.trip.state != Trip::WALKING) return;
          const bool telling = g.trip.clock < since + POINTS_FOR;
          if (!telling && stood < .25f) return;
          const std::string words = telling ? says : "Asking the way";
          const float wide = h.label(*g.floor, words, 0, 0, 40, Hud::CHALK, false) + 64, x = (w - wide) / 2, y = high - 250;
          h.box(x, y, wide, 84, Hud::BOARD), h.box(x, y + 8, telling ? wide : wide * std::min(1.f, stood / TAKES), 4, Hud::CHALK), h.label(*g.floor, words, x + 32, y + 26, 40, Hud::CHALK);
        },
}};

}  // namespace ask_staff
