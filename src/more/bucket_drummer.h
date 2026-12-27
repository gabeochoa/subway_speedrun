#pragma once
// A drummer sits on a crate in the corridor east, playing three buckets. You can hear him well before you turn the corner.
static Idea bucket_drummer({.name = "bucket_drummer",
                            .about = "A drummer plays buckets in the corridor east",
                            .people =
                                [](Game &g, std::vector<CrowdView::Seat> &out) {
                                  if (g.riding()) out.push_back(g.somebody(g.place("link_e", 23.10f, 51.85f), 194, 24.38f, CrowdView::SITTING));
                                },
                            .sound =
                                [](Game &g, Sounds &s, float) {
                                  const Game::Place at = g.place("link_e", 23.10f, 51.85f);
                                  const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 7);
                                  if (ear.volume > .003f) s.loop("bucket_drums", 1.25f * ear.volume, ear.pan);
                                }});
