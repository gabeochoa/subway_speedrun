#pragma once
// People who have found a seat, in the trains and on the benches. They stay in it, so all there is to work out is who they are.
#include "crowd_view.h"
#include "run.h"

inline void take_seats(const Run &r, unsigned seed, const CrowdView &view, raylib::Vector3 eye, const Zones &seen, std::vector<CrowdView::Seat> &out) {
  const std::vector<PersonKind> &kinds = view.kinds;
  static constexpr float IN_A_TRAIN = .85f, ON_A_BENCH = .55f;  // how many of the seats are taken
  static constexpr float ON_THE_PHONE = .45f;
  static constexpr float IN_SIGHT = 70;
  const FloorPlan &f = *r.floor;
  out.clear();
  // at is the car when the train is in, and now is where it is.
  auto sit = [&](uint32_t dice, const Frame &at, const Frame &now, const Chair &c, float y, Spot shift) {
    const Spot a = at.at(c.x, c.z), b = now.at(c.x, c.z), ahead = now.at(c.x + c.to_x, c.z + c.to_z);
    const float luck = Crowd::share(dice, 1), idle = r.crowd.time() * .5f + luck * 8;
    const bool phone = Crowd::share(dice, 2) < ON_THE_PHONE;
    size_t who = 0;
    for (uint32_t k = 0; k < 40; k++)
      if (who = Crowd::scramble(dice + k) % kinds.size(); !phone || kinds[who].clothes & HAS_PHONE) break;
    out.push_back({a.x, y, a.z, std::atan2(ahead.x - b.x, ahead.z - b.z), 0, phone ? CrowdView::eyes_down(idle / 40) : std::fmod(idle, 8.f), phone ? CrowdView::SITTING_WITH_PHONE : CrowdView::SITTING, static_cast<float>(view.body(who, dice)) + luck * .99f, b.x - a.x + shift.x, b.z - a.z + shift.z});  // the seat drew a kind, as it always did, and then a body for it
  };
  for (size_t i = 0; i < f.stools.size(); i++) {
    const auto &[zone, at] = f.stools[i];
    const uint32_t dice = Crowd::scramble(seed * 7919 + static_cast<uint32_t>(i));
    if (!seen[zone] || Crowd::share(dice, 0) > ON_A_BENCH) continue;
    const Frame here{at.x, at.z, std::atan2(-at.to_x, -at.to_z)};
    sit(dice, here, here, {0, 0, 0, 1}, f.rise[static_cast<size_t>(f.cell(at.x, at.z))] + .04f, f.shift[zone]);
  }
  for (size_t t = 0; t < f.trains.size(); t++) {
    const Berth &b = f.trains[t];
    const Train::Visit *v = r.trip.trains[t].visit(r.trip.clock);
    if (!v || !seen[static_cast<size_t>(b.zone)]) continue;
    const Car &car = f.cars[static_cast<size_t>(b.car)];
    const Spot shift = f.shift[static_cast<size_t>(b.zone)];
    const uint32_t visit = Crowd::scramble(seed * 104729 + static_cast<uint32_t>(t * 64 + static_cast<size_t>(v - r.trip.trains[t].visits.data())));
    for (int k = 0; k < b.cars; k++) {
      const Stand at = b.car_at(k, car), now = b.car_at(k, car, r.gone[t]);
      const Spot middle = now.at.at(0, car.pitch / 2);
      if (std::hypot(middle.x + shift.x - eye.x, middle.z + shift.z - eye.z) > IN_SIGHT) continue;
      for (size_t c = 0; c < car.chairs.size(); c++)
        if (const uint32_t dice = Crowd::scramble(visit + static_cast<uint32_t>(k) * 512 + static_cast<uint32_t>(c)); Crowd::share(dice, 0) < IN_A_TRAIN) sit(dice, at.at, now.at, car.chairs[c], now.y + now.tilt * car.chairs[c].z - .02f, shift);
    }
  }
}
