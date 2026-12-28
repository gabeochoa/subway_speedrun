#pragma once
// The plainest look: the black signs of the station itself, hung over the platform while the trains come and go.
namespace signs_look {
using namespace menu;

const Worn signs{Look{.name = "signs", .title = "Station signs", .number = 0, .station = true, .station_sound = .8f, .stiff = 260, .damp = 31,
  .camera = [](Game &g, Menu &m, View &v, Zones &seen) {
    // The same amount as the steps, so the row changes the station behind the menu at once: at None this
    // camera holds still while the trains come and go, and at More it drifts twice as far. Moving the
    // picking still pans it, because that is the player asking.
    const float moves = steps_in_camera_setting;
    const float sway = (std::sin(m.time * .13f) * 1.6f + std::sin(m.time * .041f) * 2.2f) * moves;
    if (g.station && g.station->name == "times_sq")
      stand(g, v, seen, "irt_up", -38 + std::sin(m.time * .07f) * .35f * moves, -18 - std::cos(m.time * .05f) * .5f * moves, 24 + sway + (m.pos - 2.5f) * .55f, -.07f + std::sin(m.time * .09f) * .008f * moves, 1.66f, 84);
    else
      stand(g, v, seen, "bway_up", -48.6f + std::sin(m.time * .07f) * .35f * moves, 164.6f - std::cos(m.time * .05f) * .5f * moves, 342 + sway + (m.pos - 2.5f) * .55f, -.07f + std::sin(m.time * .09f) * .008f * moves, 1.66f, 84);
  },
  .draw = [](Game &g, Menu &m, Canvas &c) {
    const Ink white{244, 244, 242, 255}, soft{178, 180, 178, 255}, distance{126, 128, 126, 255}, black{12, 12, 14, 255}, yellow{252, 204, 10, 255};
    c.shade_across(0, 0, c.w * .62f, c.h, {3, 4, 6, 132}, {3, 4, 6, 0});
    c.shade(0, c.h - 240, c.w, 240, {0, 0, 0, 0}, {0, 0, 0, 105});
    const float in = ease_out(m.since_page() / .45f), x = 88 - (1 - in) * 56;
    // The name of the station, hung from the ceiling.
    sign_box(c, x, 66, 806, 196, true);
    c.rect(x + 34, 92, 738, 6, white);
    c.text("Subway Speedrun", x + 32, 108, 88, white, true, -1.5f);
    // The station's own name and its trains, read from the floor plan.
    c.text(g.floor->trains.empty() ? "" : g.floor->trains[0].stop, x + 36, 205, 34, soft, false);
    std::vector<std::string> letters;
    for (const Berth &b : g.floor->trains)
      for (const Service &v : b.services)
        if (!v.letter.empty() && !std::ranges::contains(letters, v.letter)) letters.push_back(v.letter);
    // In the order every other sign writes them, not the order the plan happens to list tracks in.
    std::ranges::sort(letters, {}, [](const std::string &a) { return std::string_view("1234567LNQRWS").find(a.empty() ? '?' : a[0]); });
    float bx = x + 806 - 40 - static_cast<float>(letters.size()) * 46 + 18;
    for (const std::string &letter : letters) c.bullet(letter, {bx, 224}, 19), bx += 46;
    if (m.page == Menu::Main && c.w >= 1400) {  // the train you are always trying to make, on the page it belongs to
      const float tx = c.w - 88 - 318;
      sign_box(c, tx, 66, 318, 116, true);
      c.rect(tx + 26, 88, 266, 5, white);
      c.text("Next train", tx + 26, 104, 30, soft, false);
      c.text("7:05", tx + 292, 92, 72, white, true, -1, 2);
    }

    const bool list = m.page != Menu::SeedPage;
    const float w = m.page == Menu::Daily ? 850 : m.page == Menu::Main ? 700 : 960;  // every settings page is the wide sign
    if (!list) {
      sign_box(c, x, 310, 806, 356);
      c.rect(x + 34, 338, 738, 6, white);
      c.text("Type a seed", x + 34, 362, 48, soft, false);
      const std::string shown = m.typed.empty() ? "--------" : m.typed;
      c.text(shown, x + 32, 424, 124, m.typed.empty() ? Ink{70, 72, 74, 255} : white, true, 6);
      if (!m.typed.empty()) c.rect(x + 44 + c.wide(m.typed, 124, true, 6), 442, 7, 92, alpha(yellow, .35f + .65f * std::fabs(std::sin(m.time * 2.4f))));
      for (int i = 0; i < 2; i++) {
        const float y = 700 + i * 88.f, close_by = clamp01(1 - std::fabs(m.pos - static_cast<float>(i)));
        sign_box(c, x, y, 430, 76);
        if (close_by > 0) c.rect(x, y, 430, 76, alpha(white, close_by));
        c.text(m.choices[static_cast<size_t>(i)].label, x + 34, y + 14, 44, mix(white, black, close_by));
        c.hit(i, x, y, 430, 76);
      }
    } else {
      const int showing = m.page == Menu::Main ? 7 : 10;  // the settings fit whole, Back and all
      const float row = m.page == Menu::Main ? 86 : 54, top = m.page == Menu::Main ? 342.f : 368.f, first = m.scroll(showing);
      auto height_of = [&](size_t i) { return m.choices[i].kind == Choice::ModeRow ? 93.f : row; };  // circles get their room, and a gap before Practice
      auto offset_of = [&](float at) {
        float out = 0;
        for (size_t i = 0; i < m.choices.size(); i++) out += height_of(i) * std::clamp(at - static_cast<float>(i), 0.f, 1.f);
        return out;
      };
      const float tall = offset_of(std::min(static_cast<float>(showing), static_cast<float>(m.choices.size())) + first) - offset_of(first);
      if (m.page != Menu::Main) {
        sign_box(c, x, top - 82, w, 70);
        c.text(m.title(), x + 34, top - 70, 42, white);
        if (m.page == Menu::Daily) c.text(daily::countdown(), x + w - 34, top - 78, 54, daily::seconds_left() <= 600 ? Ink{226, 62, 48, 255} : white, true, 0, 2);
      }
      sign_box(c, x, top, w, tall);
      c.clip(x, top, w, tall);
      if (m.here().kind != Choice::ModeRow) c.rect(x, top + offset_of(m.pos) - offset_of(first), w, height_of(static_cast<size_t>(std::clamp(m.at, 0, static_cast<int>(m.choices.size()) - 1))), white);  // no white behind circles
      for (size_t i = 0; i < m.choices.size(); i++) {
        const Choice &ch = m.choices[i];
        const float row = height_of(i), y = top + offset_of(static_cast<float>(i)) - offset_of(first), close_by = clamp01(1.15f - std::fabs(m.pos - static_cast<float>(i)) * 1.7f);
        if (y + row < top || y > top + tall) continue;
        if (i) c.rect(x + 30, y, w - 60, 2, {128, 128, 128, 58});
        const Ink ink = mix(white, black, close_by), dim = mix(distance, {84, 84, 86, 255}, close_by);
        float label_x = x + 38;
        if (ch.kind == Choice::TripRow) {
          const Ink medal = ch.medal == "Gold" || ch.medal == "Top time" ? Ink{246, 190, 40, 255} : ch.medal == "Silver" ? Ink{186, 196, 204, 255} : ch.medal == "Bronze" ? Ink{196, 116, 60, 255} : Ink{90, 90, 92, 255};
          c.circle({label_x + 13, y + row / 2}, 13, medal), c.circle({label_x + 13, y + row / 2}, 7, alpha(Ink{255, 255, 255, 255}, .35f));
          label_x += 48;
        }
        if (ch.kind == Choice::ModeRow) {
          const auto every = modes::modifiers();
          const bool daily_picked = m.here().kind == Choice::Today;
          float cx = x + 62;
          for (size_t k = 0; k < every.size(); k++, cx += 56) {
            const float snap = close_by > .5f && static_cast<int>(k) == m.modifier_at ? 1 + .18f * std::max(0.f, 1 - (m.time - m.picked) * 6) : 1;
            if (close_by > .5f && static_cast<int>(k) == m.modifier_at) c.ring({cx, y + 40}, 24, 27, white);
            Hud::modifier_icon(every[k]->id, cx * c.u, c.Y(y + 40), 22 * snap * c.u, every[k]->color, !daily_picked && modes::on(*every[k]));
          }
          // The row names the circle you are on, or the ones that are lit. Naming the
          // first circle beside three dark ones read as the mode you were about to play.
          std::string named;
          if (m.at == static_cast<int>(i) && !every.empty()) named = every[static_cast<size_t>(std::clamp(m.modifier_at, 0, static_cast<int>(every.size()) - 1))]->label;
          else if (!daily_picked)
            for (const modes::Mode *one : every)
              if (modes::on(*one)) named += (named.empty() ? "" : " + ") + one->label;
          c.text(named, cx + 8, y + 20, c.fits(named, 36, x + w - cx - 40), white, true, -.5f);
          c.hit(static_cast<int>(i), x, y, w, row);
          continue;
        }
        // Room for what the row actually says on the right, arrows and all. A long amount must not sit on its label.
        const float size = c.fits(ch.label, m.page == Menu::Main ? 52 : 42, w - (label_x - x) - std::max(270.f, ch.turns() ? c.wide(ch.value, 38) + 140 : 0.f));
        c.text(ch.label, label_x, y + row / 2 - size * .58f, size, ink, true, -.5f);
        if (!ch.station.empty()) c.text(ch.station, label_x + c.wide(ch.label, size, true, -.5f) + 20, y + row / 2 - 15, 27, dim, false);
        if (ch.turns()) {
          const float vx = x + w - 64;
          c.shape({{vx - c.wide(ch.value, 38) - 34, y + row / 2}, {vx - c.wide(ch.value, 38) - 18, y + row / 2 - 11}, {vx - c.wide(ch.value, 38) - 18, y + row / 2 + 11}}, dim);
          c.shape({{vx + 22, y + row / 2}, {vx + 6, y + row / 2 - 11}, {vx + 6, y + row / 2 + 11}}, dim);
          c.text(ch.value, vx, y + row / 2 - 22, 38, ink, true, 0, 2);
        } else if (ch.kind == Choice::Today) c.text(daily::countdown(), x + w - 38, y + row / 2 - 26, 44, daily::seconds_left() <= 600 ? Ink{226, 62, 48, 255} : ink, true, 0, 2);
        else if (!ch.value.empty()) c.text(ch.value, x + w - 38, y + row / 2 - 19, ch.kind == Choice::TripRow ? 42 : 32, ch.kind == Choice::TripRow ? ink : dim, ch.kind == Choice::TripRow, 0, 2);
        if (ch.kind == Choice::TripRow) c.text(ch.medal, x + w - 190, y + row / 2 - 16, 28, dim, false, 0, 2);
        c.hit(static_cast<int>(i), x, y, w, row);
      }
      c.unclip();
      if (static_cast<int>(m.choices.size()) > showing) {
        const float track = tall - 30, thumb = track * static_cast<float>(showing) / static_cast<float>(m.choices.size());
        c.rounded(x + w + 14, top + 15, 7, track, 3, {255, 255, 255, 54});
        c.rounded(x + w + 14, top + 15 + (track - thumb) * first / std::max(1.f, static_cast<float>(m.choices.size() - showing)), 7, thumb, 3, {255, 255, 255, 190});
      }
    }
    const bool pad = controls::last == afterhours::input::Device::Gamepad;
    c.text(pad ? (m.page == Menu::SeedPage ? "A starts it      B goes back" : m.page == Menu::Main && !m.held ? "Up and down choose      A picks      B closes" : m.page == Menu::Main ? "Up and down choose      A picks      B back to the trip" : "Up and down choose      A picks      B goes back") : (m.page == Menu::SeedPage ? "Enter starts it      Esc goes back" : m.page == Menu::Main && !m.held ? "Up and down choose      Enter picks      Esc closes" : m.page == Menu::Main ? "Up and down choose      Enter picks      Esc back to the trip" : "Up and down choose      Enter picks      Esc goes back"), 92, c.h - 62, 28, {214, 216, 214, 210}, false);
    c.vignette(66, 220);
  }}};

}  // namespace signs_look
