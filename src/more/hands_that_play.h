#pragma once
// A line of people trying every way of playing, off unless somebody asks to see them. Musicians ask CrowdView for one way at a time.
namespace hands_that_play {
inline Idea idea{{.name = "hands_that_play", .about = "a line of people playing, for looking at the hands", .terminal = true, .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
  const float ways[] = {CrowdView::BOWING, CrowdView::KEYS, CrowdView::SQUEEZING, CrowdView::STRUMMING, CrowdView::FLUTE, CrowdView::BOWING_SITTING, CrowdView::DRUMMING, CrowdView::STRUMMING_SITTING, CrowdView::SAW};
  const float who[] = {12.42f, 24.62f, 25.62f, 23.62f, 18.62f, 9.62f, 28.62f, 27.62f, 15.62f};
  for (int i = 0; i < 9; i++) out.push_back(g.somebody(g.place("north", -56.0f + 1.5f * static_cast<float>(i < 5 ? i : i - 5), i < 5 ? 154.0f : 156.0f), 180, who[i], ways[i]));
}, .usual = 0}};
}
