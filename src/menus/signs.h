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
    const bool main = m.page == Menu::Main;
    const float w = main ? 760.f : m.page == Menu::Daily || m.page == Menu::Controls ? 980.f : 900.f;
    std::vector<std::string> letters;
    for (const Berth &b : g.floor->trains)
      for (const Service &v : b.services)
        if (!v.letter.empty() && !std::ranges::contains(letters, v.letter)) letters.push_back(v.letter);
    std::ranges::sort(letters, {}, [](const std::string &a) { return std::string_view("1234567LNQRWS").find(a.empty() ? '?' : a[0]); });
    if (main) {
      // The game and the station, once, on the page that introduces them.
      sign_box(c, x, 66, 806, 196, true);
      c.rect(x + 34, 92, 738, 6, white);
      c.text("Subway Speedrun", x + 32, 108, 88, white, true, -1.5f);
      c.text(g.floor->trains.empty() ? "" : g.floor->trains[0].stop, x + 36, 205, 34, soft, false);
      float bx = x + 806 - 40 - static_cast<float>(letters.size()) * 46 + 18;
      for (const std::string &letter : letters) c.bullet(letter, {bx, 224}, 19), bx += 46;
      if (c.w >= 1400) {
        const float tx = c.w - 88 - 318;
        sign_box(c, tx, 66, 318, 116, true);
        c.rect(tx + 26, 88, 266, 5, white);
        c.text("Next train", tx + 26, 104, 30, soft, false);
        c.text("7:05", tx + 292, 92, 72, white, true, -1, 2);
      }
    } else {
      // Inside, the page itself is the biggest thing. The game doesn't introduce itself again.
      sign_box(c, x, 50, w, 124, true);
      c.rect(x + 34, 74, w - 68, 6, white);
      c.text(m.title(), x + 32, 92, c.fits(m.title(), 68, w - 64), white, true, -1.2f);
      if (m.page == Menu::Daily) c.text(daily::countdown() + " left", x + w - 34, 116, 34, daily::seconds_left() <= 600 ? Ink{226, 62, 48, 255} : distance, false, 0, 2);
    }

    if (m.page == Menu::SeedPage) {
      sign_box(c, x, 210, w, 280);
      c.text("Letters and numbers, up to 8", x + 36, 262, 30, distance, false);
      const std::string shown = m.typed.empty() ? "--------" : m.typed;
      c.text(shown, x + 32, 316, 124, m.typed.empty() ? Ink{70, 72, 74, 255} : white, true, 6);
      if (!m.typed.empty()) c.rect(x + 44 + c.wide(m.typed, 124, true, 6), 334, 7, 92, alpha(yellow, .35f + .65f * std::fabs(std::sin(m.time * 2.4f))));
      for (int i = 0; i < 2; i++) {
        const float y = 524 + i * 92.f, tall = i ? 64.f : 88.f, wide = i ? 300.f : 470.f, close_by = clamp01(1 - std::fabs(m.pos - static_cast<float>(i)));
        sign_box(c, x, y, wide, tall);
        if (close_by > 0) c.rect(x, y, wide, tall, alpha(white, close_by));
        c.text(m.choices[static_cast<size_t>(i)].label, x + 34, y + tall / 2 - (i ? 20 : 28), i ? 42 : 52, mix(i ? distance : white, black, close_by));
        c.hit(i, x, y, wide, tall);
      }
    } else {
      const float top = main ? 310.f : 202.f;
      // One usual thing, big and first. The rest stand in groups, and Back is quiet at the end.
      auto primary = [&](size_t i) { return i == 0 && (main || m.page == Menu::PlayPage); };
      auto row_h = [&](size_t i) { return primary(i) ? 100.f : main ? 86.f : m.page == Menu::Daily ? 72.f : 60.f; };
      auto lead = [&](size_t i) { return !m.choices[i].section.empty() ? 44.f : m.choices[i].kind == Choice::Back && i ? 8.f : 0.f; };
      auto height_of = [&](size_t i) { return lead(i) + row_h(i); };
      auto offset_of = [&](float at) {
        float out = 0;
        for (size_t i = 0; i < m.choices.size(); i++) out += height_of(i) * std::clamp(at - static_cast<float>(i), 0.f, 1.f);
        return out;
      };
      const float total = offset_of(static_cast<float>(m.choices.size())), tall = std::min(total, c.h - top - 88);
      const size_t here = static_cast<size_t>(std::clamp(m.at, 0, static_cast<int>(m.choices.size()) - 1));
      const float first = std::clamp(offset_of(m.pos) + height_of(here) / 2 - tall / 2, 0.f, std::max(0.f, total - tall));
      sign_box(c, x, top, w, tall);
      c.clip(x, top, w, tall);
      c.rect(x, top + offset_of(m.pos) + lead(here) - first, w, row_h(here), white);
      const float value_x = x + (m.page == Menu::Controls ? 600.f : m.page == Menu::Daily ? 690.f : 540.f);
      for (size_t i = 0; i < m.choices.size(); i++) {
        const Choice &ch = m.choices[i];
        const float y0 = top + offset_of(static_cast<float>(i)) - first, y = y0 + lead(i), row = row_h(i), close_by = clamp01(1.15f - std::fabs(m.pos - static_cast<float>(i)) * 1.7f);
        if (y0 + height_of(i) < top || y0 > top + tall) continue;
        if (!ch.section.empty()) {
          if (i) c.rect(x + 34, y0 + 8, w - 68, 2, {128, 128, 128, 70});
          c.text(ch.section, x + 36, y0 + 16, 32, soft, false, 1.2f);
        } else if (i && !primary(i)) c.rect(x + 34, y, w - 68, 1, {128, 128, 128, 42});
        const bool quiet = ch.kind == Choice::Back || ch.kind == Choice::Quit;
        const Ink ink = mix(quiet ? distance : white, black, close_by), dim = mix(distance, {84, 84, 86, 255}, close_by);
        float label_x = x + 36;
        if (ch.kind == Choice::ModeRow) {
          const auto every = modes::modifiers();
          const modes::Mode &mode = *every[static_cast<size_t>(std::clamp(ch.index, 0, static_cast<int>(every.size()) - 1))];
          Hud::modifier_icon(mode.id, (label_x + 20) * c.u, c.Y(y + row / 2), 23 * c.u, mode.color, modes::on(mode));
          label_x += 62;
        }
        const float size = c.fits(ch.label, primary(i) ? 56 : main ? 52 : 42, (ch.value.empty() && ch.kind != Choice::Today ? w - 90 : value_x - label_x - 18) - (ch.station.empty() ? 0.f : 150.f));
        c.text(ch.label, label_x, y + row / 2 - size * .58f, size, ink, true, -.5f);
        if (!ch.station.empty()) c.text(ch.station, label_x + c.wide(ch.label, size, true, -.5f) + 18, y + row / 2 - 16, 30, dim, false);
        if (ch.kind == Choice::Today) c.text(daily::countdown() + " left", value_x, y + row / 2 - 18, 34, daily::seconds_left() <= 600 ? Ink{226, 62, 48, 255} : dim, false);
        else if (!ch.value.empty()) {
          // The value sits in one column next to the names. A switch looks like one, and
          // a row nobody changed stays quiet.
          const bool changed = ch.changed || close_by > .5f;
          const Ink value_ink = changed ? ink : dim;
          float at = value_x;
          if (ch.value == "On" || ch.value == "Off") {
            const bool on = ch.value == "On";
            c.rounded(at, y + row / 2 - 14, 54, 28, 14, on && ch.changed ? mix(Ink{28, 160, 98, 255}, Ink{18, 110, 68, 255}, close_by) : on ? mix(Ink{96, 98, 96, 255}, Ink{130, 132, 130, 255}, close_by) : mix(Ink{62, 62, 64, 255}, Ink{170, 170, 166, 255}, close_by));
            c.circle({at + (on ? 40.f : 14.f), y + row / 2}, 10, white);
            at += 70;
          }
          const float vs = c.fits(ch.value, 38, x + w - at - 56);
          if (ch.turns() && close_by > .5f) {
            c.shape({{value_x - 26, y + row / 2}, {value_x - 12, y + row / 2 - 10}, {value_x - 12, y + row / 2 + 10}}, dim);
            c.shape({{at + c.wide(ch.value, vs) + 26, y + row / 2}, {at + c.wide(ch.value, vs) + 12, y + row / 2 - 10}, {at + c.wide(ch.value, vs) + 12, y + row / 2 + 10}}, dim);
          }
          c.text(ch.value, at, y + row / 2 - vs * .58f, vs, value_ink, changed);
        } else if (!quiet && !primary(i) && ch.kind != Choice::None)
          c.shape({{x + w - 38, y + row / 2}, {x + w - 52, y + row / 2 - 11}, {x + w - 52, y + row / 2 + 11}}, dim);
        if (y >= top && y + row <= top + tall) c.hit(static_cast<int>(i), x, y, w, row);
      }
      c.unclip();
      if (total > tall) {
        const float track = tall - 30, thumb = track * tall / total;
        c.rounded(x + w + 14, top + 15, 7, track, 3, {255, 255, 255, 54});
        c.rounded(x + w + 14, top + 15 + (track - thumb) * first / std::max(1.f, total - tall), 7, thumb, 3, {255, 255, 255, 190});
      }
    }
    const bool pad = controls::last == afterhours::input::Device::Gamepad;
    c.text(pad ? (m.page == Menu::SeedPage ? "A starts it      B goes back" : m.page == Menu::Main && !m.held ? "Up and down choose      A picks      B closes" : m.page == Menu::Main ? "Up and down choose      A picks      B back to the trip" : "Up and down choose      A picks      B goes back") : (m.page == Menu::SeedPage ? "Enter starts it      Esc goes back" : m.page == Menu::Main && !m.held ? "Up and down choose      Enter picks      Esc closes" : m.page == Menu::Main ? "Up and down choose      Enter picks      Esc back to the trip" : "Up and down choose      Enter picks      Esc goes back"), 92, c.h - 62, 30, {214, 216, 214, 210}, false);
    c.vignette(66, 220);
  }}};

}  // namespace signs_look
