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
    else if (g.station && g.station->name == "fulton_st") stand(g, v, seen, "ac", -62, 1.8f, 88, -.07f, 1.66f, 84);  // the A C island, east along the stairs to everywhere else
    else stand(g, v, seen, "bway_up", -48.6f, 164.6f, 340.6f, -.07f, 1.66f, 84);
  },
  .draw = [](Game &g, Menu &m, Canvas &c) {
    const Ink white = ink::usable, soft = ink::second;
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
      c.text("Subway Speedrun", x + 32, 108, 68, white, true, -1.5f);
      c.text(g.floor->trains.empty() ? "" : g.floor->trains[0].stop, x + 36, 205, 30, soft, false);
      float bx = x + 806 - 40 - static_cast<float>(letters.size()) * 46 + 18;
      for (const std::string &letter : letters) c.bullet(letter, {bx, 224}, 19), bx += 46;
    } else {
      // Inside, the page itself is the biggest thing. The game doesn't introduce itself again.
      sign_box(c, x, 50, w, 124, true);
      c.rect(x + 34, 74, w - 68, 6, white);
      c.text(m.title(), x + 32, 92, c.fits(m.title(), 68, w - 64), white, true, -1.2f);
      if (m.page == Menu::Daily) c.text(daily::countdown() + " left", x + w - 34, 116, 30, daily::seconds_left() <= 600 ? Ink{226, 62, 48, 255}  : soft, false, 0, 2);
    }

    if (m.page == Menu::SeedPage) {
      sign_box(c, x, 210, w, 280);
      c.text("Letters and numbers, up to 8", x + 36, 262, 30, soft, false);
      const std::string shown = m.typed.empty() ? "--------" : m.typed;
      c.text(shown, x + 32, 316, 124, m.typed.empty() ? ink::unavailable : white, true, 6);
      if (!m.typed.empty()) c.rect(x + 44 + c.wide(m.typed, 124, true, 6), 334, 7, 92, alpha(white, .35f + .65f * std::fabs(std::sin(m.time * 2.4f))));
      for (int i = 0; i < 2; i++) {
        const float y = 524 + i * 92.f, tall = i ? 64.f : 88.f, wide = i ? 300.f : 470.f, close_by = clamp01(1 - std::fabs(m.pos - static_cast<float>(i)));
        sign_box(c, x, y, wide, tall);
        if (close_by > 0) c.rect(x, y, wide, tall, alpha(white, close_by));
        c.text(m.choices[static_cast<size_t>(i)].label, x + 34, y + tall / 2 - (i ? 18 : 25), i ? 30 : 42, ink::on_row(i == 0 && m.typed.empty() ? ink::unavailable : white, close_by));
        c.hit(i, x, y, wide, tall);
      }
    } else {
      const float top = main ? 310.f : 202.f;
      // One usual thing, big and first. The rest stand in groups, and Back is quiet at the end.
      auto primary = [&](size_t i) { return i == 0 && (main || m.page == Menu::PlayPage); };
      auto row_h = [&](size_t i) { return m.choices[i].kind == Choice::ModeRow ? 330.f : m.choices[i].kind == Choice::Today ? 112.f : primary(i) ? 100.f : main ? 86.f : m.page == Menu::Daily ? 72.f : m.page == Menu::Controls ? 60.f : 82.f; };
      auto lead = [&](size_t i) { return !m.choices[i].section.empty() ? (m.page == Menu::Controls ? 76.f : 44.f) : m.choices[i].kind == Choice::GoPlan ? 82.f : m.choices[i].kind == Choice::Back && i ? 8.f : 0.f; };  // an empty row keeps planning apart from today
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
      if (!(m.choices[here].kind == Choice::ModeRow && m.modifiers_open)) c.rect(x, top + offset_of(m.pos) + lead(here) - first, w, row_h(here), white);
      float tooltip_y = -1;
      const float value_x = x + (m.page == Menu::Controls ? 600.f : m.page == Menu::Daily ? 690.f : 500.f);
      for (size_t i = 0; i < m.choices.size(); i++) {
        const Choice &ch = m.choices[i];
        const float y0 = top + offset_of(static_cast<float>(i)) - first, y = y0 + lead(i), row = row_h(i), close_by = clamp01(1.15f - std::fabs(m.pos - static_cast<float>(i)) * 1.7f);
        if (y0 + height_of(i) < top || y0 > top + tall) continue;
        if (!ch.section.empty()) {
          if (i) c.rect(x + 34, y0 + 8, w - 68, 2, {128, 128, 128, 70});
          c.text(ch.section, x + 36, y0 + (m.page == Menu::Controls ? 24 : 16), m.page == Menu::Controls ? 42 : 30, soft, m.page == Menu::Controls, 1.2f);
        } else if (i && !primary(i)) c.rect(x + 34, y, w - 68, 1, {128, 128, 128, 42});
        const bool quiet = ch.kind == Choice::Back || ch.kind == Choice::Quit;
        const Ink row_ink = ink::on_row(white, close_by);
        float label_x = x + 36;
        if (ch.kind == Choice::ModeRow) {
          const auto every = all_modifiers();
          c.text("Modifiers", label_x, y + 10, 42, m.modifiers_open ? white : row_ink, true, -.5f);
          float lit_x = label_x + c.wide("Modifiers", 42, true, -.5f) + 36;
          for (const Modifier &mode : every) if (modifier_on(mode)) Hud::modifier_icon(mode.id, lit_x * c.u, c.Y(y + 32), 17 * c.u, mode.color, true), lit_x += 42;
                    if (!m.modifiers_open) {
            if (y >= top && y + row <= top + tall) c.hit(static_cast<int>(i), x, y, w, row);
            continue;
          }
          c.text("Time of day", x + 36, y + 66, 30, soft, false);
          c.text("Weather", x + 360, y + 66, 30, soft, false);
          c.rounded(x + 28, y + 104, 285, 82, 41, {38, 38, 42, 255});
          c.rounded(x + 352, y + 104, 193, 82, 41, {38, 38, 42, 255});
          c.text("Any of these", x + 36, y + 202, 30, soft, false);
          for (size_t k = 0; k < every.size(); k++) {
            const float cx = k < 3 ? x + 76 + k * 92 : k < 5 ? x + 400 + (k - 3) * 92 : x + 76 + (k - 5) * 92, cy = y + (k < 5 ? 145 : 276);
            Hud::modifier_icon(every[k].id, cx * c.u, c.Y(cy), 32 * c.u, every[k].color, modifier_on(every[k]));
            if (static_cast<int>(i) == m.at && static_cast<int>(k) == m.modifier_at) c.ring({cx, cy}, 32, 38, white);
            m.hits.push_back({static_cast<int>(i), cx - 46, cy - 42, 92, 84, static_cast<int>(k)});
          }
          if (static_cast<int>(i) == m.at) tooltip_y = y;
          continue;
        }
        if (ch.kind == Choice::Today) {
          c.text(ch.label, label_x, y + 12, 42, row_ink, true, -.5f);
          c.text(daily::countdown() + " left", x + w - 36, y + 12, 42, row_ink, true, 0, 2);
          const char *called = ch.station == "times_sq" ? "Times Sq-42 St" : ch.station == "fulton_st" ? "Fulton St" : "14 St-Union Sq";
          c.text(called, label_x, y + 66, 30, ink::on_row(soft, close_by), false);
          float bx = label_x + c.wide(called, 30, false) + 34;
          for (const char *letter : (ch.station == "times_sq" ? std::vector<const char *>{"1","2","3","7","N","Q","R","W","S"} : ch.station == "fulton_st" ? std::vector<const char *>{"A","C","J","Z","2","3","4","5"} : std::vector<const char *>{"4","5","6","L","N","Q","R","W"})) c.bullet(letter, {bx, y + 82}, 15), bx += 38;
          if (y >= top && y + row <= top + tall) c.hit(static_cast<int>(i), x, y, w, row);
          continue;
        }
        if (m.page == Menu::Controls && ch.kind == Choice::ControlRow) label_x += 36;
        const float size = c.fits(ch.label, ch.kind == Choice::Back || (m.page == Menu::Controls && ch.kind == Choice::ControlRow) ? 30 : 42, (ch.value.empty() && ch.kind != Choice::Today ? w - 90 : value_x - label_x - 18) - (ch.station.empty() ? 0.f : 150.f));
        c.text(ch.label, label_x, y + row / 2 - size * .58f, size, row_ink, true, -.5f);
        if (!ch.station.empty()) c.text(ch.station, label_x + c.wide(ch.label, size, true, -.5f) + 18, y + row / 2 - 16, 30, ink::on_row(soft, close_by), false);
        const Ink readable = ink::on_row(soft, close_by);
        const bool slider = ch.kind == Choice::SettingRow && (ch.id.ends_with("_volume") || ch.id == "setting:volume" || ch.id == "setting:look_speed" || ch.id == "setting:fov");
        if (slider) {
          const Setting &one = *Setting::all()[static_cast<size_t>(ch.index)];
          const float sx = x + 420, sw = 300, knob = 28, v = (static_cast<float>(one) - one.low) / (one.high - one.low), kx = sx + v * (sw - knob);
          m.sliders.push_back({static_cast<int>(i), sx, y + row / 2 - 14, sw, 28});
          c.rounded(sx, y + row / 2 - 5, sw, 10, 5, mix(Ink{86, 88, 92, 255}, Ink{190, 190, 190, 255}, close_by));
          c.rounded(sx, y + row / 2 - 5, kx - sx + knob / 2, 10, 5, row_ink);
          c.rect(sx + (one.usual - one.low) / (one.high - one.low) * (sw - knob) + knob / 2 - 2, y + row / 2 - 16, 4, 32, readable);  // 100%, so the usual place can be found again
          c.circle({kx + knob / 2, y + row / 2}, knob / 2, row_ink), c.ring({kx + knob / 2, y + row / 2}, knob / 2 - 2, knob / 2, readable);
          c.text(ch.value, sx + sw + 28, y + row / 2 - 22, 42, row_ink, true);
        }
        else if (!ch.value.empty()) {
          // One way to show a choice: the word, with its arrows always there and brighter on the picked row.
          const float vs = c.fits(ch.value, 42, x + w - value_x - 90);
          if (ch.turns()) {
            // An arrow is dim only at the end of its range, or when the row does nothing at the moment.
            const bool locked = ch.value == "After you finish" || ch.value == "One trip only";
            const bool left = !locked && ch.value != "Off" && ch.value != "None", right = !locked && ch.value != "On" && ch.value != "More" && ch.value != "By itself";
            c.shape({{value_x - 28, y + row / 2}, {value_x - 12, y + row / 2 - 12}, {value_x - 12, y + row / 2 + 12}}, left ? row_ink : ink::unavailable);
            c.shape({{value_x + c.wide(ch.value, vs) + 28, y + row / 2}, {value_x + c.wide(ch.value, vs) + 12, y + row / 2 - 12}, {value_x + c.wide(ch.value, vs) + 12, y + row / 2 + 12}}, right ? row_ink : ink::unavailable);
          }
          c.text(ch.value, value_x, y + row / 2 - vs * .58f, vs, row_ink, true);
        }
        if (!ch.turns() && !quiet && !primary(i) && ch.kind != Choice::None && ch.kind != Choice::DailyRow && ch.kind != Choice::ControlRow && ch.kind != Choice::Play)
          c.shape({{x + w - 38, y + row / 2}, {x + w - 54, y + row / 2 - 13}, {x + w - 54, y + row / 2 + 13}}, row_ink);
        if (y >= top && y + row <= top + tall) c.hit(static_cast<int>(i), x, y, w, row);
      }
      c.unclip();
      if (tooltip_y >= 0) {
        const auto every = all_modifiers();
        const Modifier &mode = every[static_cast<size_t>(std::clamp(m.modifier_at, 0, static_cast<int>(every.size()) - 1))];
        const float pw = 480, px = x + w + 30, py = tooltip_y + 40 + static_cast<float>(m.modifier_at >= 5) * 110;
        std::vector<std::string> lines; std::string line;
        for (size_t a = 0; a <= mode.about.size();) {
          const size_t sp = mode.about.find(' ', a); const std::string word = mode.about.substr(a, sp == std::string::npos ? sp : sp - a);
          if (!line.empty() && c.wide(line + " " + word, 30, false) > pw - 40) lines.push_back(line), line.clear();
          line += (line.empty() ? "" : " ") + word; if (sp == std::string::npos) break; a = sp + 1;
        }
        if (!line.empty()) lines.push_back(line);
        if (const std::string instead = modifier_instead(every, mode); !instead.empty()) { std::string l; for (size_t a=0;a<=instead.size();) { const size_t sp=instead.find(' ',a); const std::string w=instead.substr(a,sp==std::string::npos?sp:sp-a); if(!l.empty()&&c.wide(l+" "+w,30,false)>pw-40) lines.push_back(l),l.clear(); l+=(l.empty()?"":" ")+w; if(sp==std::string::npos)break; a=sp+1; } lines.push_back(l); }
        const float ph = 58 + 20 + lines.size() * 36 + (mode.counts ? 0 : 48) + 20;
        c.shadow(px, py, pw, ph, 20, 160);
        c.rect(px, py, pw, ph, {10, 10, 12, 255});
        c.rect(px, py, pw, 58, mode.color);
        const float light = .2126f * mode.color.r + .7152f * mode.color.g + .0722f * mode.color.b;
        c.text(mode.label, px + 20, py + 8, 42, light > 120 ? ink::picked : white, true);
        float ly = py + 78;
        for (const std::string &l : lines) c.text(l, px + 20, ly, 30, white, false), ly += 36;
        if (!mode.counts) c.text("The run doesn't count.", px + 20, ly + 12, 30, white, true);
        c.rounded_frame(px, py, pw, ph, 2, 3, {220, 222, 220, 255});
      }
      if (total > tall) {
        const float track = tall - 30, thumb = track * tall / total;
        c.rounded(x + w + 14, top + 15, 7, track, 3, {255, 255, 255, 54});
        c.rounded(x + w + 14, top + 15 + (track - thumb) * first / std::max(1.f, total - tall), 7, thumb, 3, {255, 255, 255, 190});
      }
    }
    c.vignette(66, 220);
  }}};

}  // namespace signs_look
