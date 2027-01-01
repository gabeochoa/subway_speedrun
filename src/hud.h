#pragma once
// What is written on the screen: the sign that tells you where to be, the clock and your splits, and the ticket at the end.
#include "card.h"
#include "controls.h"
#include "name.h"
#include <map>
#include <optional>

struct Hud {
  raylib::Font bold, plain;
  float u = 1;  // one dot at 1080 high
  bool quiet = false;  // while you run, the clock keeps only your last split
  float screen_w = 1920, screen_h = 1080;
  static constexpr raylib::Color CHALK{255, 255, 255, 255}, SOFT{206, 206, 202, 255}, FAR{158, 158, 154, 255}, BOARD{13, 13, 14, 236}, INK{34, 32, 30, 255}, FADED{120, 112, 100, 255}, PAPER{243, 236, 218, 250}, ALERT{226, 62, 48, 255};

  static std::string timer(float t) {
    const int n = std::min(static_cast<int>(t * 100), 599999);  // a chain of trips runs well past ten minutes
    return std::format("{}:{:02}.{:02}", n / 6000, n / 100 % 60, n % 100);
  }
  static std::string left(float t) { return std::format("{}:{:02}", static_cast<int>(std::ceil(t)) / 60, static_cast<int>(std::ceil(t)) % 60); }

  // What the mode you are playing needs the clock and the card to say. Empty is an ordinary trip.
  struct Wording {
    float clock = -1;              // the one clock, when it is not this trip's own
    std::string note;              // beside it: the one number or word the mode needs
    std::string big, kind, then, race;  // the card at the end, when the trip alone does not tell it
    bool good = true, card = true;
    struct Stop { Service train; float split = 0, total = 0; bool missed = false; };
    std::vector<Stop> stops;  // at the end: each stop on its own, and the clock when you made it
    std::vector<std::pair<std::string, raylib::Color>> circles;  // the modifiers lit for this run
  } wording;


  // A modifier, the way a line is: a white icon in a full colour circle, no letters. Drawn from
  // lines and circles at whatever size it is asked for, so it is sharp at 44 dots and at 24.
  static void modifier_icon(const std::string &id, float x, float y, float r, raylib::Color color, bool lit = true) {
    const raylib::Color back = lit ? color : raylib::Color{58, 58, 62, 255}, ink = CHALK;  // unlit is still usable, so the icon stays white
    raylib::DrawCircleV({x, y}, r, back);
    auto line = [&](float ax, float ay, float bx, float by, float thick = .13f) { raylib::DrawLineEx({x + ax * r, y + ay * r}, {x + bx * r, y + by * r}, std::max(1.2f, thick * r), ink); };
    auto dot = [&](float ax, float ay, float rr, raylib::Color c) { raylib::DrawCircleV({x + ax * r, y + ay * r}, rr * r, c); };
    if (id == "trip_after_trip") {
      line(-.78f, 0, .78f, 0, .25f);
      dot(-.58f, 0, .29f, ink), dot(0, 0, .29f, ink), dot(.58f, 0, .29f, ink);  // a line and three solid stops, plain at 24 dots. A 5 was a train
    } else if (id == "walk_only") {
      dot(.12f, -.62f, .17f, ink);
      line(.05f, -.42f, -.08f, .02f, .20f);                    // back
      line(-.08f, .02f, .30f, .34f, .19f), line(.30f, .34f, .28f, .72f, .19f);   // front leg
      line(-.08f, .02f, -.38f, .30f, .19f), line(-.38f, .30f, -.58f, .66f, .19f); // leg behind
      line(.02f, -.34f, .38f, -.08f, .16f), line(.02f, -.34f, -.34f, -.02f, .16f); // arms
    } else if (id == "with_a_suitcase") {
      raylib::DrawRectangleRounded({x - .38f * r, y - .08f * r, .76f * r, .72f * r}, .18f, 8, ink);
      line(-.12f, -.08f, -.12f, -.48f, .11f), line(.18f, -.08f, .34f, -.58f, .11f), line(-.12f, -.48f, .34f, -.58f, .13f);
      dot(-.22f, .76f, .11f, ink), dot(.24f, .76f, .11f, ink);
    } else if (id == "no_signs") {
      raylib::DrawRectangleRounded({x - .62f * r, y - .42f * r, 1.24f * r, .62f * r}, .12f, 8, ink);
      line(0, .20f, 0, .74f, .13f), line(-.68f, .68f, .68f, -.68f, .18f);
    } else if (id == "rush_hour") {
      for (float x : {-.55f, 0.f, .55f}) { dot(x, -.35f, .17f, ink); line(x, -.12f, x, .35f, .18f); line(x, .35f, x - .2f, .72f, .15f); line(x, .35f, x + .2f, .72f, .15f); }
    } else if (id == "three_in_the_morning") {
      dot(0, 0, .62f, ink), dot(.28f, -.12f, .55f, back);
    } else if (id == "train_unloading") {
      raylib::DrawRectangleRounded({x - .68f * r, y - .7f * r, 1.36f * r, 1.25f * r}, .14f, 8, ink);
      raylib::DrawRectangleV({x - .5f * r, y - .52f * r}, {1.0f * r, .38f * r}, back);  // the window
      raylib::DrawLineEx({x, y - .14f * r}, {x, y + .55f * r}, std::max(1.5f, .12f * r), back);  // the doors
      dot(-.46f, .32f, .13f, back), dot(.46f, .32f, .13f, back);  // headlights
    } else if (id == "sudden_stop") {
      dot(-.25f, -.55f, .18f, ink); line(-.25f, -.32f, -.25f, .25f, .2f); line(-.25f, .25f, -.5f, .72f, .16f); line(-.25f, .25f, -.02f, .72f, .16f);
      line(.45f, -.65f, .45f, .25f, .18f), dot(.45f, .55f, .11f, ink);
    } else if (id == "wall_of_three") {
      for (float x : {-.52f, 0.f, .52f}) { dot(x, -.3f, .2f, ink); line(x - .2f, .65f, x - .2f, .05f, .16f); line(x + .2f, .65f, x + .2f, .05f, .16f); line(x - .2f, .05f, x + .2f, .05f, .16f); }
    } else if (id == "rain_at_night") {
      for (float x : {-.5f, 0.f, .5f}) for (float y : {-.55f, 0.f, .55f}) line(x, y, x - .12f, y + .3f, .14f);
    } else if (id == "snow_storm") {
      for (int k = 0; k < 3; k++) { const float a = k * 1.047f, cx = std::cos(a) * .68f, cy = std::sin(a) * .68f; line(-cx, -cy, cx, cy, .14f); }
    } else if (id == "noon") {
      dot(0, 0, .34f, ink); for (int k = 0; k < 8; k++) { const float a = k * .785f; line(std::cos(a) * .48f, std::sin(a) * .48f, std::cos(a) * .75f, std::sin(a) * .75f, .14f); }
    } else if (id == "any_train_there") {
      dot(-.34f, 0, .40f, ink), dot(.34f, 0, .40f, ink);  // two bullets, either one will do
      dot(-.34f, 0, .16f, back), dot(.34f, 0, .16f, back);
    } else if (id == "lamps_out") {
      raylib::DrawTriangle({x + .05f * r, y - .12f * r}, {x + .78f * r, y - .58f * r}, {x + .78f * r, y + .42f * r}, ink);
      raylib::DrawRectangleV({x - .62f * r, y - .18f * r}, {.62f * r, .30f * r}, ink);
    }
  }

