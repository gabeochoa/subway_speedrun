#pragma once
// Every car has its own number, in the range its kind really carries and in order along the train.
namespace carnumbers {
using cars::CarAt;
using cars::put;

// The plates and digits, found by name once for each station rather than for every digit of every
// car of every frame. A plate is small, so its reach says so, and the renderer can skip the ones
// behind you. They all used to ask for 26 metres, which is a whole car.
struct Pieces { Rooms *rooms = nullptr; Piece *wide, *narrow, *inside, *digit[10], *small[10]; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    p.wide = &p.rooms->piece("car_numbers_wide"), p.narrow = &p.rooms->piece("car_numbers_narrow"), p.inside = &p.rooms->piece("car_numbers_inside");
    for (int i = 0; i < 10; i++) p.digit[i] = &p.rooms->piece(std::format("car_numbers_{}", i)), p.small[i] = &p.rooms->piece(std::format("car_numbers_small_{}", i));
    for (Piece *q : {p.wide, p.narrow, p.inside}) q->reach = 2;
    for (int i = 0; i < 10; i++) p.digit[i]->reach = p.small[i]->reach = 2;
  }
  return p;
}

// Four digits on a plate whose middle is here, turned to face the way the plate does.
void numbered(Pieces &p, const CarAt &c, Piece &plate, int number, float right, float ahead, float up, float turn, float spacing, float lift, bool small = false) {
  put(plate, c, right, ahead, up, turn);
  const float out = .010f, co = std::cos(turn), si = std::sin(turn);
  int place = 1000;
  for (int i = 0; i < 4; i++, place /= 10) {
    // In the plate's own frame the digits run along its d, which the turn carries into the car.
    const float along = (static_cast<float>(i) - 1.5f) * spacing;
    put(*(small ? p.small : p.digit)[number / place % 10], c, right + co * out - si * along, ahead + si * out + co * along, up + lift, turn);
  }
}

}  // namespace carnumbers

static Idea car_numbers({.name = "car_numbers",
                         .about = "A number of its own on every car", .part = true,
                         .things = [](Game &g, const View &v, const Zones &seen) {
                           carnumbers::Pieces &p = carnumbers::pieces(g);
                           for (Piece *q : {p.wide, p.narrow, p.inside}) q->placed.clear();
                           for (int i = 0; i < 10; i++) p.digit[i]->placed.clear(), p.small[i]->placed.clear();
                           cars::each_car(g, v, seen, 30563, [&](const carnumbers::CarAt &c) {
                             const std::string &letter = c.berth->services[static_cast<size_t>(g.crowd.doors.showing[c.train])].letter;
                             const auto [lo, hi] = letter == "L" ? std::pair{8101, 8304} : letter == "R" ? std::pair{8658, 9790} : letter == "6" ? std::pair{7211, 7720} : letter == "4" || letter == "5" ? std::pair{7101, 7170} : std::pair{5001, 5190};
                             const int number = lo + static_cast<int>(Crowd::share(c.visit_dice, 73) * static_cast<float>(hi - lo)) / 5 * 5 + c.car;
                             const float length = c.kind->pitch - Berth::BETWEEN;
                             const bool wide = c.kind->name == "r160";
                             const auto [a, b] = wide ? std::pair{.20f, .78f} : c.kind->name == "r68" ? std::pair{1.24f, 1.72f} : std::pair{1.02f, 1.50f};
                             for (float side : {1.f, -1.f})
                               for (float middle : {(a + b) / 2, length - (a + b) / 2})
                                 carnumbers::numbered(p, c, wide ? *p.wide : *p.narrow, number, side * (c.kind->half + .006f), middle, 1.675f, side > 0 ? 0.f : PI_F, wide ? .125f : .105f, .018f);
                             // And over the doors at the ends, where you read it from inside, so only on a car you could be in.
                             if (c.distance > 35) return;
                             carnumbers::numbered(p, c, *p.inside, number, 0, .13f, 2.005f, PI_F / 2, .072f, .012f, true);
                             carnumbers::numbered(p, c, *p.inside, number, 0, length - .13f, 2.005f, -PI_F / 2, .072f, .012f, true);
                           });
                         }});
