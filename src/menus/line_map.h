#pragma once
// Where to play, as a map. Play comes here: the stations where they really are, on the real lines in their
// real colours, and a train that runs along the lines to the one you are on. Esc goes one level up, to the
// cities of map/ on a map of the world. Flat colour, thick lines, simple shapes and a lot of empty space. The water and parks stay close
// to the land, the way map/nyc has them, so the lines and names carry the picture, the way the little transit games draw a city. The shapes come from map/nyc and map/, simplified hard:
// Manhattan gets more room than geography allows, and close cities are pushed apart so their names fit.
namespace menu {
namespace line_map_detail {

inline const Ink Land{243, 241, 235, 255}, Water{212, 228, 234, 255}, Dark{35, 37, 40, 255}, Soft{105, 108, 104, 255},
    Faint{158, 160, 154, 255}, Park{218, 230, 204, 255}, White{255, 255, 255, 255};
inline const Ink Blue{0, 98, 207, 255}, Red{216, 34, 51, 255}, Orange{235, 104, 0, 255}, Green{0, 153, 82, 255},
    Yellow{246, 188, 38, 255}, Purple{154, 56, 161, 255}, Grey{124, 133, 140, 255}, Brown{142, 92, 51, 255}, Lime{121, 149, 52, 255};

// The map is drawn for a picture 1920 wide and centred in whatever there is. It slides in a little when the
// page turns, and then it stands still: only the trains move.
struct Paper {
  Canvas &c;
  Menu &m;
  float ox;
  Paper(Canvas &canvas, Menu &menu_) : c(canvas), m(menu_), ox((c.w - 1920) / 2 + (1 - ease_out(m.since_page() / .55f)) * 46) {}
  Dot at(Dot p) const { return {p.x + ox, p.y}; }
  std::vector<Dot> at(const std::vector<Dot> &p) const {
    std::vector<Dot> out;
    for (Dot q : p) out.push_back(at(q));
    return out;
  }
  void shape(const std::vector<Dot> &p, Ink colour) { c.shape(at(p), colour); }
  void line(const std::vector<Dot> &p, Ink colour, float thick) {
    for (size_t i = 1; i < p.size(); i++) c.line(at(p[i - 1]), at(p[i]), thick, colour);
    for (Dot q : p) c.circle(at(q), thick / 2, colour);  // round joints and round ends
  }
  // Words with the ground cut out around them, the way a printed map keeps a name off the lines.
  void words(const std::string &s, float x, float y, float size, Ink colour, Ink ground = Land, bool bold = true, int align = 0) {
    for (Dot o : {Dot{-4, 0}, {4, 0}, {0, -4}, {0, 4}, {-3, -3}, {3, -3}, {-3, 3}, {3, 3}}) c.text(s, x + ox + o.x, y + o.y, size, ground, bold, 0, align);
    c.text(s, x + ox, y, size, colour, bold, 0, align);
  }
  void text(const std::string &s, float x, float y, float size, Ink colour, bool bold = true, int align = 0, float tracking = 0) { c.text(s, x + ox, y, size, colour, bold, tracking, align); }
};

// Where a train is along a line, and which way it faces. t is a share of the whole length.
inline std::pair<Dot, Dot> along(const std::vector<Dot> &p, float t) {
  float all = 0;
  for (size_t i = 1; i < p.size(); i++) all += std::hypot(p[i].x - p[i - 1].x, p[i].y - p[i - 1].y);
  float want = std::clamp(t, 0.f, 1.f) * all;
  for (size_t i = 1; i < p.size(); i++) {
    const float len = std::hypot(p[i].x - p[i - 1].x, p[i].y - p[i - 1].y);
    if (want <= len || i + 1 == p.size()) {
      const Dot way = len ? Dot{(p[i].x - p[i - 1].x) / len, (p[i].y - p[i - 1].y) / len} : Dot{1, 0};
      return {between(p[i - 1], p[i], len ? std::clamp(want / len, 0.f, 1.f) : 0), way};
    }
    want -= len;
  }
  return {p.back(), {1, 0}};
}

// A little train: a white car with a dark edge, its line's colour along the side, and windows.
inline void train(Paper &p, Dot where, Dot way, Ink colour, float size = 1) {
  const float half = 27 * size;
  const Dot a{where.x - way.x * half, where.y - way.y * half}, b{where.x + way.x * half, where.y + way.y * half};
  p.c.line({a.x + p.ox + 3, a.y + 5}, {b.x + p.ox + 3, b.y + 5}, 25 * size, {35, 37, 40, 46});  // its shadow, barely
  p.line({a, b}, Dark, 27 * size);
  p.line({a, b}, colour, 20 * size);
  for (float t : {-.62f, -.21f, .21f, .62f}) p.c.circle(p.at({where.x + way.x * half * t, where.y + way.y * half * t}), 4.2f * size, White);
}

// The train you are choosing with, running the segments between the choices as the spring carries it.
inline void choosing(Paper &p, const std::vector<std::vector<Dot>> &segments, const std::vector<Ink> &colours, float size = 1) {
  const float pos = std::clamp(p.m.pos, 0.f, static_cast<float>(segments.size()));
  const size_t i = std::min<size_t>(static_cast<size_t>(pos), segments.size() - 1);
  const auto [where, way] = along(segments[i], pos - static_cast<float>(i));
  train(p, where, way, colours[i], size);
}

// A station: white, with a dark edge, big when you are on it. Not open yet is grey, and saying no shakes it.
inline void stop(Paper &p, Dot where, int i, bool soon, float base = 21, bool diamond = false) {
  Menu &m = p.m;
  const float near = clamp01(1 - std::fabs(m.pos - static_cast<float>(i)));
  where.x += soon && m.picked_at == i ? std::sin((m.time - m.picked) * 34) * 7 * clamp01(1 - (m.time - m.picked) / .38f) : 0;
  const float r = base + 13 * near + (i == m.at ? 3.f : 0.f);
  if (i == m.at) p.c.ring(p.at(where), r + 9, r + 13, alpha(soon ? Faint : Dark, .55f + .2f * std::sin(m.time * 2.6f)));
  const Ink edge = soon ? Faint : Dark;
  if (diamond) {
    p.shape({{where.x, where.y - r - 4}, {where.x + r + 4, where.y}, {where.x, where.y + r + 4}, {where.x - r - 4, where.y}}, edge);
    p.shape({{where.x, where.y - r + 3}, {where.x + r - 3, where.y}, {where.x, where.y + r - 3}, {where.x - r + 3, where.y}}, White);
    p.text("?", where.x, where.y - r * .62f, r * 1.25f, Dark, true, 1);
  } else {
    p.c.circle(p.at(where), r, edge);
    p.c.circle(p.at(where), r - 6.5f, White);
  }
}

// The word in the corner that goes back, saying the key that does it too.
inline void back_word(Paper &p, const std::string &label, Ink ground) {
  p.words("<  " + label, 80, 56, 32, Soft, ground);
  p.words("Esc", 80, 96, 24, Faint, ground, false);
  p.c.hit(-1, 64 + p.ox, 44, 210, 86);
}


inline void medals(Paper &p, const Choice &ch, float x, float y) {
  if (!ch.trips) return p.text("No trips yet", x, y + 8, 32, Soft, false);
  p.text(std::to_string(ch.trips), x, y, 66, Dark);
  p.text(ch.trips == 1 ? "trip finished" : "trips finished", x + p.c.wide(std::to_string(ch.trips), 66) + 20, y + 28, 30, Soft, false);
  static constexpr Ink Colours[] = {{53, 144, 190, 255}, {232, 184, 32, 255}, {192, 198, 204, 255}, {196, 122, 58, 255}};
  static constexpr const char *Names[] = {"top", "gold", "silver", "bronze"};
  float mx = x;
  for (int i = 0; i < 4; i++) {
    if (!ch.medals[static_cast<size_t>(i)]) continue;
    p.c.circle(p.at({mx + 23, y + 128}), 23, Colours[i]);
    p.c.circle(p.at({mx + 16, y + 121}), 7, alpha(White, .45f));
    p.text(std::to_string(ch.medals[static_cast<size_t>(i)]), mx + 58, y + 104, 38, Dark);
    p.text(Names[i], mx + 58, y + 148, 22, Soft, false);
    mx += 150;
  }
}

inline void new_york(Paper &p) {
  Canvas &c = p.c;
  Menu &m = p.m;
  c.rect(0, 0, c.w, c.h, Land);
  // The Hudson, the harbour and the East River.
  p.shape({{-500, -40}, {570, -40}, {430, 330}, {340, 690}, {300, 930}, {360, 1020}, {470, 1120}, {-500, 1120}}, Water);
  p.shape({{1110, -40}, {1280, -40}, {1170, 340}, {1080, 650}, {950, 950}, {910, 1120}, {720, 1120}, {800, 930}, {930, 620}, {1015, 320}}, Water);
  p.shape({{790, -40}, {930, -40}, {870, 170}, {740, 140}}, Park);   // Central Park
  p.shape({{678, 512}, {716, 522}, {706, 566}, {668, 556}}, Park);   // and the square itself

  struct Line { Ink colour; float thick; std::vector<Dot> points; };
  // The real trunks through the three stations at one confident weight, and the two that only pass by
  // clearly thinner, the way a real diagram ranks them. One line a colour: the letters that share a track
  // are beside the station.
  const std::vector<Line> lines{
      {Orange, 7, {{1360, 180}, {1120, 235}, {950, 230}, {830, 300}, {715, 375}, {585, 565}, {585, 705}, {760, 800}, {930, 920}, {980, 1120}}},
      {Lime, 7, {{1220, 380}, {1150, 550}, {1125, 770}, {1150, 1010}, {1120, 1120}}},
      {Blue, 17, {{720, -40}, {650, 150}, {655, 250}, {595, 385}, {495, 525}, {465, 670}, {425, 795}, {470, 880}, {610, 990}, {780, 1040}}},
      {Red, 17, {{790, -40}, {700, 150}, {700, 250}, {635, 370}, {545, 565}, {500, 700}, {455, 800}, {470, 880}, {540, 1010}, {620, 1120}}},
      {Brown, 17, {{455, 925}, {470, 880}, {545, 840}, {650, 770}, {770, 780}, {980, 740}, {1160, 730}, {1360, 770}}},
      {Grey, 17, {{470, 515}, {565, 550}, {665, 570}, {800, 620}, {980, 710}, {1100, 800}, {1360, 900}}},
      {Purple, 17, {{500, 292}, {700, 250}, {800, 292}, {880, 302}, {1060, 380}, {1180, 360}, {1360, 400}}},
      {Green, 17, {{1020, -40}, {925, 170}, {880, 302}, {790, 430}, {665, 570}, {585, 720}, {520, 840}, {470, 880}, {425, 970}, {520, 1120}}},
      {Yellow, 17, {{990, -40}, {850, 110}, {770, 180}, {700, 250}, {690, 350}, {682, 430}, {665, 570}, {635, 670}, {555, 795}, {500, 855}, {425, 990}}},
  };
  for (const Line &l : lines) p.line(l.points, White, l.thick + 6);  // the white a real diagram leaves where lines cross or run together
  for (const Line &l : lines) p.line(l.points, l.colour, l.thick);
  // The stops along the way, small. Nobody has to read them; they are what makes it a subway.
  for (Dot q : {Dot{500, 292}, {880, 302}, {800, 292}, {635, 370}, {545, 565}, {470, 515}, {800, 620}, {1100, 800}, {1180, 360}, {585, 705}, {425, 795}, {925, 170}, {770, 180}, {770, 780}, {1360, 400}, {1360, 770}, {1360, 900}})
    c.circle(p.at(q), 11, Dark), c.circle(p.at(q), 6.5f, White);
  // A train or two going about their day, slowly, there and back.
  for (auto [which, speed, phase] : {std::tuple{5, .028f, .15f}, {6, .022f, .7f}, {3, .018f, .45f}}) {
    const float t = std::fmod(m.time * speed + phase, 2.f);
    const auto [where, way] = along(lines[static_cast<size_t>(which)].points, t < 1 ? t : 2 - t);
    train(p, where, t < 1 ? way : Dot{-way.x, -way.y}, lines[static_cast<size_t>(which)].colour, .72f);
  }

  const std::vector<Dot> stops{{700, 250}, {682, 430}, {665, 570}, {470, 880}};
  for (int i = 0; i < 4; i++) {
    const Choice &ch = m.choices[static_cast<size_t>(i)];
    stop(p, stops[static_cast<size_t>(i)], i, ch.soon, 21, i == 1);
    p.words(ch.label, stops[static_cast<size_t>(i)].x + 62, stops[static_cast<size_t>(i)].y - 24, i == m.at ? 48 : 42, ch.soon ? Soft : Dark);
    if (ch.soon) p.words("Hard, soon", stops[static_cast<size_t>(i)].x + 62, stops[static_cast<size_t>(i)].y + 26, 30, Faint, Land, false);
    c.hit(i, stops[static_cast<size_t>(i)].x - 70 + p.ox, stops[static_cast<size_t>(i)].y - 62, 380, 124);
  }
  // Down the Broadway line to Union Sq, and the 4 5 from there to Fulton St: the way a train really goes.
  choosing(p, {{{700, 250}, {690, 350}, {682, 430}}, {{682, 430}, {665, 570}}, {{665, 570}, {585, 720}, {520, 840}, {470, 880}}}, {Yellow, Yellow, Green});

  back_word(p, "Cities", Water);
  p.words("New York", 80, 138, 64, Dark, Water);

  // What you want to know about the one you are on, in the empty part of Queens.
  const Choice &ch = m.here();
  const float x = 1390 + (1 - ease_out(m.since_move() / .35f)) * 18;
  const std::vector<std::string> name = ch.id == "times_sq" ? std::vector<std::string>{"Times Sq", "42 St"} : ch.id == "union_sq" ? std::vector<std::string>{"14 St", "Union Sq"} : std::vector<std::string>{ch.label};
  float y = 196;
  for (const std::string &part : name) p.text(part, x, y, 88, ch.soon ? Soft : Dark), y += 94;
  if (ch.id == "either") {
    y += 18;
    for (const char *where : {"14 St-Union Sq", "Times Sq-42 St"}) c.circle(p.at({x + 12, y + 20}), 12, Dark), c.circle(p.at({x + 12, y + 20}), 7, White), p.text(where, x + 44, y, 38, Dark), y += 62;
  } else {
    y += 22;
    std::istringstream letters(ch.value);
    float bx = x + 32;
    int n = 0;  // five to a row, so Times Sq's nine fit the paper instead of running off it
    for (std::string letter; letters >> letter; n++) {
      if (n == 5) bx = x + 32, y += 76;
      c.bullet(letter, p.at({bx, y + 32}), 32, ch.soon ? .58f : 1), bx += 72;
    }
    y += 96;
  }
  if (ch.soon) {
    c.rounded(x + p.ox, 608, 128, 54, 27, Dark);
    p.text("HARD", x + 64, 620, 30, White, true, 1, 3);
    p.text("Not open yet", x, 694, 34, Soft, false);
  } else medals(p, ch, x, 608);
  if (!ch.soon) p.text("Enter", x, 966, 34, Dark), p.text("play", x + 118, 966, 34, Soft, false);
}

inline void cities(Paper &p) {
  Canvas &c = p.c;
  Menu &m = p.m;
  c.rect(0, 0, c.w, c.h, Water);
  auto lonlat = [](const std::vector<Dot> &in) {
    std::vector<Dot> out;
    for (Dot q : in) out.push_back({970 + q.x * 5.55f, 625 - q.y * 8.4f});
    return out;
  };
  // The coasts, by longitude and latitude, with everything small left out.
  const std::vector<std::vector<Dot>> land{
      {{-168, 65}, {-161, 70}, {-145, 70}, {-130, 70}, {-115, 68}, {-100, 69}, {-90, 69}, {-82, 66}, {-86, 60}, {-82, 55}, {-78, 58}, {-77, 62}, {-70, 62}, {-65, 60}, {-60, 55}, {-65, 50}, {-70, 44}, {-74, 40}, {-76, 35}, {-80, 32}, {-81, 26}, {-84, 30}, {-89, 29}, {-94, 29}, {-97, 26}, {-97, 22}, {-94, 18}, {-90, 21}, {-87, 21}, {-88, 16}, {-83, 9}, {-79, 9}, {-86, 12}, {-92, 14}, {-97, 16}, {-102, 18}, {-105, 20}, {-110, 23}, {-114, 29}, {-117, 33}, {-122, 37}, {-124, 42}, {-124, 47}, {-130, 54}, {-140, 60}, {-152, 60}, {-162, 61}},
      {{-58, 64}, {-52, 60}, {-44, 60}, {-38, 66}, {-32, 68}, {-22, 70}, {-24, 75}, {-42, 77}, {-56, 72}},
      {{-79, 9}, {-75, 11}, {-70, 12}, {-62, 10}, {-55, 6}, {-50, 0}, {-44, -3}, {-35, -8}, {-39, -15}, {-40, -22}, {-48, -26}, {-52, -33}, {-58, -39}, {-62, -41}, {-65, -45}, {-68, -50}, {-70, -54}, {-73, -47}, {-74, -40}, {-72, -32}, {-70, -20}, {-75, -15}, {-80, -5}, {-80, 1}, {-77, 7}},
      {{-9, 37}, {-9, 43}, {-2, 44}, {-1, 46}, {-5, 48}, {0, 49}, {2, 51}, {5, 53}, {8, 54}, {7, 57}, {5, 58}, {5, 61}, {10, 64}, {14, 67}, {20, 70}, {30, 70}, {40, 68}, {55, 68}, {68, 69}, {82, 72}, {102, 74}, {118, 72}, {135, 71}, {152, 70}, {168, 67}, {178, 65}, {169, 60}, {161, 56}, {157, 51}, {147, 54}, {142, 50}, {141, 45}, {138, 39}, {130, 38}, {126, 37}, {122, 38}, {120, 33}, {122, 30}, {118, 25}, {110, 20}, {108, 15}, {106, 9}, {103, 7}, {100, 6}, {98, 10}, {94, 17}, {91, 22}, {87, 21}, {80, 15}, {77, 8}, {73, 16}, {72, 20}, {68, 23}, {62, 25}, {57, 27}, {51, 29}, {48, 30}, {50, 26}, {56, 24}, {59, 22}, {55, 17}, {48, 14}, {43, 12}, {39, 18}, {35, 28}, {36, 36}, {30, 36}, {27, 37}, {23, 36}, {21, 40}, {18, 42}, {13, 45}, {10, 44}, {7, 44}, {3, 43}, {3, 42}, {0, 39}, {-2, 37}, {-6, 36}},
      {{7, 44}, {11, 44}, {14, 45}, {14, 42}, {18, 41}, {18, 40}, {16, 38}, {15, 38}, {15, 40}, {12, 42}, {10, 44}},  // Italy
      {{-5, 50}, {-3, 53}, {-5, 55}, {-3, 58}, {-1, 57}, {0, 54}, {1, 51}, {-1, 50}},
      {{-10, 52}, {-8, 55}, {-6, 55}, {-6, 52}, {-8, 51}},
      {{-6, 35}, {0, 36}, {10, 37}, {11, 34}, {20, 32}, {30, 31}, {34, 27}, {38, 21}, {41, 15}, {43, 12}, {48, 11}, {51, 10}, {47, 4}, {42, -2}, {40, -10}, {38, -20}, {34, -27}, {29, -31}, {23, -34}, {18, -34}, {16, -28}, {13, -20}, {12, -13}, {9, -2}, {9, 4}, {0, 6}, {-8, 5}, {-13, 8}, {-17, 15}, {-16, 22}, {-14, 28}, {-10, 31}},
      {{113, -22}, {114, -29}, {115, -34}, {119, -35}, {125, -33}, {131, -32}, {136, -35}, {139, -37}, {143, -39}, {148, -38}, {151, -34}, {153, -28}, {150, -23}, {146, -19}, {143, -13}, {142, -11}, {140, -17}, {136, -15}, {134, -12}, {130, -12}, {125, -15}, {121, -18}, {117, -20}},
      {{96, 5}, {102, 0}, {106, -6}, {114, -8}, {120, -10}, {128, -8}, {136, -3}, {145, -6}, {150, -10}, {143, -8}, {132, -4}, {120, -2}, {108, 1}, {100, 4}},
      {{44, -12}, {49, -14}, {50, -20}, {46, -25}, {44, -20}},
  };
  for (const auto &one : land) p.shape(lonlat(one), Land);
  for (auto [a, b, thick] : {std::tuple{Dot{130, 31}, Dot{137, 35}, 24.f}, {Dot{137, 35}, Dot{141, 40}, 20.f}, {Dot{141, 40}, Dot{142, 44}, 17.f}, {Dot{168, -46}, Dot{174, -41}, 12.f}, {Dot{174, -41}, Dot{178, -37}, 10.f}})
    p.line(lonlat({a, b}), Land, thick);

  // Where they are, pushed apart where the world is crowded: Montreal, Paris, Rome, Osaka and Tokyo.
  const std::vector<Dot> stops{{293, 306}, {421, 475}, {539, 315}, {607, 209}, {932, 166}, {1015, 245}, {1065, 312}, {1098, 121}, {1590, 450}, {1647, 284}, {1715, 375}, {1813, 293}};
  const std::vector<Ink> colours{Red, Orange, Blue, Blue, Green, Green, Green, Purple, Red, Red, Red};
  std::vector<std::vector<Dot>> segments;
  for (size_t i = 1; i < stops.size(); i++) {
    // One bend, so every run is across, down, or at 45 degrees, and the train turns once on the way.
    const Dot a = stops[i - 1], b = stops[i];
    const float dx = b.x - a.x, dy = b.y - a.y, bend = std::min(std::fabs(dx), std::fabs(dy));
    const Dot mid = std::fabs(dx) > std::fabs(dy) ? Dot{b.x - (dx > 0 ? bend : -bend), a.y} : Dot{a.x, b.y - (dy > 0 ? bend : -bend)};
    segments.push_back({a, mid, b});
  }
  for (size_t i = 0; i < segments.size(); i++) p.line(segments[i], White, 19);
  for (size_t i = 0; i < segments.size(); i++) p.line(segments[i], colours[i], 13);
  static constexpr Dot Names[] = {{-36, 42}, {0, 42}, {-8, 50}, {54, 0}, {0, -70}, {-62, 14}, {40, 28}, {0, -70}, {0, 46}, {-84, 4}, {0, 46}, {0, 46}};
  for (size_t i = 0; i < stops.size(); i++) {
    const Choice &ch = m.choices[i];
    stop(p, stops[i], static_cast<int>(i), ch.soon, 18);
    p.text(ch.label, stops[i].x + Names[i].x, stops[i].y + Names[i].y, static_cast<int>(i) == m.at ? 42 : 34, ch.soon && static_cast<int>(i) != m.at ? Soft : Dark, true, 1);
    c.hit(static_cast<int>(i), stops[i].x - 78 + p.ox, stops[i].y - 58, 156, 136);
  }
  choosing(p, segments, colours, .9f);

  back_word(p, "Menu", Water);
  const Choice &ch = m.here();
  const float x = 80 + (1 - ease_out(m.since_move() / .35f)) * 18;
  p.words(ch.label, x, 860, 92, Dark, Water);
  p.words(ch.soon ? "Not open yet" : ch.detail, x, 972, 36, ch.soon ? Soft : Dark, Water, !ch.soon);
  if (!ch.soon) p.words("Enter  play", 1840, 972, 36, Dark, Water, true, 2);
}

}  // namespace line_map_detail

inline void draw_map(Game &, Menu &m, Canvas &c) {
  line_map_detail::Paper p(c, m);
  m.page == Menu::Cities ? line_map_detail::cities(p) : line_map_detail::new_york(p);
}

}  // namespace menu