  // Stretches of a line, each in the face it is drawn in. Empty when the face asked for has
  // every letter, which is nearly always: the two faces carry the same letters, but the plain
  // one is not read with U+1E1C in it (see read), so a name with that letter borrows it from
  // the bold face rather than lose it. A letter neither face has stays where it was, and
  // raylib draws the same question mark it always has.
  std::vector<std::pair<const raylib::Font *, std::string>> runs(const raylib::Font &f, const std::string &s) const {
    if (std::ranges::all_of(s, [](unsigned char c) { return c < 0x80; }) || s.contains('\n')) return {};
    const raylib::Font &other = f.texture.id == bold.texture.id ? plain : bold;
    auto has = [](const raylib::Font &face, uint32_t c) {
      for (int i = 0; i < face.glyphCount; i++)
        if (face.glyphs[i].value == static_cast<int>(c)) return true;
      return false;
    };
    std::vector<std::pair<const raylib::Font *, std::string>> out;
    for (uint32_t c : letters_of(s)) {
      const raylib::Font *face = has(f, c) || !has(other, c) ? &f : &other;
      if (out.empty() || out.back().first != face) out.push_back({face, {}});
      put_letter(out.back().second, c);
    }
    return out.size() == 1 && out[0].first == &f ? std::vector<std::pair<const raylib::Font *, std::string>>{} : out;
  }
  mutable std::map<std::tuple<unsigned, float, float, std::string>, float> widths;
  float wide(const raylib::Font &f, const std::string &s, float size) const {
    // The same words at the same size, picture after picture. Measuring them walks every letter each time.
    auto [it, fresh] = widths.try_emplace(std::tuple{f.texture.id, size, u, s}, 0.f);
    if (fresh) {
      const auto parts = runs(f, s);
      if (parts.empty()) it->second = raylib::MeasureTextEx(f, s.c_str(), size * u, 0).x / u;
      else
        for (const auto &[face, words] : parts) it->second += raylib::MeasureTextEx(*face, words.c_str(), size * u, 0).x / u;
    }
    return it->second;
  }
  void write(const raylib::Font &f, const std::string &was, float x, float y, float size, raylib::Color c) const {
    const std::string &s = was;
    const auto parts = runs(f, s);
    if (parts.empty()) raylib::DrawTextEx(f, s.c_str(), {x * u, y * u}, size * u, 0, c);
    else
      for (const auto &[face, words] : parts) {
        raylib::DrawTextEx(*face, words.c_str(), {x * u, y * u}, size * u, 0, c);
        x += raylib::MeasureTextEx(*face, words.c_str(), size * u, 0).x / u;
      }
    if (afterhours::testing::test_input::detail::test_mode) afterhours::testing::VisibleTextRegistry::instance().register_text(s);
  }
  mutable std::vector<raylib::Rectangle> taken;  // the boards on the screen last picture, so nothing else lies on them
  mutable bool on_screen = false;
  static inline float fade = 1;  // while somebody reads a sign, everything written gets out of the way
  bool at_gate = false;          // the way to pay is being said, in the one place a hint has
  void box(float x, float y, float w, float h, raylib::Color c) const {
    if (on_screen && c.r == BOARD.r && c.g == BOARD.g && c.b == BOARD.b && w > 80 && h > 35) taken.push_back({x, y, w, h});
    raylib::DrawRectangleV({x * u, y * u}, {w * u, h * u}, c);
  }

  // Boards go down the left side, one under the other, all as wide as this. What does not fit is on the next page, and Tab turns it.
  static constexpr float BOARD_WIDE = 400;
  struct Pages { int now = 0, last = 0; float x = 0, top = 0, foot = 0, down = 0; bool any = false; } pages;
  // A board this high, with its line on top. Gives back where it is, or nothing when it is on another page.
  std::optional<raylib::Vector2> board(float tall) {
    pages.any = true;
    if (pages.down > pages.top && pages.down + tall > pages.foot) pages.last++, pages.down = pages.top;
    const raylib::Vector2 at{pages.x, pages.down};
    pages.down += tall + 14;
    if (pages.last != pages.now) return {};
    box(at.x, at.y, BOARD_WIDE, tall, BOARD), box(at.x, at.y + 8, BOARD_WIDE, 3, CHALK);
    return at;
  }

