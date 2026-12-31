#pragma once
// Three friends from the seed's own crowd walk in front of you abreast, 2.2 metres of conversation, for as long as there is room.
// The run walks them (modifiers.h), so the computer has to get past them too, and where
// they are travels with every copy of the run instead of sitting in globals the search
// branches would have shared.
static Idea wall_of_three({.name = "wall_of_three",
                           .about = "Three friends walk abreast in front of you",
                           .start = [](Game &g) { g.by_hand = false; },
                           .usual = 0});
