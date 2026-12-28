#pragma once
// The lights fail. Your phone does the work, emergency signs stay lit, and every so often
// the station tries to come back.

namespace lamps_out {

inline modes::Added mode{modes::Mode{
    .id = "lamps_out",
    .number = 5,
    .order = 50,
    .label = "Lamps out",
    .detail = "",
    .color = {102, 45, 145, 255},
}};

inline Idea idea{{
    .name = "lamps_out",
    .about = "the dark while the circle is lit",
    .things = [](Game &g, const View &, const Zones &) { if (g.mode().set & mode.what.set) g.film.looks.push_back("lamps_out"); },
    .heard = [](Game &g, Sounds &, Sounds::Moment &m) { if (g.mode().set & mode.what.set) m.crowds *= .65f; },
}};

}  // namespace lamps_out