  // A mode says its name in the board column, so modes can be on together without lying on each other.
  void note(const std::string &words, raylib::Color edge = CHALK) {
    const auto at = board(56);
    if (!at) return;
    box(at->x, at->y, 5, 56, edge);
    float size = 30;
    while (size > 18 && wide(bold, words, size) > BOARD_WIDE - 36) size -= 1;
    write(bold, words, at->x + 20, at->y + 28 - size * .55f, size, CHALK);
  }

  void bullet(const Service &s, float x, float y, float r) const { badge(bold, s, x * u, y * u, r * u); }
  bool counted_apart = false;  // while the rest fades in, the count is drawn on its own, or Go would blink
  void count_in(const Trip &trip, float w, float h) const {
    if (const int n = trip.countdown()) count(std::to_string(n), "#EE352E", w, h, static_cast<float>(n) + trip.lasted());
    if (trip.state <= Trip::WALKING && trip.lasted() >= 0 && trip.lasted() < .8f) count("Go", "#00933C", w, h, trip.lasted());
  }
  // 3, 2 and 1 look like the trains with those numbers. Each one lands a little big.
  void count(const std::string &what, const char *color, float w, float h, float since) const {
    if (afterhours::testing::test_input::detail::test_mode) afterhours::testing::VisibleTextRegistry::instance().register_text(what);
    bullet({what, color, "", "#FFFFFF", "", ""}, w / 2, h * .33f + 422, 116 + 26 * std::max(0.f, 1 - since * 6));
  }

  // Words with the letters of trains in them, "(NQRW) hall", the way the signs do it. Returns how wide that is.
  float label(const FloorPlan &plan, const std::string &s, float x, float y, float size, raylib::Color c, bool show = true) const {
    const float r = size * .47f, was = x;
    for (size_t i = 0; i < s.size();) {
      const size_t open = std::min(s.find('(', i), s.size()), shut = std::min(s.find(')', i), s.size());
      if (open > i) {
        const std::string words = s.substr(i, open - i);
        if (show) write(plain, words, x, y, size, c);
        x += wide(plain, words, size), i = open;
        continue;
      }
      for (size_t k = open + 1; k < shut; k++, x += 2 * r + 3)
        for (const Berth &b : plan.trains)
          for (const Service &v : b.services)
            if (show && v.letter == s.substr(k, 1)) bullet({v.letter, v.color, "", v.ink, "", ""}, x + r, y + size * .5f, r);
      i = shut + 1;
    }
    return x - was;
  }

  // Green when you are ahead and red when you are behind. Pale when that is getting less, and gold for the fastest anybody got from the last gate.
  static raylib::Color pace(float off, float was, bool gold = false) {
    if (gold) return {238, 190, 54, 255};
    return off < 0 ? off <= was ? raylib::Color{52, 214, 104, 255} : raylib::Color{140, 214, 160, 255} : off >= was ? raylib::Color{255, 84, 66, 255} : raylib::Color{240, 146, 134, 255};
  }
  static std::string behind(float off) { return std::format("{:+.1f}", off); }

