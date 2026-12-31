#pragma once
// A full train empties right in front of you as your doors open. The run puts those people
// there itself (modifiers.h), before the opening is taken, so a solved run has already
// pushed through them when V plays it back.

namespace train_unloading {

inline Idea idea{{
    .name = "train_unloading",
    .about = "a full train empties in front of you",
    .start = [](Game &g) { g.by_hand = false; },  // a different crowd, so the time is not comparable
    .usual = 0,
}};

}  // namespace train_unloading
