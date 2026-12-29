#pragma once
// Your trips: the one menu page for everything that used to be boards over a run. Every trip
// played with its best time and medal on the left; for the one you are on, the last tries, whom
// the splits race, and every way made at its station. The days live on the Daily page.
namespace menu {

template <class G> void Menu::load_trips(G &g) {
  if (trips_page.loaded && trips_page.for_station == trips_station) return;
  trips_page = {}, trips_page.loaded = true, trips_page.for_station = trips_station;
  std::error_code failed;
  std::map<std::pair<std::string, std::string>, std::pair<std::filesystem::file_time_type, float>> found;  // mode and seed, when last played, best tape
  for (const modes::Mode *mode : modes::all())
    if (mode->counts)
      for (const auto &e : std::filesystem::directory_iterator(modes::shelf(*mode, "any").parent_path(), failed)) {
        if (e.path().extension() != ".run" && e.path().extension() != ".history") continue;
        auto &one = found[{mode->id, e.path().stem().string()}];
        one.first = std::max(one.first, e.last_write_time(failed));
        if (e.path().extension() == ".run") one.second = Tape::took(e.path());
      }
  std::vector<std::tuple<std::filesystem::file_time_type, std::string, std::string>> order;
  for (const auto &[which, one] : found) order.push_back({one.first, which.first, which.second});
  std::ranges::sort(order, std::greater{});
  for (const auto &[when, mode_id, seed] : order) {
    (void)when;
    const modes::Mode &mode = *modes::by_id(mode_id);
    const std::string station = Seed(seed).station();
    if (!trips_station.empty() && station != trips_station) continue;
    TripPage::One one;
    one.seed = seed, one.station = station, one.mode = mode_id, one.history = trips::read_file(modes::shelf(mode, seed).replace_extension(".history")), one.best = found[{mode_id, seed}].second, one.medal = "No medal";
    if (one.best <= 0) for (float t : one.history.tries) one.best = one.best > 0 ? std::min(one.best, t) : t;  // a best tape, where there is one, is the best
    if (one.best <= 0) continue;
    if (const FloorPlan *plan = plan_for(g, station); plan && !plan->trains.empty()) {
      Trip trip;
      trip.plan(*plan, Seed(seed).number());
      // The medal the trip's own clock gives it. The perfect run only exists while that trip is
      // being played, so this is measured against the shortest way at a good walk.
      static constexpr const char *MEDALS[] = {"No medal", "Bronze", "Silver", "Gold", "Top time"};
      one.medal = mode.chains ? "Five stops" : one.history.medal >= 0 ? MEDALS[std::clamp(one.history.medal, 0, 4)] : one.best <= trip.best * mode.medal[0] ? "Top time" : one.best <= trip.best * mode.medal[1] ? "Gold" : one.best <= trip.best * mode.medal[2] ? "Silver" : one.best <= trip.leaves ? "Bronze" : "No medal";
      one.where = trip.boards >= 0 ? plan->trains[static_cast<size_t>(trip.boards)].services[static_cast<size_t>(trip.want)].letter + " to " + plan->trains[static_cast<size_t>(trip.boards)].services[static_cast<size_t>(trip.want)].toward : plan->goals[trip.to].label;
      if (mode.chains) one.where = mode.label;
      else if (mode.id != "one_trip") one.where += "  " + mode.label;
      one.ways = static_cast<int>(plan->goals.size());
      for (const Goal &goal : plan->goals) one.ways_made += trips::ways().contains(station + " " + goal.name);
    }
    trips_page.trips.push_back(std::move(one));
  }
}

inline void draw_your_trips(Game &, Menu &m, Canvas &c) {
  const Ink white = ink::usable, soft = ink::second, yellow = ink::yellow;
  if (m.look().station)
    c.rect(0, 0, c.w, c.h, {3, 4, 6, 55});  // the station, put well behind the signs
  else
    c.rect(0, 0, c.w, c.h, {10, 11, 13, 255});  // flat, so no look's picture is assumed behind it
  const float x = 88, wide = c.w - 176;
  const bool narrow = c.w < 1400;
  sign_box(c, x, 50, wide, 124, true);
  c.rect(x + 34, 74, wide - 68, 6, white);
  const std::string title = m.trips_station.empty() ? "Your trips" : "Your trips at " + station_short(m.trips_station);
  c.text(title, x + 32, 92, 72, white, true, -1.5f);

  const float list_w = narrow ? wide : 760, list_y = 206;
  const float row = narrow ? 68 : 84, list_h = std::min(narrow ? 300.f : 764.f, row * static_cast<float>(m.choices.size()));
  const int showing = static_cast<int>(list_h / row);
  const float first = m.scroll(showing);
  sign_box(c, x, list_y, list_w, list_h);
  c.clip(x, list_y, list_w, list_h);
  c.rect(x, list_y + (m.pos - first) * row, list_w, row, white);
  for (size_t i = 0; i < m.choices.size(); i++) {
    const Choice &ch = m.choices[i];
    const float y = list_y + (static_cast<float>(i) - first) * row, close_by = clamp01(1.15f - std::fabs(m.pos - static_cast<float>(i)) * 1.7f);
    if (y + row < list_y || y > list_y + list_h) continue;
    if (i) c.rect(x + 30, y, list_w - 60, 2, {128, 128, 128, 58});
    const Ink row_ink = ink::on_row(white, close_by), second = ink::on_row(soft, close_by);
    float label_x = x + 36;
    if (ch.kind == Choice::TripRow) {
      const Ink medal = ch.medal == "Gold" || ch.medal == "Top time" ? Ink{246, 190, 40, 255} : ch.medal == "Silver" ? Ink{186, 196, 204, 255} : ch.medal == "Bronze" ? Ink{196, 116, 60, 255} : second;
      c.circle({label_x + 15, y + row / 2}, 15, medal);
      label_x += 54;
    }
    c.text(ch.label, label_x, y + row / 2 - 27, 46, row_ink, true, -.5f);
    if (!ch.station.empty()) c.text(ch.station, label_x + c.wide(ch.label, 46, true, -.5f) + 18, y + row / 2 - 16, 30, second, false);
    if (!ch.value.empty()) c.text(ch.value, x + list_w - 34, y + row / 2 - 27, 46, row_ink, true, 0, 2);
    if (ch.kind == Choice::TripRow && !narrow) c.text(ch.medal, x + list_w - 205, y + row / 2 - 18, 34, second, false, 0, 2);
    if (ch.kind == Choice::TripRow) {
      float cx = x + list_w - 235;
      for (const modes::Mode *one : modes::modifiers())
        if (modes::by_id(m.trips_page.trips[static_cast<size_t>(ch.index)].mode)->set & one->set) Hud::modifier_icon(one->id, (cx -= 30) * c.u, c.Y(y + row / 2), 15 * c.u, one->color);
    }
    c.hit(static_cast<int>(i), x, y, list_w, row);
  }
  c.unclip();

  const float dx = narrow ? x : x + list_w + 24, dy = narrow ? list_y + list_h + 18 : list_y, dw = narrow ? wide : std::min(1040.f, wide - list_w - 24);
  if (m.here().kind == Choice::TripRow) {
    const auto &sized = m.trips_page.trips[static_cast<size_t>(m.here().index)];
    const float dh = (narrow ? 330.f : 470.f) + (sized.history.tries.empty() ? 0.f : narrow ? 162.f : 252.f) + (sized.ways_made ? narrow ? 56.f : 82.f : 0.f);  // as tall as what is in it
    sign_box(c, dx, dy, dw, dh);
    const auto &one = m.trips_page.trips[static_cast<size_t>(m.here().index)];
    const float px = dx + 48, pw = dw - 96;
    c.text(one.seed, px, dy + 34, narrow ? 52 : 56, white, true, -1);
    c.text(one.where, px, dy + (narrow ? 98 : 112), narrow ? 34 : 42, soft, false);
    c.text(Hud::timer(one.best), px, dy + (narrow ? 142 : 178), narrow ? 84 : 140, white, true, -2);
    c.text(one.medal, px + c.wide(Hud::timer(one.best), narrow ? 84 : 140, true, -2) + 34, dy + (narrow ? 184 : 270), narrow ? 36 : 48, one.medal == "Gold" || one.medal == "Top time" ? yellow : one.medal == "Silver" ? Ink{186, 196, 204, 255} : one.medal == "Bronze" ? Ink{196, 116, 60, 255} : soft);

    float y = dy + (narrow ? 248 : 368);
    if (!one.history.tries.empty()) {
      c.text(std::format("Last {} {}", one.history.tries.size(), one.history.tries.size() == 1 ? "try" : "tries"), px, y, 38, white);
      const float most = *std::max_element(one.history.tries.begin(), one.history.tries.end()), foot = y + (narrow ? 104 : 168), each = std::min(112.f, pw / static_cast<float>(one.history.tries.size()));
      for (size_t i = 0; i < one.history.tries.size(); i++) {
        const float tall = std::max(14.f, (narrow ? 58.f : 112.f) * one.history.tries[i] / most), bx = px + each * static_cast<float>(i);
        c.rect(bx, foot - tall, each - 14, tall, i + 1 == one.history.tries.size() ? white : ink::unavailable);
        if (one.history.tries[i] == one.best) c.rect(bx, foot - tall - 11, each - 14, 7, yellow);
        c.text(Hud::timer(one.history.tries[i]), bx + (each - 14) / 2, foot + 10, 30, white, false, 0, 1);
      }
      c.rect(px, foot, each * static_cast<float>(one.history.tries.size()) - 14, 3, {160, 160, 156, 255});
      y = foot + (narrow ? 58 : 84);
    }
    if (one.mode != "trip_after_trip") {
    c.text("Race", px, y, 38, white);
    c.text(std::format("<  {}  >", trips::races(one.history.race)), px + 130, y - 4, 40, white);
    if (one.ways_made) c.text(std::format("{} of {} ways", one.ways_made, one.ways), px, y + (narrow ? 56 : 82), 30, white, false);
    }
  }
  c.rect(76, c.h - 78, c.wide("Enter plays it      Left and right pick the race      Esc goes back", 30, false) + 32, 58, {8, 8, 10, 225});
  c.text("Enter plays it      Left and right pick the race      Esc goes back", 92, c.h - 62, 30, white, false);
}

}  // namespace menu