  // The clock with your splits under it. The ones still to come are the best run's, until you go some other way.
  void race(const Trip &trip, const FloorPlan &plan, const std::string &seed, const Splits &mine, const Splits &best, float w) const {
    static constexpr float WIDE = 460, ROW = 42, SIZE = 28;
    const float x = w - 36 - WIDE, edge = w - 54, top = w < 1500 ? 214 : 36;  // under the sign when the picture is narrow
    const std::vector<Splits::Gate> ahead = best.ahead_of(mine);
    const std::string end = trip.boards < 0 ? "Out" : "On the (" + plan.trains[static_cast<size_t>(trip.boards)].services[static_cast<size_t>(trip.want)].letter + ")", now = timer(wording.clock >= 0 ? wording.clock : std::max(0.f, trip.state >= Trip::MADE_IT ? trip.time : trip.lasted()));
    const bool raced = best.over && mine.looked >= 0;
    const bool over = !wording.stops.empty();  // a chain card has the total big, and between stops it is still running
    if (!over) {  // at the end the card has the time and the seed, big
      box(x, top, WIDE, 84, BOARD), box(x, top + 6, WIDE, 3, CHALK);
      float fits = SIZE;
      const std::string which = std::format("Seed {}", seed);
      while (wide(plain, which, fits) > WIDE - 52 - wide(bold, now, 64)) fits -= .5f;
      write(plain, which, x + 18, top + 44 - fits * .5f, fits, SOFT);
      write(bold, now, edge - wide(bold, now, 64), top + 12, 64, raced ? pace(mine.off, mine.off) : CHALK);
    if (!wording.note.empty() || !wording.circles.empty()) {  // their own box left of the seed, 1 of 5 behind its circle
      const float circles_wide = static_cast<float>(wording.circles.size()) * 34, note_wide = circles_wide + (wording.note.empty() ? 12 : wide(bold, wording.note, 38) + 34);
      box(x - note_wide - 10, top, note_wide, 84, BOARD), box(x - note_wide - 10, top + 6, note_wide, 3, {246, 190, 40, 255});
      for (size_t i = 0; i < wording.circles.size(); i++) modifier_icon(wording.circles[i].first, (x - note_wide + 12 + static_cast<float>(i) * 34) * u, (top + 42) * u, 12 * u, wording.circles[i].second);
      if (!wording.note.empty()) write(bold, wording.note, x - note_wide + circles_wide + 8, top + 24, 38, CHALK);
    }
    }
    if (!wording.stops.empty()) {
      const float wide_ = w < 1460 ? 560 : 540, px = w < 1460 ? (w - wide_) / 2 : w - 36 - wide_;
      float y = w < 1460 ? 36 : top;
      box(px, y, wide_, 50 + 58 * static_cast<float>(wording.stops.size()), BOARD), box(px, y + 6, wide_, 3, CHALK);
      write(plain, "Stop", px + 18, y + 14, 25, FAR);
      write(plain, "Split", px + wide_ - 125 - wide(plain, "Split", 25), y + 14, 25, FAR);
      write(plain, "Total", px + wide_ - 14 - wide(plain, "Total", 25), y + 14, 25, FAR);
      y += 50;
      for (size_t i = 0; i < wording.stops.size(); i++, y += 58) {
        const Wording::Stop &s = wording.stops[i];
        if (i) box(px + 18, y, wide_ - 36, 2, {128, 128, 128, 58});
        write(bold, std::to_string(i + 1), px + 18, y + 14, 30, SOFT), bullet(s.train, px + 78, y + 29, 21);
        float size = 26;
        while (size > 17 && wide(plain, s.train.toward, size) > wide_ - 362) size -= 1;
        write(plain, s.train.toward, px + 112, y + 29 - size * .55f, size, CHALK);
        const std::string split = timer(s.split), total = timer(s.total);
        write(bold, split, px + wide_ - 125 - wide(bold, split, 30), y + 14, 30, s.missed ? ALERT : CHALK);
        write(plain, total, px + wide_ - 14 - wide(plain, total, 28), y + 15, 28, SOFT);
      }
      return;
    }
    if (quiet && trip.state == Trip::WALKING) {
      // The whole list is for the end. Running, only the last place you passed matters.
      if (mine.gates.empty()) return;
      const Splits::Gate &g = mine.gates.back();
      const float y = top + 84;
      box(x, y, WIDE, ROW, BOARD);
      const std::string name = g.place == Splits::END ? end : plan.places[static_cast<size_t>(g.place)], at = timer(g.time);
      label(plan, name, x + 18, y + 7, SIZE, CHALK), write(plain, at, edge - wide(plain, at, SIZE), y + 7, SIZE, CHALK);
      if (g.raced) write(bold, behind(g.off), edge - 112 - wide(bold, behind(g.off), SIZE), y + 7, SIZE, pace(g.off, mine.gates.size() > 1 ? mine.gates[mine.gates.size() - 2].off : 0, g.gold));
      return;
    }
    size_t skip = mine.gates.size() + ahead.size() > 9 ? std::min(mine.gates.size(), mine.gates.size() + ahead.size() - 9) : 0;
    float y = top + 84, was = skip ? mine.gates[skip - 1].off : 0;
    auto row = [&](const Splits::Gate &g, raylib::Color ink, raylib::Color back) {
      box(x, y, WIDE, ROW, back);
      const std::string name = g.place == Splits::END ? end : plan.places[static_cast<size_t>(g.place)], at = timer(g.time);
      label(plan, name, x + 18, y + 7, SIZE, ink), write(plain, at, edge - wide(plain, at, SIZE), y + 7, SIZE, ink);
    };
    auto told = [&](float off, raylib::Color c) { write(bold, behind(off), edge - 112 - wide(bold, behind(off), SIZE), y + 7, SIZE, c); };
    for (; skip < mine.gates.size(); skip++, y += ROW) {
      const Splits::Gate &g = mine.gates[skip];
      row(g, CHALK, BOARD);
      if (g.raced) told(g.off, pace(g.off, was, g.gold)), was = g.off;
    }
    for (size_t i = 0; i < ahead.size(); i++, y += ROW) {
      const bool next = i == 0 && trip.state == Trip::WALKING;
      row(ahead[i], next ? CHALK : FAR, next ? raylib::Color{38, 62, 116, 240} : BOARD);
      if (next && raced) told(mine.off, pace(mine.off, was));
    }
    // And for a moment where you are looking anyway.
    if (mine.gates.empty() || !mine.gates.back().raced || trip.state != Trip::WALKING || mine.at - mine.gates.back().time > 1.6f) return;
    const Splits::Gate &g = mine.gates.back();
    const std::string &name = plan.places[static_cast<size_t>(g.place)];
    const float lw = label(plan, name, 0, 0, 40, CHALK, false), dw = wide(bold, behind(g.off), 48), left = (w - lw - dw - 26) / 2;
    box(left - 24, 118, lw + dw + 74, 68, BOARD);
    label(plan, name, left, 133, 40, CHALK), write(bold, behind(g.off), left + lw + 26, 128, 48, pace(g.off, mine.gates.size() > 1 ? mine.gates[mine.gates.size() - 2].off : 0, g.gold));
  }

  Card fare;

