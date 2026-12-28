#pragma once
// F1 takes everything off the screen, and F1 brings it back. For a picture, or for walking a
// station you already know by heart.

namespace hide_the_writing {

bool hidden = false;

inline Idea idea{{
    .name = "hide_the_writing",
    .about = "F1 hides everything on the screen", .part = true,
    .keys =
        [](Game &g) {
          if (!controls::pressed("hide")) return;
          hidden = !hidden;
          g.options.words = !hidden;
        },
}};

}  // namespace hide_the_writing
