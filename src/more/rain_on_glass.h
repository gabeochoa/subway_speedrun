#pragma once
// Rain on the glass, on the seeds where it is raining.
namespace rainglass {
using cars::CarAt;
// A new car may not have rooms of its own yet. Fall back to the r62's, then the r142's, by
// looking at the files, so the next car somebody adds does not log missing rooms either.
const std::string &room_for(const std::string &name) {
  static std::unordered_map<std::string, std::string> known;
  auto [it, fresh] = known.try_emplace(name, name);
  if (!fresh || std::filesystem::exists("resources/rooms/" + name + ".room")) return it->second;
  const size_t at = name.rfind("_r");
  if (at != std::string::npos) {
    const size_t end = name.find('_', at + 1);
    for (const char *kind : {"r62", "r142"}) {
      std::string other = name.substr(0, at + 1) + kind + (end == std::string::npos ? "" : name.substr(end));
      if (std::filesystem::exists("resources/rooms/" + other + ".room")) { it->second = other; break; }
    }
  }
  return it->second;
}
void put(Game &g, const std::string &name, const CarAt &c, float right, float ahead, float up = 0, float turn = 0, raylib::Vector3 dye = {1, 1, 1}) {
  Piece &piece = g.station->rooms.piece(room_for(name));
  piece.reach = std::max(piece.reach, 26.f), piece.placed.push_back(cars::placed(c, right, ahead, up, turn, dye));
}

}  // namespace rainglass

static Idea rain_on_glass({.name = "rain_on_glass",
                           .about = "Rain still on the windows", .part = true,
                           .things = [](Game &g, const View &v, const Zones &seen) {
                             for (const char *kind : {"r160", "r68", "r142"}) g.station->rooms.piece(std::format("rain_on_glass_{}", kind)).placed.clear();
                             if (Crowd::share(Crowd::scramble(g.options.seed.number() * 7919 + 5), 3) > .50f) return;
                             cars::each_car(g, v, seen, 89745, [&](const rainglass::CarAt &c) { rainglass::put(g, std::format("rain_on_glass_{}", c.kind->name), c, 0, 0); });
                           }});