  // How you did, on a card. It is drawn twice as big as you see it, so its edges come out smooth.
  raylib::Texture2D ticket(const Trip &trip, const FloorPlan &plan, const std::string &seed, float before, const char *watching, const Service &from, const Service &to) {
    static constexpr const char *NAME[] = {"No medal", "Bronze", "Silver", "Gold", "Top time"};
    static constexpr raylib::Color COLOR[] = {{0, 0, 0, 0}, {196, 116, 60, 255}, {186, 196, 204, 255}, {246, 190, 40, 255}, {28, 160, 98, 255}};
    const bool made = trip.state == Trip::MADE_IT, known = trip.perfect > 0, out_to = trip.boards < 0;
    const Trip::Medal m = trip.medal();
    Card::Words say{timer(trip.time), watching ? watching : known ? NAME[m] : "", watching ? COLOR[Trip::Top] : known ? COLOR[m] : COLOR[0], made};
    std::string then, race;
    if (made) {
      then = m == Trip::Top ? "As good as the computer" : std::format("{} is {}", NAME[m + 1], timer(trip.needed(static_cast<Trip::Medal>(m + 1))));
      if (trip.missed) then = (out_to ? "You were late. " : "You missed the 7:05. ") + then;
      if (watching) then = "Your turn";
      else if (!known) then = "Still working out the perfect run";
      if (before > 0 && !watching) race = trip.time < before ? std::format("{:.2f} faster than the best human run", before - trip.time) : std::format("{:.2f} behind the best human run", trip.time - before);
    } else {
      const bool out = trip.state == Trip::OUTSIDE, asleep = trip.on >= 0 && trip.on == trip.came;
      say.big = out ? out_to ? "Wrong exit" : "You left the station" : asleep ? "You never got off" : "Wrong train", say.kind = "", say.medal = COLOR[0];
      then = "You are out on the street";
      if (!out) {
        const Service &wrong = plan.trains[static_cast<size_t>(std::max(0, trip.on))].services[static_cast<size_t>(trip.on_service)];
        then = std::format("That was the {} to {}", wrong.letter, wrong.toward);
      }
    }
    if (!wording.big.empty()) say = {wording.big, watching ? watching : wording.kind, watching ? COLOR[Trip::Top] : COLOR[0], wording.good}, then = wording.then, race = watching ? "" : wording.race;
    const float was = u;
    u = std::clamp(2 * u, 1.f, 2.6f);
    const raylib::Texture2D done = fare.draw(bold, say, u, [&] {
      if (!watching) write(bold, your_name(), 160, 126, 29, {0, 88, 168, 255});  // whose card it is, under the name of the card
      float x = 34;
      if (trip.came >= 0) bullet(from, x + 24, Card::TOP + 41, 24), raylib::DrawTriangle({(x + 62) * u, (Card::TOP + 31) * u}, {(x + 62) * u, (Card::TOP + 51) * u}, {(x + 76) * u, (Card::TOP + 41) * u}, FAR), x += 90;
      bullet(to, x + 26, Card::TOP + 41, 24);
      float size = 42;
      while (x + 66 + wide(bold, to.toward, size) > Card::W - 34) size -= 1;
      write(bold, to.toward, x + 66, Card::TOP + 41 - size * .5f, size, CHALK);
      float small = 30;
      while (wide(plain, then, small) + wide(bold, race, small) > Card::W - 96) small -= .5f;
      write(plain, then, 34, Card::TOP + 97 - small * .5f, small, SOFT), write(bold, race, Card::W - 34 - wide(bold, race, small), Card::TOP + 97 - small * .5f, small, CHALK);
      if (plan.hard.people) write(bold, "Hard", 160, 162, 26, {0, 88, 168, 255});  // under whose card it is, clear of the time
      const std::string which = std::format("Seed {}", seed);
      const std::string keys = std::format("{}  again   {}  new trip   {}  type a seed", controls::prompt("again"), controls::prompt("new_trip"), controls::prompt("seed"));
      float fits = 34;
      while (wide(bold, keys, fits) + wide(bold, which, fits) > Card::W - 270) fits -= .5f;
      write(bold, keys, std::max(206.f, 78 + static_cast<float>(wording.circles.size()) * 38), Card::END + 23 - fits * .5f, fits, CHALK), write(bold, which, Card::W - 30 - wide(bold, which, fits), Card::END + 23 - fits * .5f, fits, CHALK);
      for (size_t i = 0; i < wording.circles.size(); i++) modifier_icon(wording.circles[i].first, (52 + static_cast<float>(i) * 38) * u, (Card::END + 23) * u, 16 * u, wording.circles[i].second);
    });
    u = was;
    return done;
  }

  static raylib::Font read(const char *name, bool plain_face = false) {
    loading_times::Span timed(std::string("font ") + name);
    // Every letter a Steam name can be drawn in, not only the plain ones, and only the letters
    // Liberation Sans really has. The whole blocks used to be asked for, and raylib rightly
    // complained that 71 of them are in neither face: some Greek, a few Vietnamese letters and
    // much of the punctuation block. These ranges are what the two files carry, and both carry
    // the same letters. One letter is still left out of the plain face on its own. U+1E1C, an E
    // with a cedilla under it and a breve over it, stands 98 dots tall in a 96 dot face, and
    // raylib will not draw a glyph that tall without saying so at any size. The bold one fits,
    // and runs above borrows it.
    std::vector<int> letters;
    for (auto [a, b] : {std::pair{0x20, 0x7e}, {0xa1, 0x24f}, {0x374, 0x375}, {0x37a, 0x37e}, {0x384, 0x38a}, {0x38c, 0x38c}, {0x38e, 0x3a1},
                        {0x3a3, 0x3ce}, {0x3d0, 0x4ff}, {0x1e00, 0x1e9b}, {0x1e9e, 0x1e9e}, {0x1ea0, 0x1ef9}, {0x2010, 0x2010}, {0x2012, 0x2022},
                        {0x2026, 0x2026}, {0x202a, 0x2030}, {0x2032, 0x2034}, {0x2039, 0x203a}, {0x203c, 0x203c}, {0x203e, 0x203e}, {0x2044, 0x2044},
                        {0x205e, 0x205e}})
      for (int c = a; c <= b; c++)
        if (!plain_face || c != 0x1e1c) letters.push_back(c);
    raylib::Font f = raylib::LoadFontEx((std::string("resources/fonts/") + name).c_str(), 96, letters.data(), static_cast<int>(letters.size()));
    raylib::GenTextureMipmaps(&f.texture);
    raylib::SetTextureFilter(f.texture, raylib::TEXTURE_FILTER_TRILINEAR);
    return f;
  }
  static raylib::Color paint(const std::string &hex) {
    unsigned v = static_cast<unsigned>(std::stoul(hex.substr(1), nullptr, 16));
    return {static_cast<unsigned char>(v >> 16), static_cast<unsigned char>(v >> 8), static_cast<unsigned char>(v), 255};
  }

