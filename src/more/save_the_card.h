#pragma once
// K saves the HurryCard itself as a picture, with none of the station behind it, ready to send
// to whoever you are racing.

namespace save_the_card {

std::string saved;
float from = 0;

inline Idea idea{{
    .name = "save_the_card",
    .about = "K saves the HurryCard as a picture",
    .start = [](Game &) { saved.clear(); },
    .keys =
        [](Game &g) {
          const Setting *practice = Setting::find("practice_mode");
          if (!graphics::is_key_pressed(raylib::KEY_K) || g.trip.state < Trip::MADE_IT || (practice && *practice > 0)) return;  // K goes back to your spot in Practice
          const FloorPlan &plan = *g.floor;
          const bool out_to = g.trip.boards < 0;
          const Service street{"", "#FFFFFF", "", "#000000", plan.goals[g.trip.to].label, "Up to the street"}, &to = out_to ? street : plan.trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
          const Service none{}, &came = g.trip.came < 0 ? none : plan.trains[static_cast<size_t>(g.trip.came)].services[static_cast<size_t>(g.trip.rode)];
          const raylib::Texture2D card = g.hud.ticket(g.trip, plan, g.options.seed.name, g.before_best, g.watching, came, to);
          raylib::Image picture = raylib::LoadImageFromTexture(card);
          raylib::ImageFlipVertical(&picture);
          const char *home = std::getenv("HOME");
          const std::filesystem::path folder = std::filesystem::path(home ? home : ".") / "Pictures" / "Subway Speedrun";
          std::error_code failed;
          std::filesystem::create_directories(folder, failed);
          std::string when = Hud::timer(g.trip.time);
          std::ranges::replace(when, ':', '-'), std::ranges::replace(when, '.', '-');
          const std::filesystem::path file = folder / std::format("{}-{}.png", g.options.seed.name, when);
          raylib::ExportImage(picture, file.string().c_str());
          raylib::UnloadImage(picture);
          saved = "Saved in Pictures, as " + file.filename().string(), from = g.trip.clock;
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          const Setting *practice = Setting::find("practice_mode");
          if (g.trip.state < Trip::MADE_IT || (practice && *practice > 0 && !g.watching)) return;
          if (!g.watching) return void(h.end_keys.push_back(saved.empty() || g.trip.clock < from ? "K  picture" : "Saved in Pictures"));
          const std::string words = saved.empty() || g.trip.clock < from ? "K  save the card as a picture" : saved;
          const auto at = h.board(72);
          if (!at) return;
          float size = 30;
          while (h.wide(h.plain, words, size) > 356) size -= 1;
          h.write(h.plain, words, at->x + 22, at->y + 22, size, saved.empty() ? Hud::SOFT : Hud::CHALK);
        },
}};

}  // namespace save_the_card
