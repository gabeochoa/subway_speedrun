#pragma once
// Somebody is driving: a real person at a real console, behind glass that is really glass.
namespace cab {
struct Lead { Stand now, stopped; Spot shift; float x, d; bool forward; uint32_t dice; int zone; float half; };
inline std::vector<Lead> leads(Game &g) {
  std::vector<Lead> out;
  if (!g.riding()) return out;
  for (size_t t = 0; t < g.floor->trains.size(); t++) {
    const Berth &b = g.floor->trains[t];
    const Train::Visit *v = g.trip.trains[t].visit(g.trip.clock);
    if (!v || std::fabs(g.gone[t]) > 400 || g.crowd.doors.showing[t] < 0) continue;
    const Service &service = b.services[static_cast<size_t>(g.crowd.doors.showing[t])];
    const Car &car = g.floor->cars[static_cast<size_t>(service.car >= 0 ? service.car : b.car)];
    const bool forward = b.drives > 0;
    const int k = forward ? b.cars - 1 : 0;
    const float ln = car.pitch - Berth::BETWEEN;
    out.push_back({b.car_at(k, car, g.gone[t]), b.car_at(k, car), g.floor->shift[static_cast<size_t>(b.zone)], (forward ? 1.f : -1.f) * .72f, forward ? ln - .68f : .68f, forward, Crowd::scramble(g.options.seed.number() * 104729 + static_cast<uint32_t>(t * 64 + static_cast<size_t>(v - g.trip.trains[t].visits.data())) + 4242), b.zone, car.half});
  }
  return out;
}
}  // namespace cab

static Idea operator_cab({.name = "operator_cab",
                          .about = "The operator in the cab", .part = true,
                          .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                            const auto leads = cab::leads(g);
                            for (const cab::Lead &c : leads) {
                              const Spot front = c.now.at.at(0, c.forward ? c.d + .68f : 0.f);
                              std::erase_if(out, [&](const CrowdView::Seat &o) { return std::hypot(o.x + o.sx - front.x - c.shift.x, o.z + o.sz - front.z - c.shift.z) < 1.5f; });  // nobody rides in the cab
                            }
                            for (const cab::Lead &c : leads) {
                              const Spot a = c.stopped.at.at(c.x, c.d), b = c.now.at.at(c.x, c.d), ahead = c.now.at.at(c.x, c.d + (c.forward ? 1.f : -1.f));
                              const float luck = Crowd::share(c.dice, 1);
                              out.push_back({a.x, c.now.y + .16f, a.z, std::atan2(ahead.x - b.x, ahead.z - b.z), 0, std::fmod(g.crowd.time() * .5f + luck * 8, 8.f), CrowdView::SITTING, static_cast<float>(Crowd::scramble(c.dice) % g.view.kinds.size()) + luck * .99f, b.x - a.x + c.shift.x, b.z - a.z + c.shift.z});
                            }
                          },
                          .things = [](Game &g, const View &, const Zones &seen) {
                            for (const char *n : {"operator_cab", "operator_cab_narrow"}) g.station->rooms.piece(n).placed.clear(), g.station->rooms.piece(n).reach = 26;
                            for (const cab::Lead &c : cab::leads(g)) {
                              (void)seen;
                              const float ahead = c.forward ? c.d + .68f : 0.f;
                              const Spot p = c.now.at.at(0, ahead), stopped = c.stopped.at.at(0, ahead);
                              Placed q{p.x + c.shift.x, c.now.y + c.now.tilt * ahead, p.z + c.shift.z, c.now.at.turn + (c.forward ? PI_F : 0.f)};
                              q.sx = p.x + c.shift.x - stopped.x, q.sz = p.z + c.shift.z - stopped.z, q.floor = q.y, q.own = static_cast<float>(c.zone + 1);
                              g.station->rooms.piece(c.half > 1.4f ? "operator_cab" : "operator_cab_narrow").placed.push_back(q);
                            }
                          }});
