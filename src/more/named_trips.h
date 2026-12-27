#pragma once
// Twenty-five trips with names, so rivals have the same thing to aim at. Every one was played by
// the computer before it made the page, and they run from a short walk to across everything.

namespace named_trips {

struct One { const char *seed, *name, *way; float best; const char *a, *b; };
static constexpr One TRIPS[] = {
    {"34", "In at 16th", "street to downtown Broadway", 13.3f, "", "Q"}, {"48", "Off the L", "the first trip, onto a downtown W", 18.2f, "L", "W"},
    {"6", "The L to the express", "westbound L, downtown express", 17.8f, "L", "N"}, {"38", "Broadway both ways", "uptown express to downtown", 18.7f, "N", "N"},
    {"4", "Lexington turned around", "downtown express, uptown local", 18.8f, "4", "6"}, {"18", "The local reversal", "Lexington locals, both ways", 19.4f, "6", "6"},
    {"5", "Wrong Broadway", "the W to the uptown local", 19.1f, "W", "R"}, {"10", "Express to express", "Broadway, downtown to uptown", 19.7f, "N", "N"},
    {"LOOP", "The loop", "Lexington expresses around", 19.3f, "4", "4"}, {"24", "Out at Fourth", "Lexington local to the street", 20.8f, "6", ""},
    {"90", "Sixteenth Street", "Broadway local, up and out", 21.1f, "R", ""}, {"UNION", "In from the park", "street to the uptown express", 21.1f, "", "N"},
    {"3", "The park stairs", "Broadway local to the park", 22.2f, "R", ""}, {"28", "The L and out", "westbound L to the west stairs", 23.0f, "L", ""},
    {"36", "Southeast corner", "Lexington local to the street", 24.8f, "6", ""}, {"2", "Down from the southeast", "street to the Lexington local", 28.1f, "", "6"},
    {"50", "The long L change", "eastbound L, Lexington local", 28.9f, "L", "6"}, {"11", "Park by Lexington", "downtown local to the park", 33.4f, "6", ""},
    {"40", "Broadway to the west", "express to the west stairs", 32.4f, "N", ""}, {"37", "L to Lexington", "westbound L, uptown express", 34.8f, "L", "4"},
    {"30", "The west way out", "the L, all the way west", 35.6f, "L", ""}, {"80", "Southwest stairs", "Broadway express to the street", 36.7f, "N", ""},
    {"26", "Across the mezzanine", "Broadway local to Lexington", 41.4f, "R", "6"}, {"8", "The long way out", "Lexington to 15th and Union Sq", 45.5f, "6", ""},
    {"17", "Across everything", "west stairs to uptown Lexington", 63.6f, "", "6"},
};
bool open = false;
int picked = 0;
std::map<std::string, int> medals;
bool loaded = false;
std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "named.txt"; }

inline Idea idea{{
    .name = "named_trips",
    .about = "G opens twenty-five trips with names",
    .step =
        [](Game &g) {
          if (!loaded) {
            loaded = true;
            std::ifstream f(shelf());
            for (std::string s; f >> s;) f >> medals[s];
          }
          if (g.trip.state == Trip::MADE_IT && g.counts() && g.trip.perfect > 0 && medals[g.options.seed.name] < g.trip.medal()) {
            medals[g.options.seed.name] = g.trip.medal();
            std::error_code failed;
            std::filesystem::create_directories(shelf().parent_path(), failed);
            std::ofstream f(shelf());
            for (const auto &[s, m] : medals) f << s << ' ' << m << '\n';
          }
        },
    .keys =
        [](Game &g) {
          if (graphics::is_key_pressed(raylib::KEY_G)) open = !open;
          if (!open) return;
          if (graphics::is_key_pressed(raylib::KEY_DOWN)) picked = std::min(24, picked + 1);
          if (graphics::is_key_pressed(raylib::KEY_UP)) picked = std::max(0, picked - 1);
          if (graphics::is_key_pressed(raylib::KEY_ENTER)) open = false, g.options.seed = Seed(TRIPS[picked].seed), g.people(g.options.people);
        },
    .hud =
        [](Game &, Hud &h, float w, float high) {
          if (!open) return;
          const float x = w / 2 - 470, y = 48;
          h.box(x, y, 940, high - 96, {10, 10, 11, 250}), h.box(x, y + 8, 940, 4, Hud::CHALK);
          h.write(h.bold, "Named trips", x + 36, y + 26, 54, Hud::CHALK);
          h.write(h.plain, "arrows pick    Enter plays it    G closes", x + 38, y + 94, 27, Hud::FAR);
          static constexpr raylib::Color COLOR[] = {{70, 70, 68, 255}, {196, 116, 60, 255}, {186, 196, 204, 255}, {246, 190, 40, 255}, {28, 160, 98, 255}};
          for (int i = 0; i < 25; i++) {
            const float ry = y + 146 + static_cast<float>(i) * 34;
            if (i == picked) h.box(x + 20, ry - 3, 900, 34, Hud::CHALK);
            const raylib::Color ink = i == picked ? raylib::Color{13, 13, 14, 255} : Hud::CHALK, soft = i == picked ? raylib::Color{60, 60, 58, 255} : Hud::FAR;
            auto bullet = [&](const char *letter, float bx) { if (*letter) h.bullet({letter, std::string("L") == letter ? "#A7A9AC" : letter[0] >= '0' && letter[0] <= '9' ? "#00933C" : "#FCCC0A", "", letter[0] >= '0' && letter[0] <= '9' ? "#FFFFFF" : "#000000", "", ""}, bx, ry + 13, 13); else h.box(bx - 13, ry + 2, 26, 22, {200, 30, 30, 255}); };
            bullet(TRIPS[i].a, x + 52), bullet(TRIPS[i].b, x + 88);
            h.write(h.bold, TRIPS[i].name, x + 118, ry, 27, ink);
            h.write(h.plain, TRIPS[i].way, x + 380, ry + 2, 24, soft);
            h.write(h.plain, std::format("{:.0f}s", TRIPS[i].best), x + 800, ry + 2, 24, soft);
            h.box(x + 872, ry + 3, 18, 18, COLOR[medals[TRIPS[i].seed]]);
          }
        },
}};

}  // namespace named_trips
