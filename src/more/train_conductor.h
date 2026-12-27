#pragma once
// The conductor stands in the middle doorway while the doors are open, watching the platform until it is time to close them.
// They ride with the train, so they are there when it comes in and gone when it leaves.
static Idea train_conductor({.name = "train_conductor",
                             .about = "The conductor watches the platform from the middle doorway",
                             .people =
                                 [](Game &g, std::vector<CrowdView::Seat> &out) {
                                   if (!g.riding()) return;
                                   for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                     const Berth &b = g.floor->trains[t];
                                     if (g.crowd.doors.showing[t] < 0 || std::fabs(g.gone[t]) > 400) continue;
                                     const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                     const Stand c = b.car_at(b.cars / 2, car, g.gone[t]);
                                     const float right = b.side * (car.half - .30f), ahead = car.doors.empty() ? car.pitch / 2 : car.doors[car.doors.size() / 2] + .55f;
                                     const Spot p = c.at.at(right, ahead), q = c.at.at(right + b.side, ahead), shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                     const float idle = std::fmod(g.crowd.time() / 20.f, 1.f) * 24;
                                     out.push_back({p.x, c.y + c.tilt * ahead + .04f, p.z, std::atan2(q.x - p.x, q.z - p.z), 0, idle, 1, 3.304795f, shift.x, shift.z});
                                   }
                                 },
                             .things = [](Game &g, const View &, const Zones &) {
                               g.station->rooms.piece("train_conductor").placed.clear();
                               if (!g.riding()) return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 if (std::fabs(s.who - 3.304795f) > .00001f) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece("train_conductor").placed.push_back(p);
                               }
                             }});