  // The letter of a train. Its shape says what the color does, for anyone who cannot see the color.
  static void badge(const raylib::Font &f, const Service &s, float x, float y, float r, bool lit = false) {
    if (s.letter.empty()) {  // a way out
      raylib::DrawRectangleV({x - r * 1.05f, y - r * .62f}, {r * 2.1f, r * 1.24f}, {196, 30, 24, 255});
      const float size = r * .92f;
      return raylib::DrawTextEx(f, "Exit", {x - raylib::MeasureTextEx(f, "Exit", size, 0).x / 2, y - size * .5f}, size, 0, CHALK);
    }
    raylib::Color c = paint(s.color);
    if (lit) {  // for a screen inside the station, which the camera has yet to brighten
      auto dim = [](unsigned char v) { return static_cast<unsigned char>(std::pow(static_cast<float>(v) / 255, 2.2f) * 235); };
      c = {dim(c.r), dim(c.g), dim(c.b), 255};
    }
    if (s.ring == "diamond") raylib::DrawPoly({x, y}, 4, r * 1.24f, 0, c);
    else raylib::DrawCircleV({x, y}, r, c);
    const float size = r * (s.letter.size() > 1 ? .95f : 1.5f);
    raylib::DrawTextEx(f, s.letter.c_str(), {x - raylib::MeasureTextEx(f, s.letter.c_str(), size, 0).x / 2, y - size * .5f}, size, 0, paint(s.ink));
  }

  Hud() : bold(read("LiberationSans-Bold.ttf")), plain(read("LiberationSans-Regular.ttf", true)) {}

  // Anything else, on top of the picture. draw gets how wide and how high it is.
  template <class Draw> void over(const gpu::Target &t, Draw &&draw) {
    u = static_cast<float>(std::min(t.w, t.h)) / 1080.f, screen_w = static_cast<float>(t.w) / u, screen_h = static_cast<float>(t.h) / u;
    raylib::RenderTexture2D paper{t.draw, {t.color, t.w, t.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, t.w, t.h, 1, 19}};
    raylib::BeginTextureMode(paper);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    on_screen = true, draw(static_cast<float>(t.w) / u, static_cast<float>(t.h) / u), on_screen = false;
    raylib::EndTextureMode();
    glDisable(GL_BLEND);
  }

  // Instead of everything else, while you type a seed.
  void ask(const gpu::Target &t, const std::string &typed) {
    u = static_cast<float>(std::min(t.w, t.h)) / 1080.f, screen_w = static_cast<float>(t.w) / u, screen_h = static_cast<float>(t.h) / u;
    const float w = static_cast<float>(t.w) / u, h = static_cast<float>(t.h) / u, x = w / 2 - 330, y = h * .36f;
    raylib::RenderTexture2D paper{t.draw, {t.color, t.w, t.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, t.w, t.h, 1, 19}};
    raylib::BeginTextureMode(paper);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    box(0, 0, w, h, {0, 0, 0, 150}), box(x, y, 660, 268, BOARD), box(x, y + 10, 660, 4, CHALK);
    write(plain, "Type a seed", x + 30, y + 32, 44, SOFT);
    write(bold, typed, x + 30, y + 88, 100, CHALK), box(x + 34 + (typed.empty() ? 0.f : wide(bold, typed, 100)), y + 98, 5, 80, CHALK);
    write(plain, "Letters and numbers, up to 8", x + 30, y + 206, 32, FAR);
    const std::string go = std::format("{}  start    {}  back", controls::prompt("start"), controls::prompt("menu"));
    write(plain, go, x + 630 - wide(plain, go, 32), y + 42, 32, SOFT);
    raylib::EndTextureMode();
    glDisable(GL_BLEND);
  }

