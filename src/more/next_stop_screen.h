#pragma once
// The hanging sign says where the train is going, then where it is, then to stand clear.
namespace nextstop {
using cars::CarAt;
using cars::put;

// The pages, found by name once for each station rather than for every car of every frame. A sign
// is small, so its reach says so, and the renderer can skip the ones behind you. They all used
// to ask for 26 metres, which is a whole car.
struct Pieces { Rooms *rooms = nullptr; Piece *page[36] = {}; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    for (Piece *&q : p.page) q = nullptr;
    for (int i : {0, 1, 2, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32}) p.page[i] = &p.rooms->piece(std::format("next_stop_screen_{}", i)), p.page[i]->reach = 2;
  }
  return p;
}
Piece &page(Pieces &p, int i) {  // another station may have a row this one does not
  if (i < 0 || i >= static_cast<int>(std::size(p.page)) || !p.page[i]) return *p.page[18];
  return *p.page[i];
}
void clear(Pieces &p) {
  for (Piece *q : p.page)
    if (q) q->placed.clear();
}

}  // namespace nextstop

static Idea next_stop_screen({.name = "next_stop_screen",
                              .about = "The hanging sign changes as the train comes in", .part = true,
                              .things = [](Game &g, const View &v, const Zones &seen) {
                                nextstop::Pieces &p = nextstop::pieces(g);
                                nextstop::clear(p);
                                cars::each_car(g, v, seen, 45, 6463, [&](const nextstop::CarAt &c) {
                                  const Service &service = c.berth->services[static_cast<size_t>(g.crowd.doors.showing[c.train])];
                                  const std::string &kind = g.floor->cars[static_cast<size_t>(service.car >= 0 ? service.car : c.berth->car)].name;
                                  if (kind == "r68" || kind == "r46" || kind.starts_with("r62")) return;  // the old cars have a roll sign and a conductor, even on a track they share
                                  const bool times = g.station->name == "times_sq";
                                  if (!times && g.station->name != "union_sq") return;  // a station with no pages of its own keeps its painted sign
                                  // Where this train is going, what this stop is, and what you can change to, true at this station for this line.
                                  const int going = !times ? service.row : service.letter == "2" ? (service.bound == "Downtown" ? 24 : 25) : service.letter == "7" ? (service.ring == "diamond" ? 28 : service.bound == "Queens" ? 26 : 27) : service.bound == "Downtown" ? 2 : 6;
                                  const int here = times ? 29 : 18;
                                  const int transfer = times ? (service.letter == "7" ? 30 : service.letter == "2" ? 31 : 32) : service.letter == "L" ? 21 : service.letter == "R" ? 22 : 23;
                                  const float t = g.trip.clock;
                                  int page = going;
                                  if (t < c.visit->due) page = std::array{going, 17, here}[static_cast<size_t>(std::fmod(t - c.visit->due + 66.f, 6.6f) / 2.2f)];
                                  else if (t < c.visit->leaves - 4.2f) page = std::array{19, here, transfer}[static_cast<size_t>(std::fmod(t - c.visit->due, 6.6f) / 2.2f)];
                                  else if (t < c.visit->leaves + 1.5f) page = 20;
                                  for (float at : {c.kind->doors.front() + 1.25f, c.kind->doors.back() - 1.25f}) nextstop::put(nextstop::page(p, page), c, 0, at, 2.018f);
                                });
                              }});
