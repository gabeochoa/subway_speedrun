#pragma once
// The side sign turns its pages: where it is going, the next stop, and the way it goes.
namespace sidesign {
using cars::CarAt;
using cars::put;

// The pages, found by name once for each station rather than for every car of every frame. A sign
// is small, so its reach says so, and the renderer can skip the ones behind you. They all used
// to ask for 26 metres, which is a whole car.
struct Pieces { Rooms *rooms = nullptr; Piece *page[24] = {}; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    for (Piece *&q : p.page) q = nullptr;
    for (int i : {0, 1, 2, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21}) p.page[i] = &p.rooms->piece(std::format("side_sign_pages_{}", i)), p.page[i]->reach = 3;
  }
  return p;
}
Piece &page(Pieces &p, int i) {  // another station may have a row this one does not
  if (!p.page[i]) return *p.page[17]; if (false) p.page[i]->reach = 3;
  return *p.page[i];
}
void clear(Pieces &p) {
  for (Piece *q : p.page)
    if (q) q->placed.clear();
}

}  // namespace sidesign

static Idea side_sign_pages({.name = "side_sign_pages",
                             .about = "The side sign changes pages", .part = true,
                             .things = [](Game &g, const View &v, const Zones &seen) {
                               sidesign::Pieces &p = sidesign::pieces(g);
                               sidesign::clear(p);
                               if (g.station->name != "union_sq") return;  // these pages say 14 St; other stations keep the sign their own sheet drew
                               cars::each_car(g, v, seen, 70, 55205, [&](const sidesign::CarAt &c) {
                                 if (c.kind->name == "r68") return;
                                 const Service &service = c.berth->services[static_cast<size_t>(g.crowd.doors.showing[c.train])];
                                 const int via = service.letter == "L" ? 19 : service.letter == "R" ? 20 : 21;
                                 const int stop = g.trip.clock < c.visit->due ? 17 : 18;
                                 const int page = std::array{service.row, service.row, stop, via}[static_cast<size_t>(std::fmod(g.trip.clock + 80.f, 10.f) / 2.5f)];
                                 const auto &doors = c.kind->doors;
                                 for (size_t i = 0; i + 1 < doors.size(); i++) {
                                   if (c.kind->name == "r160" && i == 1) continue;
                                   const float middle = (doors[i] + doors[i + 1]) / 2;
                                   for (float side : {-1.f, 1.f}) sidesign::put(sidesign::page(p, page), c, side * (c.kind->half - .011f), middle, 1.43f, side > 0 ? 0.f : PI_F);
                                 }
                               });
                             }});
