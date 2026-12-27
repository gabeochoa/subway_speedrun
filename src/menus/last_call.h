#pragma once
// Almost nothing. Black, one huge clock counting down to 7:05, and one word at a time.
namespace last_call_look {
using namespace menu;

static const Worn last_call{Look{.name = "last_call", .title = "One clock, one word", .number = 10, .stiff = 120, .damp = 20,
  .draw = [](Game &, Menu &m, Canvas &c) {
    const Ink cream{242, 238, 228, 255}, faded{132, 130, 124, 255}, red{232, 54, 42, 255};
    c.shade(0, 0, c.w, c.h, {16, 15, 18, 255}, {4, 4, 6, 255});
    // Five minutes to the train, going by a little faster than they should, the way they feel.
    const float gone = std::fmod(m.time * 3.2f + 38, 300.f), left = 300 - gone;
    const float beat = std::pow(std::max(0.f, std::sin(m.time * 6.28318f * 1.05f)), 9.f);
    const Dot clock{c.w * .665f, 548};
    const float r = 438 + beat * 5;
    // The light the clock throws, then the clock.
    for (int i = 8; i >= 1; i--) c.circle(clock, r + static_cast<float>(i) * 34, {255, 236, 200, 5});
    c.circle({clock.x + 14, clock.y + 22}, r + 18, {0, 0, 0, 180});
    c.circle(clock, r + 18, {58, 56, 60, 255});
    c.circle(clock, r, {22, 21, 24, 255});
    for (int i = 0; i < 60; i++) {
      const float a = static_cast<float>(i) / 60 * 6.28318f;
      const bool hour = i % 5 == 0;
      const float in = r - (hour ? 58 : 30);
      c.line({clock.x + std::sin(a) * in, clock.y - std::cos(a) * in}, {clock.x + std::sin(a) * (r - 16), clock.y - std::cos(a) * (r - 16)}, hour ? 9 : 4, hour ? cream : faded);
    }
    for (auto [words, a] : {std::pair{"12", 0.f}, {"3", 1.5708f}, {"6", 3.14159f}, {"9", 4.71239f}})
      c.text(words, clock.x + std::sin(a) * (r - 112), clock.y - std::cos(a) * (r - 112) - 42, 78, cream, true, 0, 1);
    // What is left, in red, between now and the train.
    const float minute = (gone / 300) * 5 / 60;  // turns of the minute hand since seven
    for (int i = 0; i < 90; i++) {
      const float t = static_cast<float>(i) / 90, a = (minute + t * (5.f / 60 - minute)) * 6.28318f;
      c.circle({clock.x + std::sin(a) * (r - 74), clock.y - std::cos(a) * (r - 74)}, 7, alpha(red, .35f + .65f * t));
    }
    auto hand = [&](float turns, float len, float thick, Ink colour, float tail = 44) {
      const Dot tip{clock.x + std::sin(turns * 6.28318f) * len, clock.y - std::cos(turns * 6.28318f) * len};
      c.line({clock.x - std::sin(turns * 6.28318f) * tail, clock.y + std::cos(turns * 6.28318f) * tail}, tip, thick, colour);
      c.circle(tip, thick * .5f, colour);
    };
    hand((7 + gone / 3600) / 12, r * .54f, 22, cream);
    hand(minute, r * .82f, 14, cream);
    hand(std::fmod(gone, 60.f) / 60, r * .90f, 6, red, 96);
    c.circle(clock, 24, cream), c.circle(clock, 12, red);
    c.text(std::format("{}:{:02}", static_cast<int>(left) / 60, static_cast<int>(left) % 60), clock.x, clock.y + r * .38f, 64, left < 60 ? red : faded, true, 3, 1);
    c.text("TO THE 7:05", clock.x, clock.y + r * .38f + 76, 27, faded, true, 8, 1);
    // The game, small, and then one word.
    c.text("SUBWAY SPEEDRUN", 104, 92, 34, faded, true, 9);
    c.text(m.page == Menu::Main ? "Main menu" : Menu::page_name(m.page), 106, 148, 30, {96, 94, 90, 255}, false, 2);
    const Choice &ch = m.here();
    const float in = ease_out(m.since_move() / .42f);
    const std::string word = m.page == Menu::SeedPage && m.at == 0 ? (m.typed.empty() ? "Type" : m.typed) : ch.kind == Choice::BestRow ? ch.seed : ch.label;
    const float size = c.fits(word, 178, 980, true, -3);
    const float y = 596 + (1 - in) * 46;
    c.text(word, 98, y, size, alpha(cream, .25f + .75f * in), true, -3);
    c.rect(106, y + size * 1.08f, 86 * in, 7, red);
    const std::string detail = m.page == Menu::SeedPage ? "Letters and numbers, up to eight" : ch.detail.empty() ? (m.page == Menu::Best ? "Enter plays that seed again" : "Esc goes back") : ch.detail;
    c.text(detail, 106, y + size * 1.08f + 34, c.fits(detail, 40, 780, false), faded, false);
    if (!ch.value.empty() && m.page != Menu::SeedPage)
      c.text(ch.kind == Choice::BestRow ? ch.value + "   " + ch.medal : ch.value, 106, y + size * 1.08f + 96, 54, red, true, 0);
    // Where you are in the list, and nothing else.
    c.text(std::format("{:02} / {:02}", m.at + 1, m.choices.size()), 104, 970, 34, faded, true, 3);
    for (size_t i = 0; i < m.choices.size(); i++) {
      const float x = 280 + static_cast<float>(i) * 34;
      c.circle({x, 988}, static_cast<int>(i) == m.at ? 9 : 5, static_cast<int>(i) == m.at ? red : Ink{90, 88, 84, 255});
      c.hit(static_cast<int>(i), x - 17, 950, 34, 80);
    }
    c.hit(m.at, 80, y - 20, 900, size + 80);
    c.vignette(120, 340);
  },
  .sound = [](Game &, Menu &m, Sounds &s, float) {
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("last_call_tick", .9f, .95f + .04f * static_cast<float>(n.at % 4));
      else if (n.kind == Noise::Pick) s.once("last_call_bell", .95f);
      else if (n.kind == Noise::Back) s.once("last_call_tick", .8f, .82f);
      else s.once("last_call_tick", .6f, 1.2f);
    if (m.open) s.loop("last_call_heart", .4f);
  }}};

}  // namespace last_call_look