  // Where the card lies. A chain's stops take the top of a narrow picture, so the card moves down.
  raylib::Vector2 card_at(float w, float h, float below = 52) const {
    float y = (h - below) / 2;
    if (w < 1460 && !wording.stops.empty()) y = std::max(y, 36 + 50 + 58 * static_cast<float>(wording.stops.size()) + 24 + Card::H / 2);
    return {w < 1460 ? w / 2 : std::min(w / 2, w - (wording.stops.empty() ? 545 : 626) - Card::W / 2), y};
  }
  std::function<void(float, float)> under;    // on the station, under every board: ghost names
  int part = 0;  // 0 everything, 1 the ride card alone, 2 everything else, so the card can arrive first
  std::function<void(float, float)> instead;  // something that needs the whole screen to write on, for as long as it does
  void draw(const gpu::Target &t, const Trip &trip, const FloorPlan &plan, const std::string &seed, float before, float best, bool at_gate, const char *watching, const Splits &mine, const Splits &to_beat, const std::function<void(float, float)> &more = {}) {
    if (instead) return over(t, instead);
    u = static_cast<float>(std::min(t.w, t.h)) / 1080.f, screen_w = static_cast<float>(t.w) / u, screen_h = static_cast<float>(t.h) / u;
    const float w = static_cast<float>(t.w) / u, h = static_cast<float>(t.h) / u;
    const bool out_to = trip.boards < 0;
    const Service street{"", "#FFFFFF", "", "#000000", plan.goals[trip.to].label, "Up to the street"}, &to = out_to ? street : plan.trains[static_cast<size_t>(trip.boards)].services[static_cast<size_t>(trip.want)];
    const Service none{}, &from = trip.came < 0 ? none : plan.trains[static_cast<size_t>(trip.came)].services[static_cast<size_t>(trip.rode)];
    raylib::Texture2D card{};
    if (trip.state >= Trip::MADE_IT && wording.card) card = ticket(trip, plan, seed, before, watching, from, to);
    raylib::RenderTexture2D paper{t.draw, {t.color, t.w, t.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, t.w, t.h, 1, 19}};
    raylib::BeginTextureMode(paper);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    on_screen = true;
    if (trip.state >= Trip::MADE_IT && wording.card) { const auto [x, y] = card_at(w, h); taken.push_back({x - Card::W / 2, y - Card::H / 2, Card::W, Card::H + 120}); }
    if (under && part != 1) under(w, h);
    if (part != 1 && (trip.state != Trip::RIDING || wording.clock >= 0) && (trip.state == Trip::WALKING || trip.state == Trip::RIDING || w >= 1460 || !wording.stops.empty())) race(trip, plan, seed, mine, to_beat, w);
    if (part != 1 && trip.state == Trip::RIDING && wording.clock < 0) {
      const std::string which = std::format("Seed {}", seed);
      const float sw = wide(plain, which, 28);
      box(w - 72 - sw, 36, sw + 36, 48, BOARD), write(plain, which, w - 54 - sw, 46, 28, SOFT);
      for (size_t i = 0; i < wording.circles.size(); i++) modifier_icon(wording.circles[i].first, (w - 92 - sw - static_cast<float>(wording.circles.size() - 1 - i) * 30) * u, 60 * u, 13 * u, wording.circles[i].second);
    }
    if (part != 2 && !counted_apart) count_in(trip, w, h);
    if (trip.state == Trip::RIDING && part != 2) {
      float size = 92, room = w - 120;
      while (wide(bold, to.toward, size) + 190 > room) size -= 2;
      float from_size = 44;
      const std::string walked = "You just walked in at " + plan.goals[trip.from].label;
      while (from_size > 26 && (trip.came < 0 ? wide(plain, walked, from_size) : wide(plain, "You are on the", from_size) + wide(bold, "to " + from.toward, from_size) + 110) > w - 180) from_size -= 2;
      const float bw = std::min(w - 120, std::max({wide(bold, to.toward, size) + 190, trip.came < 0 ? wide(plain, walked, from_size) + 20 : wide(plain, "You are on the", from_size) + wide(bold, "to " + from.toward, from_size) + 110, 700.f})), x = (w - bw) / 2, y = h * .33f;
      // where you are, then where you have to be
      box(x - 30, y - 140, bw + 60, 84, BOARD);
      if (trip.came < 0) write(plain, walked, x, y - 98 - from_size * .52f, from_size, SOFT);
      else {
        const float after = x + wide(plain, "You are on the", from_size) + 46;
        write(plain, "You are on the", x, y - 98 - from_size * .52f, from_size, SOFT), bullet(from, after, y - 98, 28), write(bold, "to " + from.toward, after + 44, y - 98 - from_size * .52f, from_size, CHALK);
      }
      box(x - 30, y - 34, bw + 60, 296, BOARD), box(x - 30, y - 24, bw + 60, 4, CHALK);
      write(plain, out_to ? "Be out by 7:05" : "Make it to the 7:05", x, y, 50, SOFT);
      if (plan.hard.people) write(bold, "Hard", x + bw - wide(bold, "Hard", 32), y + 12, 32, SOFT);
      bullet(to, x + 74, y + 152, 66);
      write(bold, to.toward, x + 172, y + 152 - size * .54f, size, CHALK);
      // 7:05 means nothing until a clock appears, so the sign says how long there is.
      const std::string given = (to.bound == to.toward ? "" : to.bound + ", ") + left(trip.leaves - (trip.came < 0 ? Trip::GO : 0.f)) + " to make it";
      float small = 38;
      while (small > 24 && wide(plain, given, small) > bw - 150) small -= 2;
      write(plain, given, x + 174, y + 152 + size * .46f, small, SOFT);
    } else if (trip.state == Trip::WALKING) {
      float until = trip.next_leaves() - trip.clock;
      // The station's signs mostly say the direction, not the last stop, so the board keeps
      // it for the whole trip. Whitehall St is on no hanging sign until its own platform;
      // Downtown is on every sign that leads there. A missed train still names itself,
      // because "next one" at the wrong platform sounds like a reason to wait there.
      // With any train there, the next one to go may have another letter.
      const Service &sooner = [&]() -> const Service & {
        if (trip.also_counts.empty()) return to;
        const auto [t, q] = trip.next_of_any().first;
        return plan.trains[static_cast<size_t>(t)].services[static_cast<size_t>(q)];
      }();
      const std::string way = out_to || to.bound == to.toward ? "" : to.bound + " ", late = out_to ? "Late, keep going" : "Missed it, next " + way + sooner.letter + " in " + left(until), soon = out_to ? "Be out in " + left(until) : (way.empty() ? "" : to.bound + ", ") + "7:05 in " + left(until), status = trip.missed ? late : soon;
      float size = 46;
      std::vector<const Service *> others;  // every other letter that gets you there, beside yours
      for (const auto &[t, q] : trip.also_counts)
        if (const Service &s = plan.trains[static_cast<size_t>(t)].services[static_cast<size_t>(q)]; s.letter != to.letter && std::ranges::none_of(others, [&](const Service *o) { return o->letter == s.letter; })) others.push_back(&s);
      const float more = 72 * static_cast<float>(others.size());
      while (size > 30 && wide(bold, to.toward, size) + 166 + more > w - 72) size -= 2;
      const float bw = more + std::max(wide(bold, to.toward, size) + 118, 119 + wide(plain, status, 30));
      box(36, 36, bw + 24, 112, BOARD), box(36, 42, bw + 24, 3, CHALK);
      bullet(to, 86, 96, 33);
      for (size_t i = 0; i < others.size(); i++) bullet(*others[i], 158 + 72 * static_cast<float>(i), 96, 33);
      write(bold, to.toward, 136 + more, 92 - size * .78f, size, CHALK);
      write(plain, status, 137 + more, 104, 30, trip.missed || until < 15 ? ALERT : SOFT);
      box(36, 154, trip.came < 0 ? wide(plain, "In from " + plan.goals[trip.from].label, 28) + 36 : 184, 48, BOARD);  // and where you came from
      if (trip.came < 0) write(plain, "In from " + plan.goals[trip.from].label, 54, 164, 28, SOFT);
      else write(plain, "Off the", 54, 164, 28, SOFT), bullet(from, 180, 178, 18);
      if (watching) {
        // Under your train, never across it or across the clock.
        const float pw = wide(bold, watching, 40);
        box(36, 212, pw + 48, 68, BOARD), box(36, 218, pw + 48, 3, CHALK), write(bold, watching, 60, 228, 40, CHALK);
      } else if (trip.on >= 0 && !(trip.on == trip.boards && trip.on_service == trip.want) && (trip.on != trip.came || trip.clock > 2)) {
        // Standing in a train is not the end until its doors close, so say which one it is
        // while getting off is still free. Straight across the platform at Union Sq puts
        // you on the opposite L without a word from the screen, and the card was the first
        // thing that mentioned it. The train you came in on gets two seconds first.
        const auto &services = plan.trains[static_cast<size_t>(trip.on)].services;
        const Service &wrong = services[static_cast<size_t>(std::clamp(trip.on_service, 0, static_cast<int>(services.size()) - 1))];
        const std::string words = "to " + wrong.toward + ". Wrong train, get off.";
        float told = 36;
        while (told > 22 && wide(bold, words, told) + 120 > w - 72) told -= 2;
        const float ww = wide(bold, words, told) + 118, wx = (w - ww) / 2;
        box(wx, 36, ww, 84, BOARD), box(wx, 42, ww, 3, ALERT);
        bullet(wrong, wx + 44, 78, 26);
        write(bold, words, wx + 86, 78 - told * .54f, told, CHALK);
      }
      if (at_gate) {
        const std::string tap = controls::prompt("tap") + " to tap";
        float pw = wide(bold, tap, 40);
        box((w - pw) / 2 - 24, h - 150, pw + 48, 68, BOARD), write(bold, tap, (w - pw) / 2, h - 136, 40, CHALK);
      }
    } else if (wording.card && trip.state != Trip::RIDING) {
      // It comes in from the right, like a swipe, and lies a little crooked.
      const float since = std::clamp((trip.lasted() - trip.time) / .4f, 0.f, 1.f), away = std::pow(1 - since, 3.f), below = (trip.perfect > 0 ? 52.f : 0.f) + (best > 0 ? 52.f : 0.f);
      const auto [x, y] = card_at(w, h, below);
      const raylib::Rectangle all{0, 0, static_cast<float>(card.width), -static_cast<float>(card.height)};
      for (const auto &[by, c] : {std::pair{12.f, raylib::Color{0, 0, 0, 96}}, {0.f, raylib::Color{255, 255, 255, 255}}})
        raylib::DrawTexturePro(card, all, {(x + by + away * w * .8f) * u, (y + by * 1.3f) * u, Card::W * u, Card::H * u}, {Card::W / 2 * u, Card::H / 2 * u}, -2.4f - 9 * away, c);
      float at = y + Card::H / 2 + 38;
      auto offer = [&](const std::string &see) {
        const float ow = wide(plain, see, 30);
        box(x - ow / 2 - 20, at, ow + 40, 46, BOARD), write(plain, see, x - ow / 2, at + 8, 30, CHALK), at += 52;
      };
      if (trip.perfect > 0) offer(controls::prompt("watch") + "  watch the tool-assisted perfect run, " + timer(trip.perfect));
      if (best > 0) offer(controls::prompt("best") + "  watch the best human run, " + timer(best));
    }
    if (more && part != 1) {
      const bool narrow = w < 1460;
      pages = {pages.now, 0, 36, 222, h - 96, 222, false};
      if (trip.state == Trip::RIDING) pages.top = narrow ? h * .33f + 282 : 36;
      else if (trip.state == Trip::WALKING) pages.top = watching ? 294 : 222;
      else if (narrow) pages.x = (w - BOARD_WIDE) / 2, pages.top = 36, pages.last = 1;  // the card is the first page, the boards follow it
      pages.down = pages.top;
      if (narrow && trip.state >= Trip::MADE_IT && pages.now > 0) box(0, 0, w, h, {0, 0, 0, 190});
      more(w, h);
      if (!pages.any) pages.last = 0;
      if (pages.last > 0) {
        const std::string turn = std::format("{} for more", controls::prompt("boards"));
        box(36, h - 84, wide(plain, turn, 30) + 40, 48, BOARD), write(plain, turn, 56, h - 75, 30, CHALK);
      }
      if (pages.now > pages.last) pages.now = 0;
    }
    on_screen = false;
    raylib::EndTextureMode();
    glDisable(GL_BLEND);
  }
};
