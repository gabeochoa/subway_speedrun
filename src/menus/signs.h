#pragma once
// The plainest look: the black signs of the station itself, hung over the platform while the trains come and go.
namespace signs_look {
using namespace menu;

const Worn signs{Look{.name = "signs", .title = "Station signs", .number = 0, .station = true, .station_sound = .8f, .stiff = 260, .damp = 31,
  .camera = [](Game &g, Menu &m, View &v, Zones &seen) {
    // The camera holds still while the station carries on behind the menu. It doesn't answer
    // to the row you're on, the page you opened, or the time.
    (void)m;
    if (g.station && g.station->name == "times_sq") stand(g, v, seen, "irt_up", -38, -18, 22.6f, -.07f, 1.66f, 84);
    else stand(g, v, seen, "bway_up", -48.6f, 164.6f, 340.6f, -.07f, 1.66f, 84);
  },
  .draw = [](Game &g, Menu &m, Canvas &c) {
    const Ink white = ink::usable, soft = ink::second, yellow = ink::yellow;
    c.shade_across(0, 0, c.w * .62f, c.h, {3, 4, 6, 132}, {3, 4, 6, 0});
    c.shade(0, c.h - 240, c.w, 240, {0, 0, 0, 0}, {0, 0, 0, 105});
    const float x = 88;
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
      if (m.page == Menu::Daily) c.text(daily::countdown() + " left", x + w - 34, 116, 34, daily::seconds_left() <= 600 ? Ink{226, 62, 48, 255}  : soft, false, 0, 2);
    }

    if (m.page == Menu::SeedPage) {
      sign_box(c, x, 210, w, 280);
      c.text("Letters and numbers, up to 8", x + 36, 262, 30, soft, false);
      const std::string shown = m.typed.empty() ? "--------" : m.typed;
      c.text(shown, x + 32, 316, 124, m.typed.empty() ? ink::unavailable : white, true, 6);
      if (!m.typed.empty()) c.rect(x + 44 + c.wide(m.typed, 124, true, 6), 334, 7, 92, alpha(yellow, .35f + .65f * std::fabs(std::sin(m.time * 2.4f))));
      for (int i = 0; i < 2; i++) {
        const float y = 524 + i * 92.f, tall = i ? 64.f : 88.f, wide = i ? 300.f : 470.f, close_by = clamp01(1 - std::fabs(m.pos - static_cast<float>(i)));
        sign_box(c, x, y, wide, tall);
        if (close_by > 0) c.rect(x, y, wide, tall, alpha(white, close_by));
        c.text(m.choices[static_cast<size_t>(i)].label, x + 34, y + tall / 2 - (i ? 20 : 28), i ? 42 : 52, ink::on_row(i == 0 && m.typed.empty() ? ink::unavailable : white, close_by));
        c.hit(i, x, y, wide, tall);
      }
    } else {
      const float top = main ? 310.f : 202.f;
      // One usual thing, big and first. The rest stand in groups, and Back is quiet at the end.
      auto primary = [&](size_t i) { return i == 0 && (main || m.page == Menu::PlayPage); };
      auto row_h = [&](size_t i) { return m.choices[i].kind == Choice::ModeRow ? 116.f : primary(i) ? 100.f : main ? 86.f : m.page == Menu::Daily ? 72.f : m.page == Menu::Controls || m.page == Menu::PlayPage ? 60.f : 82.f; };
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
      if (m.choices[here].kind != Choice::ModeRow) c.rect(x, top + offset_of(m.pos) + lead(here) - first, w, row_h(here), white);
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
        const Ink row_ink = ink::on_row(white, close_by);
        float label_x = x + 36;
        if (ch.kind == Choice::ModeRow) {
          // The circles are the row. Left and right move along them, Enter lights one or puts it out,
          // and the panel beside the menu says what the picked one means.
          const auto every = modes::modifiers();
          c.text("Harder", label_x, y + row / 2 - 24, 42, white, true, -.5f);
          for (size_t k = 0; k < every.size(); k++) {
            const float cx = x + 285 + static_cast<float>(k) * 118;
            if (static_cast<int>(i) == m.at && static_cast<int>(k) == m.modifier_at) c.ring({cx, y + row / 2}, 46, 54, white);
            Hud::modifier_icon(every[k]->id, cx * c.u, c.Y(y + row / 2), 38 * c.u, every[k]->color, modes::on(*every[k]));
            m.hits.push_back({static_cast<int>(i), cx - 55, y, 110, row, static_cast<int>(k)});
          }
          if (static_cast<int>(i) != m.at) {
            float ny = y + 18;
            for (const modes::Mode *mode : every) if (modes::on(*mode)) c.text(mode->label, x + 625, ny, 34, white, true), ny += 42;
          }
          m.hits.push_back({static_cast<int>(i), x, y, 200, row, -1});
          continue;
        }
        const float size = c.fits(ch.label, primary(i) ? 56 : main ? 52 : 42, (ch.value.empty() && ch.kind != Choice::Today ? w - 90 : value_x - label_x - 18) - (ch.station.empty() ? 0.f : 150.f));
        c.text(ch.label, label_x, y + row / 2 - size * .58f, size, row_ink, true, -.5f);
        if (!ch.station.empty()) c.text(ch.station, label_x + c.wide(ch.label, size, true, -.5f) + 18, y + row / 2 - 16, 30, ink::on_row(soft, close_by), false);
        const Ink readable = ink::on_row(soft, close_by);
        const bool slider = ch.kind == Choice::SettingRow && (ch.id.ends_with("_volume") || ch.id == "setting:volume" || ch.id == "setting:look_speed");
        if (slider) {
          const Setting &one = *Setting::all()[static_cast<size_t>(ch.index)];
          const float sx = x + 420, sw = 300, knob = 28, v = (static_cast<float>(one) - one.low) / (one.high - one.low), kx = sx + v * (sw - knob);
          m.sliders.push_back({static_cast<int>(i), sx, y + row / 2 - 14, sw, 28});
          c.rounded(sx, y + row / 2 - 5, sw, 10, 5, mix(Ink{86, 88, 92, 255}, Ink{190, 190, 190, 255}, close_by));
          c.rounded(sx, y + row / 2 - 5, kx - sx + knob / 2, 10, 5, row_ink);
          c.rect(sx + (one.usual - one.low) / (one.high - one.low) * (sw - knob) + knob / 2 - 2, y + row / 2 - 16, 4, 32, readable);  // 100%, so the usual place can be found again
          c.circle({kx + knob / 2, y + row / 2}, knob / 2, row_ink), c.ring({kx + knob / 2, y + row / 2}, knob / 2 - 2, knob / 2, readable);
          c.text(ch.value, sx + sw + 28, y + row / 2 - 22, 38, row_ink, close_by > .5f);
        } else if (ch.kind == Choice::Today) c.text(daily::countdown() + " left", value_x, y + row / 2 - 18, 34, daily::seconds_left() <= 600 ? ink::alert : readable, false);
        else if (!ch.value.empty()) {
          // One way to show a choice: the word, with its arrows always there and brighter on the picked row.
          const float vs = c.fits(ch.value, 38, x + w - value_x - 90);
          if (ch.turns()) {
            // An arrow is dim only at the end of its range, or when the row does nothing at the moment.
            const bool locked = ch.value == "After you finish" || ch.value == "One trip only";
            const bool left = !locked && ch.value != "Off" && ch.value != "None", right = !locked && ch.value != "On" && ch.value != "More" && ch.value != "By itself";
            c.shape({{value_x - 28, y + row / 2}, {value_x - 12, y + row / 2 - 12}, {value_x - 12, y + row / 2 + 12}}, left ? row_ink : ink::on_row(ink::unavailable, close_by));
            c.shape({{value_x + c.wide(ch.value, vs) + 28, y + row / 2}, {value_x + c.wide(ch.value, vs) + 12, y + row / 2 - 12}, {value_x + c.wide(ch.value, vs) + 12, y + row / 2 + 12}}, right ? row_ink : ink::on_row(ink::unavailable, close_by));
          }
          c.text(ch.value, value_x, y + row / 2 - vs * .58f, vs, row_ink, close_by > .5f);
        }
        if (!ch.turns() && !quiet && !primary(i) && ch.kind != Choice::None && ch.kind != Choice::DailyRow && ch.kind != Choice::ControlRow)
          c.shape({{x + w - 38, y + row / 2}, {x + w - 54, y + row / 2 - 13}, {x + w - 54, y + row / 2 + 13}}, row_ink);
        if (y >= top && y + row <= top + tall) c.hit(static_cast<int>(i), x, y, w, row);
      }
      c.unclip();
      if (total > tall) {
        const float track = tall - 30, thumb = track * tall / total;
        c.rounded(x + w + 14, top + 15, 7, track, 3, {255, 255, 255, 54});
        c.rounded(x + w + 14, top + 15 + (track - thumb) * first / std::max(1.f, total - tall), 7, thumb, 3, {255, 255, 255, 190});
      }
      if (m.page == Menu::PlayPage && m.here().kind == Choice::ModeRow) {
        const auto every = modes::modifiers();
        const modes::Mode &mode = *every[static_cast<size_t>(std::clamp(m.modifier_at, 0, static_cast<int>(every.size()) - 1))];
        const float px = x + w + 36, pw = 680, py = top + 210;
        sign_box(c, px, py, pw, 470, true);
        c.rect(px + 36, py + 34, pw - 72, 6, white);
        Hud::modifier_icon(mode.id, (px + 86) * c.u, c.Y(py + 118), 50 * c.u, mode.color, modes::on(mode));
        c.text(mode.label, px + 162, py + 86, c.fits(mode.label, 58, pw - 198), white, true, -1);
        const std::string about = mode.id == "trip_after_trip" ? "Five trips in the same station, one after another. Catch your train and the next trip starts on the same clock, so you get one total time." : mode.id == "walk_only" ? "Shift does nothing, and nobody else hurries either." : "Every board, plate and arrival clock is blank. You find your train from the tile, the columns and what you remember.";
        std::string line;
        float ly = py + 196;
        for (size_t at_word = 0; at_word <= about.size();) {
          const size_t space = about.find(' ', at_word);
          const std::string word = about.substr(at_word, space == std::string::npos ? std::string::npos : space - at_word);
          if (!line.empty() && c.wide(line + " " + word, 40, false) > pw - 72) c.text(line, px + 36, ly, 40, white, false), ly += 52, line.clear();
          line += (line.empty() ? "" : " ") + word;
          if (space == std::string::npos) break;
          at_word = space + 1;
        }
        if (!line.empty()) c.text(line, px + 36, ly, 40, white, false);
        const std::string button = controls::last == afterhours::input::Device::Gamepad ? "A" : "Enter";
        c.text(modes::on(mode) ? "It's on. " + button + " turns it off." : "It's off. " + button + " turns it on.", px + 36, py + 406, 38, white, true);
      }
    }
    const bool pad = controls::last == afterhours::input::Device::Gamepad;
    { const std::string picked_mode = m.page == Menu::PlayPage && !m.choices.empty() && m.here().kind == Choice::ModeRow ? (modes::on(*modes::modifiers()[static_cast<size_t>(std::clamp(m.modifier_at, 0, static_cast<int>(modes::modifiers().size()) - 1))]) ? "off" : "on") : "";
      const std::string hints = !picked_mode.empty() ? "Left and right choose      " + std::string(pad ? "A" : "Enter") + " turns it " + picked_mode + "      " + (pad ? "B" : "Esc") + " goes back" : pad ? (m.page == Menu::SeedPage ? "A starts it      B goes back" : m.page == Menu::Main && !m.held ? "Up and down choose      A picks      B closes" : m.page == Menu::Main ? "Up and down choose      A picks      B back to the trip" : "Up and down choose      A picks      B goes back") : (m.page == Menu::SeedPage ? "Enter starts it      Esc goes back" : m.page == Menu::Main && !m.held ? "Up and down choose      Enter picks      Esc closes" : m.page == Menu::Main ? "Up and down choose      Enter picks      Esc back to the trip" : "Up and down choose      Enter picks      Esc goes back"); c.rect(76, c.h - 78, c.wide(hints, 30, false) + 32, 58, {8, 8, 10, 225}); c.text(hints, 92, c.h - 62, 30, white, false); }
    c.vignette(66, 220);
  }}};

}  // namespace signs_look
