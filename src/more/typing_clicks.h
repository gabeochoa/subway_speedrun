#pragma once
// Letters click while you type a seed. The station waits in silence otherwise, and silence makes
// the typing feel like it is not registering.
namespace typing_clicks {
inline int letters = -1, played = 0;
inline Idea idea{{.name = "typing_clicks", .about = "keys while you type a seed", .heard = [](Game &g, Sounds &s, Sounds::Moment &) {
  if (!g.typing) {
    if (letters > 0) s.once("typing_enter", .9f);
    letters = -1;
    return;
  }
  const int now = static_cast<int>(g.typing->size());
  if (letters >= 0 && now > letters) s.once(std::format("typing_clicks{}", played++ % 4), .9f, .96f + .08f * Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(played)));
  else if (letters >= 0 && now < letters) s.once("typing_back", .9f);
  letters = now;
}}};
}
