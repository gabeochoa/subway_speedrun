#pragma once
// K saves the HurryCard itself as a picture, with none of the station behind it, ready to send
// to whoever you are racing.

namespace save_the_card {

std::string saved;
float from = 0;

inline Idea idea{{
    .name = "save_the_card",
    .about = "K saves the HurryCard as a picture", .part = true,
    .start = [](Game &) { saved.clear(); },
    .keys =
        [](Game &g) {
          if (!controls::pressed("save_card") || g.trip.state < Trip::MADE_IT || g.mode_state.between) return;
          const FloorPlan &plan = *g.floor;
          const bool out_to = g.trip.boards < 0;
          const Service street{"", "#FFFFFF", "", "#000000", plan.goals[g.trip.to].label, "Up to the street"}, &to = out_to ? street : plan.trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
          const Service none{}, &came = g.trip.came < 0 ? none : plan.trains[static_cast<size_t>(g.trip.came)].services[static_cast<size_t>(g.trip.rode)];
          const raylib::Texture2D card = g.hud.ticket(g.trip, plan, g.shown_seed(), g.before_best, g.watching, came, to);
          raylib::Image picture = raylib::LoadImageFromTexture(card);
          raylib::ImageFlipVertical(&picture);
          std::string when = Hud::timer(g.trip.time);
          std::ranges::replace(when, ':', '-'), std::ranges::replace(when, '.', '-');
          // The name on the card, not the leg of a chain it happened to end on.
          const auto file = picture.data ? paths::write_new_file(paths::pictures() / std::format("{}-{}.png", g.shown_seed(), when),
                                                                  [&](const std::filesystem::path &chosen) { return raylib::ExportImage(picture, chosen.string().c_str()); })
                                         : std::optional<std::filesystem::path>{};
          raylib::UnloadImage(picture);
          saved = file ? "Saved in Pictures, as " + file->filename().string() : "The card could not be saved", from = g.trip.clock;
        },
    .hud =
        [](Game &g, Hud &h, float, float high) {
          if (g.trip.state < Trip::MADE_IT || g.mode_state.between) return;
          const std::string words = saved.empty() || g.trip.clock < from ? controls::prompt("save_card") + "  save the card as a picture" : saved;
          (void)high;
          const auto at = h.board(72);
          if (!at) return;
          float size = 30;
          while (h.wide(h.plain, words, size) > 356) size -= 1;
          h.write(h.plain, words, at->x + 22, at->y + 22, size, saved.empty() ? Hud::SOFT : Hud::CHALK);
        },
}};

}  // namespace save_the_card
